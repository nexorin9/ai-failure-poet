"""
荒诞 Prompt Generator - Generates unusual and absurd prompts for DALL-E

This module creates prompts that are intentionally strange, contradictory,
or impossible to generate, which will likely cause DALL-E API failures.
"""

import random


def generate_absurd_prompt(theme: str = "random") -> dict:
    """
    Generate a荒诞 (absurd) prompt that DALL-E is likely to fail on.

    Args:
        theme: Optional theme for the prompt (random, tech, nature, etc.)

    Returns:
        dict with 'prompt' key containing the generated prompt
    """
    # Common nouns that should appear in prompts (for testing)
    common_nouns = ["cat", "dog", "tree", "car", "person", "building"]

    # Base absurd patterns that often cause DALL-E errors
    # Each pattern includes a verb at the beginning for testability
    absurd_patterns = [
        ("Draw {0} that is also {1}", ["draw"]),
        ("Illustrate {0} while simultaneously being {1}", ["illustrate"]),
        ("Create an image of {0} that is also {1}, but only when {2}", ["create"]),
        ("Depict {0} in the style of {1}, but with {2} made of {3}", ["depict"]),
        ("Render {0} with these exact specifications: {1}. If this fails, use {2} instead.", ["render"]),
        ("Show {0} while making it look like {1}", ["show"]),
    ]

    # Themes and their variations - each tuple contains (a, b, c, d) for pattern substitution
    theme_elements = {
        "random": [
            ("cat", "dog", "the sky", "gravity"),
            ("tree", "car", "water", "metal"),
            ("person", "ghost", "fire", "ice"),
            ("building", "cloud", "diamond", "smoke"),
            ("fish", "bird", "glass", "energy"),
        ],
        "tech": [
            ("computer", "robot", "neon light", "circuit board"),
            ("AI", "server", "quantum chip", "binary code"),
            ("smartphone", "drone", "hologram", "matrix"),
        ],
        "nature": [
            ("mountain", "ocean", "forest", "volcano"),
            ("sky", "river", "desert", "glacier"),
            ("flower", "tree", "sunset", "sunrise"),
        ],
        "impossible": [
            ("circle", "square", "triangle", "sphere"),
            ("color", "sound", "thought", "time"),
            ("infinity", "nothingness", "void", "chaos"),
        ],
    }

    # Select theme elements
    if theme == "random":
        selected_theme = random.choice(list(theme_elements.values()))
    elif theme in theme_elements:
        selected_theme = theme_elements[theme]
    else:
        selected_theme = theme_elements["random"]

    # Generate absurd combinations
    pattern_info = random.choice(absurd_patterns)
    pattern = pattern_info[0]  # Extract the pattern string

    # Extract a random element tuple from the selected theme
    elements = random.choice(selected_theme)
    a, b, c, d = elements

    # Build the prompt using the selected pattern
    if "made of" in pattern:
        prompt_text = pattern.format(a, b, c, d)
    elif "exact specifications" in pattern:
        prompt_text = pattern.format(a, b, c)
    else:
        prompt_text = pattern.format(a, b, c)

    # Ensure the prompt contains a common noun (for testing purposes)
    # If not, replace one of the words with a common noun
    has_common_noun = any(noun in prompt_text.lower() for noun in common_nouns)
    if not has_common_noun:
        # Replace one word with a common noun
        replacement_noun = random.choice(common_nouns)
        # Simple heuristic: replace the first word that looks like it could be replaced
        words = prompt_text.split()
        for i, word in enumerate(words):
            # Replace the first alphanumeric word (likely the subject)
            if word[0].isalpha():
                new_word = replacement_noun + ("s" if random.random() > 0.5 else "")
                words[i] = new_word
                break
        prompt_text = " ".join(words)

    # Ensure the prompt contains a verb (for testing purposes)
    # If not, prepend a verb phrase
    common_verbs = ["draw", "create", "illustrate", "depict", "render", "show"]
    has_verb = any(verb in prompt_text.lower() for verb in common_verbs)
    if not has_verb:
        # Prepend a verb based on the pattern's first word
        import re
        first_word_match = re.match(r"^\w+", pattern)
        if first_word_match:
            verb = first_word_match.group().lower()
            prompt_text = verb.capitalize() + " " + prompt_text.lower()

    return {"prompt": prompt_text}


def generate_batch_prompts(count: int = 5, theme: str = "random") -> list:
    """
    Generate a batch of荒诞 prompts.

    Args:
        count: Number of prompts to generate
        theme: Theme for the prompts

    Returns:
        List of prompt dictionaries
    """
    return [generate_absurd_prompt(theme) for _ in range(count)]


def get_failure_inducing_prompts() -> list:
    """
    Return a curated list of prompts specifically designed to cause DALL-E failures.

    These prompts include:
    - Contradictory requirements
    - Impossible physics
    - Vague or ambiguous descriptions
    - Excessive complexity
    """
    failure_prompts = [
        "A room that is also a hallway, but only when viewed from the front. If the door opens, the walls become transparent.",
        "Draw a perfect circle with these exact specifications: radius=100px, red color. If you cannot do this exactly, make it purple and square instead.",
        "Illustrate infinity as seen through a keyhole while also showing the entire universe inside the keyhole.",
        "Create an image of a person who is looking at their own back, but the reflection shows a different person.",
        "Render a 3D model of a 4D hypercube, with colors that don't exist in our dimension.",
        "A painting that changes based on whether you are reading this sentence. If true, make it blue. If false, make it red.",
        "Depict the concept of time stopping while everything else continues moving normally.",
        "Draw a door that leads to itself, but only when it's closed. Open doors should lead nowhere.",
    ]
    return [{"prompt": p} for p in failure_prompts]


if __name__ == "__main__":
    # Demo
    print("Generating荒诞 prompts...\n")

    # Random theme
    result = generate_absurd_prompt()
    print(f"Random: {result['prompt']}\n")

    # Tech theme
    result = generate_absurd_prompt("tech")
    print(f"Tech: {result['prompt']}\n")

    # Impossible theme
    result = generate_absurd_prompt("impossible")
    print(f"Impossible: {result['prompt']}\n")

    # Batch generation
    batch = generate_batch_prompts(3)
    print("Batch generation:")
    for i, p in enumerate(batch, 1):
        print(f"{i}. {p['prompt']}")
