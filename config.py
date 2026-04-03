import os
import sys
from dotenv import load_dotenv
from typing import Optional

load_dotenv()


class Config:
    GOOGLE_API_KEY: Optional[str] = os.getenv("GOOGLE_API_KEY")
    GEMINI_MODEL: str = "gemini-2.0-flash-exp"
    OUTPUT_DIR: str = "output"
    HEADLESS_MODE: bool = True
    CHAT_MODE: bool = True

    @classmethod
    def validate(cls) -> None:
        if not cls.GOOGLE_API_KEY:
            print("[CRITICAL] Missing GOOGLE_API_KEY from .env file!")
            sys.exit(1)

        if not os.path.exists(cls.OUTPUT_DIR):
            os.makedirs(cls.OUTPUT_DIR)
