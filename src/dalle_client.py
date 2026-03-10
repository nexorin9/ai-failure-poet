"""
DALL-E API Client - Integrates with OpenAI DALL-E API and handles errors.

This module provides functionality to:
- Call DALL-E API for image generation
- Handle both successful responses and error cases
- Parse failure messages from DALL-E API
"""

import os
import re
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

# Load environment variables
load_dotenv()

# Default model configuration
DEFAULT_MODEL = os.getenv("DALLE_MODEL", "dall-e-3")


class DalleClient:
    """Client for interacting with OpenAI DALL-E API."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the DALL-E client.

        Args:
            api_key: OpenAI API key. If not provided, uses OPENAI_API_KEY from env.
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "API key not found. Please set OPENAI_API_KEY environment variable."
            )
        self.client = OpenAI(api_key=self.api_key)
        self.model = DEFAULT_MODEL

    def generate_image(self, prompt: str) -> dict:
        """
        Call DALL-E API to generate an image from a prompt.

        Args:
            prompt: The text prompt for image generation

        Returns:
            dict with 'success' boolean and either:
            - 'image_url': URL to the generated image (on success)
            - 'error_message': Description of the failure (on error)
        """
        try:
            response = self.client.images.generate(
                model=self.model,
                prompt=prompt,
                size="1024x1024",
                n=1,
                timeout=30,
            )

            return {
                "success": True,
                "prompt": prompt,
                "image_url": response.data[0].url,
                "model": self.model,
            }

        except OpenAIError as e:
            # Parse the error message for better handling
            error_info = self._parse_error(e)
            return {
                "success": False,
                "prompt": prompt,
                "error_message": error_info.get("message", str(e)),
                "error_type": error_info.get("type", "unknown"),
                "error_code": error_info.get("code", None),
                "model": self.model,
            }

    def _parse_error(self, error: OpenAIError) -> dict:
        """
        Parse DALL-E API error response for better understanding.

        Args:
            error: The OpenAIError exception

        Returns:
            dict with parsed error information
        """
        error_dict = {}

        # Try to extract error details from the message
        # Common DALL-E error patterns

        # Check for content policy violation
        if "content policy" in str(error).lower():
            error_dict.update({
                "type": "content_policy_violation",
                "message": "Prompt violates DALL-E content policy",
            })
            return error_dict

        # Check for resolution errors
        if re.search(r"(resolution|size|dimension)", str(error), re.IGNORECASE):
            error_dict.update({
                "type": "resolution_error",
                "message": "Invalid image resolution requested",
            })
            return error_dict

        # Check for invalid prompt errors
        if re.search(r"(prompt|invalid|bad request)", str(error), re.IGNORECASE):
            error_dict.update({
                "type": "invalid_prompt",
                "message": "Prompt format or content is invalid",
            })
            return error_dict

        # Check for quota exceeded
        if re.search(r"(quota|limit|rate)", str(error), re.IGNORECASE):
            error_dict.update({
                "type": "quota_exceeded",
                "message": "API rate limit or quota exceeded",
            })
            return error_dict

        # Default: extract general error info
        error_dict["type"] = "api_error"
        error_dict["message"] = str(error)

        return error_dict


def generate_image_with_retry(
    client: DalleClient, prompt: str, max_retries: int = 3
) -> dict:
    """
    Generate an image with automatic retry on failure.

    Args:
        client: DalleClient instance
        prompt: The text prompt for image generation
        max_retries: Maximum number of retry attempts

    Returns:
        dict with 'success' boolean and result data
    """
    last_error = None

    for attempt in range(max_retries):
        result = client.generate_image(prompt)

        if result["success"]:
            return result

        last_error = result.get("error_message", "Unknown error")
        print(f"Attempt {attempt + 1}/{max_retries} failed: {last_error}")

        # Don't retry on content policy violations
        if result.get("error_type") == "content_policy_violation":
            break

    return {
        "success": False,
        "prompt": prompt,
        "error_message": last_error or "All retries failed",
        "retries": max_retries,
    }


def get_dalle_error_patterns() -> list:
    """
    Return a list of common DALL-E API error patterns.

    Returns:
        List of dictionaries describing error patterns
    """
    return [
        {
            "pattern": r"(content policy|violates our content)",
            "error_type": "content_policy_violation",
            "message": "Prompt contains prohibited content",
        },
        {
            "pattern": r"(resolution|size|dimension)",
            "error_type": "resolution_error",
            "message": "Invalid image resolution",
        },
        {
            "pattern": r"(quota|rate limit|limit exceeded)",
            "error_type": "quota_exceeded",
            "message": "API rate limit or quota exceeded",
        },
        {
            "pattern": r"(invalid prompt|bad request)",
            "error_type": "invalid_prompt",
            "message": "Prompt format is invalid",
        },
        {
            "pattern": r"(model not found|unknown model)",
            "error_type": "model_error",
            "message": "Specified model does not exist",
        },
    ]


if __name__ == "__main__":
    # Demo usage
    print("DALL-E API Client Demo")
    print("=" * 40)

    try:
        client = DalleClient()

        # Test with a normal prompt (should succeed)
        print("\nTesting with a normal prompt...")
        result = generate_image_with_retry(client, "A cute cat sleeping on a windowsill")
        if result["success"]:
            print(f"Success! Image URL: {result['image_url']}")
        else:
            print(f"Failed: {result.get('error_message')}")

    except ValueError as e:
        print(f"Configuration error: {e}")
        print("Please set OPENAI_API_KEY environment variable.")
