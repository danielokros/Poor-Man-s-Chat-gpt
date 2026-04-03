from langchain.tools import tool
import time
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_community.agent_toolkits.playwright.toolkit import (
    PlayWrightBrowserToolkit,
)


search_tool = DuckDuckGoSearchRun()


@tool
def ask_human(question: str) -> str:
    """
    Use this tool when you need information from the user.
    For example: data for form filling, choosing between options, or confirmation.
    The function pauses execution and waits for the user's response.
    """
    print(f"\n[AI ASKS] {question}")
    user_answer = input("[YOUR ANSWER] > ")
    return user_answer


@tool
def google_search(query: str):
    """Performs a search on the internet if the user did not provide a specific URL.
    Input: the search query (e.g. 'who won the champions league final 2024')."""
    return search_tool.run(query)


@tool
def wait_for_page(seconds: str = "3"):
    """
    Wait for the page to load.
    Input: number of seconds (e.g. "4" or 4).
    """
    try:
        sec = int(float(str(seconds)))
    except Exception:
        sec = 3

    if sec > 10:
        sec = 10

    time.sleep(sec)
    return f"Waited {sec} seconds, page loaded."


def get_enhanced_tools(browser_toolkit: PlayWrightBrowserToolkit):
    """Collects browser tools and adds search capability."""
    base_tools = browser_toolkit.get_tools()

    return base_tools + [google_search]
