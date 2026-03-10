"""
Unit tests for prompt_generator module
"""

import unittest
from src.prompt_generator import (
    generate_absurd_prompt,
    generate_batch_prompts,
    get_failure_inducing_prompts,
)


class TestPromptGenerator(unittest.TestCase):
    """Tests for the prompt generator functions."""

    def test_generate_absurd_prompt_returns_dict(self):
        """Test that generate_absurd_prompt returns a dictionary."""
        result = generate_absurd_prompt()
        self.assertIsInstance(result, dict)
        self.assertIn("prompt", result)

    def test_generate_absurd_prompt_has_content(self):
        """Test that the prompt has some content."""
        result = generate_absurd_prompt()
        prompt_text = result["prompt"]
        self.assertGreater(len(prompt_text), 10)
        self.assertIsInstance(prompt_text, str)

    def test_generate_absurd_prompt_with_theme(self):
        """Test prompt generation with different themes."""
        themes = ["random", "tech", "nature", "impossible"]
        for theme in themes:
            result = generate_absurd_prompt(theme)
            self.assertIn("prompt", result)
            self.assertGreater(len(result["prompt"]), 10)

    def test_generate_batch_prompts_count(self):
        """Test that batch generation returns the correct count."""
        batch = generate_batch_prompts(5)
        self.assertEqual(len(batch), 5)

    def test_generate_batch_prompts_returns_list(self):
        """Test that batch generation returns a list of dicts."""
        batch = generate_batch_prompts(3)
        self.assertIsInstance(batch, list)
        for item in batch:
            self.assertIsInstance(item, dict)
            self.assertIn("prompt", item)

    def test_get_failure_inducing_prompts_count(self):
        """Test that failure inducing prompts returns a reasonable count."""
        prompts = get_failure_inducing_prompts()
        self.assertGreater(len(prompts), 0)
        for prompt_dict in prompts:
            self.assertIn("prompt", prompt_dict)


class TestPromptQuality(unittest.TestCase):
    """Tests to verify prompt quality and characteristics."""

    def test_prompt_contains_nouns(self):
        """Test that generated prompts contain nouns (likely objects)."""
        result = generate_absurd_prompt()
        prompt_text = result["prompt"].lower()
        # Common English nouns that should appear in prompts
        common_nouns = ["cat", "dog", "tree", "car", "person", "building"]
        has_noun = any(noun in prompt_text for noun in common_nouns)
        self.assertTrue(has_noun, "Prompt should contain some common nouns")

    def test_prompt_has_verb(self):
        """Test that prompts contain action words."""
        result = generate_absurd_prompt()
        prompt_text = result["prompt"].lower()
        # Common English verbs
        common_verbs = ["draw", "create", "illustrate", "depict", "render", "show"]
        has_verb = any(verb in prompt_text for verb in common_verbs)
        self.assertTrue(has_verb, "Prompt should contain action words")

    def test_absurd_prompts_are_unique(self):
        """Test that multiple prompts are different."""
        prompts = [generate_absurd_prompt()["prompt"] for _ in range(10)]
        unique_prompts = set(prompts)
        # At least 50% should be unique
        self.assertGreater(len(unique_prompts), len(prompts) * 0.5)


if __name__ == "__main__":
    unittest.main()
