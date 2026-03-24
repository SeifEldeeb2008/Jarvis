"""
Jarvis AI Assistant — Screen Analyzer
Takes screenshots and uses GPT-4o Vision to analyze screen content.
"""
import base64
import datetime
from pathlib import Path
import pyautogui
from PIL import Image
import litellm
from config import SCREENSHOTS_DIR, AI_MODEL


def take_screenshot(region=None) -> Path:
    """Take a screenshot and save it. Returns the file path."""
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = SCREENSHOTS_DIR / f"screenshot_{timestamp}.png"

    if region:
        screenshot = pyautogui.screenshot(region=region)
    else:
        screenshot = pyautogui.screenshot()

    screenshot.save(str(filepath))
    return filepath


def screenshot_to_base64(filepath: Path) -> str:
    """Convert a screenshot to base64 for the OpenAI API."""
    with open(filepath, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def analyze_screen(model: str = None, prompt: str = None) -> str:
    """
    Take a screenshot and analyze it using litellm.
    
    Args:
        model: Model to use
        prompt: Optional custom analysis prompt
    
    Returns:
        Analysis text from the AI
    """
    model = model or AI_MODEL
    # Take screenshot
    screenshot_path = take_screenshot()
    img_b64 = screenshot_to_base64(screenshot_path)

    if not prompt:
        prompt = (
            "Analyze this screenshot of my computer screen in detail. "
            "Describe what you see: what applications are open, what content is displayed, "
            "any text you can read, and anything notable. "
            "Be thorough but concise."
        )

    try:
        response = litellm.completion(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{img_b64}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=1500
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Screen analysis failed: {e}"


def get_screen_text(model: str = None) -> str:
    """Extract all readable text from the screen using OCR via AI Vision."""
    model = model or AI_MODEL
    screenshot_path = take_screenshot()
    img_b64 = screenshot_to_base64(screenshot_path)

    try:
        response = litellm.completion(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Extract ALL readable text from this screenshot. Return only the text content, preserving the layout as much as possible."
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{img_b64}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=2000
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Text extraction failed: {e}"
