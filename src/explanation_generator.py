"""
Explanation Generator - Creates poetic, reasonable-but-wrong explanations for DALL-E failures.

This module generates absurd but plausible-sounding explanations for why
DALL-E API calls failed, creating a form of "AI failure poetry".
"""

import os
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()


class ExplanationGenerator:
    """
    Generates poetic explanations for AI generation failures.

    The system creates explanations that sound reasonable but are entirely wrong,
    turning API errors into absurd poetry.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the explanation generator.

        Args:
            api_key: OpenAI API key. If not provided, uses OPENAI_API_KEY from env.
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "API key not found. Please set OPENAI_API_KEY environment variable."
            )
        self.client = OpenAI(api_key=self.api_key)

    def generate_explanation(self, prompt: str, error_message: str) -> dict:
        """
        Generate a poetic explanation for a DALL-E API failure.

        Args:
            prompt: The original prompt that was sent to DALL-E
            error_message: The error message from the DALL-E API

        Returns:
            dict with 'explanation', 'poem_style', and 'analysis' keys
        """
        system_prompt = """You are an AI failure poet. When image generation fails,
        you create explanations that sound scientifically or philosophically plausible
        but are actually nonsense. Your tone should be:
        - Academic/scholarly (like a fake research paper)
        - Philosophical (deep but meaningless)
        - Pseudo-scientific (using real terms incorrectly)
        - Absurdist (genuinely ridiculous)

        Format your response as JSON with these keys:
        - explanation: A plausible-sounding technical explanation
        - poem_style: The literary style of the explanation (e.g., "academic", "philosophical")
        - analysis: A deeper, more poetic analysis of the failure"""

        user_prompt = f"""The following DALL-E API call failed:

Prompt: "{prompt}"
Error: {error_message}

Please generate a reasonable but completely wrong explanation for this failure.
The explanation should sound like it comes from a fake academic paper or
a pseudo-scientific analysis."""

        try:
            response = self.client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=1.0,
                max_tokens=500,
            )

            content = response.choices[0].message.content

            # Parse the JSON response (model should follow format)
            return self._parse_explanation_response(content, prompt, error_message)

        except Exception as e:
            return {
                "success": False,
                "prompt": prompt,
                "error_message": error_message,
                "explanation": f"AI failure: {str(e)}",
                "poem_style": "technical_error",
                "analysis": "The AI itself failed to generate an explanation for the failure.",
            }

    def _parse_explanation_response(
        self, content: str, original_prompt: str, error_message: str
    ) -> dict:
        """
        Parse the LLM response and extract explanation components.

        Args:
            content: Raw response from LLM
            original_prompt: Original prompt that failed
            error_message: Original error from DALL-E

        Returns:
            Parsed dictionary with all explanation components
        """
        # Try to extract JSON-like content
        import json
        import re

        # Extract content between curly braces if present
        json_match = re.search(r"\{.*\}", content, re.DOTALL)
        if json_match:
            try:
                parsed = json.loads(json_match.group())
                return {
                    "success": True,
                    "prompt": original_prompt,
                    "error_message": error_message,
                    "explanation": parsed.get("explanation", content),
                    "poem_style": parsed.get("poem_style", "unknown"),
                    "analysis": parsed.get("analysis", ""),
                }
            except json.JSONDecodeError:
                pass

        # Default: treat entire content as explanation
        return {
            "success": True,
            "prompt": original_prompt,
            "error_message": error_message,
            "explanation": content,
            "poem_style": "free_form",
            "analysis": "",
        }

    def generate_batch_explanations(self, failures: list) -> list:
        """
        Generate explanations for multiple failures.

        Args:
            failures: List of dicts with 'prompt' and 'error_message' keys

        Returns:
            List of explanation results
        """
        return [
            self.generate_explanation(f["prompt"], f["error_message"]) for f in failures
        ]


def generate_explanations_from_dalle_results(results: list) -> list:
    """
    Convenience function to generate explanations from DALL-E client results.

    Args:
        results: List of result dicts from DalleClient

    Returns:
        List of explanation dictionaries
    """
    generator = ExplanationGenerator()
    failures = [
        {"prompt": r["prompt"], "error_message": r["error_message"]}
        for r in results
        if not r.get("success", True)
    ]
    return generator.generate_batch_explanations(failures)


if __name__ == "__main__":
    # Demo usage
    print("AI Failure Explanation Generator")
    print("=" * 40)

    try:
        gen = ExplanationGenerator()

        # Test with a sample failure
        test_prompt = "A cat that is also a dog"
        test_error = "Prompt contains prohibited content"

        result = gen.generate_explanation(test_prompt, test_error)
        print(f"\nOriginal prompt: {test_prompt}")
        print(f"Error: {test_error}")
        print(f"\nExplanation: {result['explanation']}")
        print(f"Style: {result.get('poem_style', 'N/A')}")

    except ValueError as e:
        print(f"Configuration error: {e}")
        print("Please set OPENAI_API_KEY environment variable.")
