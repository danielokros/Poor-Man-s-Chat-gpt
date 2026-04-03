import time
from typing import Optional, List

# LangChain Core
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import Tool

# LangChain Models & Memory
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.memory import ConversationBufferMemory
from langchain_classic.agents import AgentExecutor, create_react_agent

# LangChain Community / Tools
from langchain_community.agent_toolkits.playwright.toolkit import (
    PlayWrightBrowserToolkit,
)
from langchain_community.tools.playwright.utils import create_sync_playwright_browser
from langchain_community.utilities import DuckDuckGoSearchAPIWrapper
from langchain_community.tools import DuckDuckGoSearchResults

# Local imports
from config import Config
from utils import get_logger
from agents.tools import ask_human, wait_for_page
from .prompts import WEB_AGENT_MAIN_PROMPT, WEB_AGENT_INSTRUCTION_SUFFIX

logger = get_logger("WebAgent")

wrapper = DuckDuckGoSearchAPIWrapper(region="en-us", time="d", max_results=3)
search_runner = DuckDuckGoSearchResults(api_wrapper=wrapper)


def google_search_wrapper(query: str) -> str:
    try:
        logger.info(f"Starting search: {query} ...")
        result = search_runner.run(query)
        if not result or "error" in result.lower():
            return "No results found."
        return result
    except Exception as e:
        logger.error(f"Search error: {e}")
        return f"Error: {e}"


search_tool = Tool(
    name="google_search",
    func=google_search_wrapper,
    description="Search the internet with links.",
)


class WebNavigationAgent:
    def __init__(self) -> None:
        # LLM Initialization
        self.llm = ChatGoogleGenerativeAI(
            model=Config.GEMINI_MODEL,
            temperature=0,
            google_api_key=Config.GOOGLE_API_KEY,
            max_retries=3,  # 0
        )

        self.agent_executor: Optional[AgentExecutor] = None
        self.browser = None
        self.memory = ConversationBufferMemory(
            memory_key="chat_history", return_messages=True
        )

        self._setup_browser()

    def _setup_browser(self) -> None:
        logger.info("Starting browser engine...")
        self.browser = create_sync_playwright_browser(headless=Config.HEADLESS_MODE)
        self.toolkit = PlayWrightBrowserToolkit.from_browser(self.browser)
        self.tools = self.toolkit.get_tools() + [search_tool, ask_human, wait_for_page]

        prompt = ChatPromptTemplate.from_template(WEB_AGENT_MAIN_PROMPT)
        agent = create_react_agent(self.llm, self.tools, prompt)

        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=(not Config.CHAT_MODE),
            handle_parsing_errors=True,
            max_iterations=15,
            memory=self.memory,
        )
        logger.info("WebNavigationAgent is ready.")

    def execute(self, task: str) -> str:
        if not self.agent_executor:
            raise RuntimeError("Agent not initialized!")

        instruction = f"{task}\n{WEB_AGENT_INSTRUCTION_SUFFIX}"

        try:
            result = self.agent_executor.invoke({"input": instruction})
            return result.get("output", "No response received.")
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "ResourceExhausted" in error_msg:
                return "System overloaded (Google API Limit). Please wait a minute and try again!"
            logger.error(f"Error: {e}")
            return f"Error occurred: {e}"

    def get_screenshot(self) -> Optional[bytes]:
        try:
            if self.browser and len(self.browser.contexts) > 0:
                return self.browser.contexts[0].pages[0].screenshot(full_page=False)
        except Exception:
            return None
        return None

    def close(self) -> None:
        if self.browser:
            self.browser.close()
