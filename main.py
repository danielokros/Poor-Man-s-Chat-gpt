import sys
import io
import time
from typing import Optional
from PIL import Image

# Config & Utils
from config import Config
from utils import get_logger

# Agents
from agents.web_agent import WebNavigationAgent
from agents.image_agent import ImageGeneratorAgent

logger = get_logger("Main")


def safe_llm_call(llm_callable):
    """
    Safely calls an LLM function.
    If quota is exhausted (429), returns a friendly message instead of an error.
    """
    try:
        return llm_callable()
    except Exception as e:
        error_str = str(e)
        if (
            "429" in error_str
            or "ResourceExhausted" in error_str
            or "Quota" in error_str
        ):
            print(
                "\n[SYSTEM MESSAGE]: Google AI is currently overloaded (Quota Exceeded)."
            )
            print("\tPlease wait 1-2 minutes before asking again!\n")
            return None
        else:
            print(f"Technical error: {e}")
            return None


def decide_user_intent(llm, user_input: str, last_context: str) -> str:
    prompt = f"""
    You are an intelligent assistant router. Decide the category.
    PREVIOUS CONTEXT: "{last_context[:200]}..."
    USER INPUT: "{user_input}"
    CATEGORIES: SCREENSHOT, GENERATE_IMAGE, EXIT, RESEARCH.
    ANSWER (ONLY THE CATEGORY):
    """

    response_content = safe_llm_call(lambda: llm.invoke(prompt).content)

    if not response_content:
        return "ERROR"

    try:
        intent = response_content.strip().upper().replace(".", "").replace('"', "")
        valid_intents = ["RESEARCH", "SCREENSHOT", "GENERATE_IMAGE", "EXIT"]
        for valid in valid_intents:
            if valid in intent:
                return valid
        return "RESEARCH"
    except Exception:
        return "RESEARCH"


def main():
    Config.validate()
    if not Config.CHAT_MODE:
        logger.info("=== AI BROWSER SYSTEM STARTING ===")

    web_agent = None

    try:
        web_agent = WebNavigationAgent()
        image_agent = ImageGeneratorAgent()

        print("\n" + "=" * 60)
        print("INTELLIGENT AI BROWSER")
        print("Type anything: search, read, image generation.")
        print("=" * 60 + "\n")

        last_result_text = ""

        while True:
            user_input = input("\n[TE] > ").strip()
            if not user_input:
                continue

            intent = decide_user_intent(web_agent.llm, user_input, last_result_text)

            if intent == "ERROR":
                continue

            if not Config.CHAT_MODE:
                logger.info(f"Detected intent: {intent}")

            if intent == "EXIT":
                print("Goodbye!")
                break

            elif intent == "SCREENSHOT":
                print("Taking screenshot...")
                screenshot_bytes = web_agent.get_screenshot()
                if screenshot_bytes:
                    try:
                        img = Image.open(io.BytesIO(screenshot_bytes))
                        img.show()
                        print("Screenshot displayed.")
                    except Exception:
                        print("Error displaying image.")
                else:
                    print("Could not take screenshot (No page open).")

            elif intent == "GENERATE_IMAGE":
                print("Generating image...")
                context = f"User: {user_input}. Context: {last_result_text[:500]}"
                prompt_gen = (
                    f"Create a photorealistic English image prompt. Input: {context}"
                )

                english_prompt = safe_llm_call(
                    lambda: web_agent.llm.invoke(prompt_gen).content
                )

                if english_prompt:
                    if not Config.CHAT_MODE:
                        print(f"   (Prompt: {english_prompt[:50]}...)")
                    img = image_agent.generate(english_prompt)
                    if img:
                        img.show()
                        print("Image generated.")
                    else:
                        print("Image generation failed.")
                else:
                    # If we got NULL here, safe_llm_call already printed the error message
                    pass

            else:  # RESEARCH
                print("Working on it...", end="\r", flush=True)
                result_text = web_agent.execute(user_input)

                if "Quota Exceeded" in result_text or "Overloaded" in result_text:
                    print(" " * 20, end="\r")
                    print(f"\n[AI]: {result_text}\n")
                else:
                    last_result_text = result_text
                    print(" " * 20, end="\r")
                    print(f"\n[AI]: {result_text}\n")

    except KeyboardInterrupt:
        print("\nShutting down...")
    except Exception as e:
        logger.error(f"Critical error: {e}")
    finally:
        if web_agent:
            web_agent.close()
        logger.info("Goodbye.")


if __name__ == "__main__":
    main()
