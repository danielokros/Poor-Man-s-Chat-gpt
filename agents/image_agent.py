import requests
import io
import urllib.parse
from typing import Optional
from PIL import Image

from utils import get_logger

logger = get_logger("ImageAgent")


class ImageGeneratorAgent:
    def __init__(self) -> None:
        self.base_url = "https://image.pollinations.ai/prompt/"

    def generate(self, prompt: str) -> Optional[Image.Image]:
        if not prompt:
            return None

        enhanced_prompt = f"{prompt}, photorealistic, 8k, highly detailed"
        encoded_prompt = urllib.parse.quote(enhanced_prompt)

        target_url = f"{self.base_url}{encoded_prompt}?width=1024&height=768&nologo=true&model=flux"

        logger.info(f"Downloading image from: Pollinations.ai (Flux Model)...")
        logger.info(f"URL: {target_url}")

        try:
            response = requests.get(target_url, timeout=40)

            if response.status_code == 200:
                image_bytes = response.content
                image = Image.open(io.BytesIO(image_bytes))
                logger.info("Image received successfully!")
                return image
            else:
                logger.error(f"Error: {response.status_code}")
                return None

        except Exception as e:
            logger.error(f"Critical error during download: {e}")
            return None
