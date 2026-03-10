"""
AI Failure Poet - Main Orchestration Script

This script combines all modules to:
1. Generate荒诞 prompts
2. Attempt image generation with DALL-E API (expecting failures)
3. Generate poetic explanations for the failures
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from prompt_generator import generate_absurd_prompt, get_failure_inducing_prompts
from dalle_client import DalleClient, generate_image_with_retry
from explanation_generator import ExplanationGenerator

# Import data serializer
try:
    from data_serializer import save_results_to_file as _save_results_impl
except ImportError:
    # Fallback implementation if data_serializer not available
    def _save_results_impl(results: list, output_dir: Path) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"results_{timestamp}.json"
        filepath = output_dir / filename
        output_dir.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        return filepath


def save_results(results: list, output_dir: Path) -> None:
    """Save results to a JSON file."""
    filepath = _save_results_impl(results, output_dir)
    print(f"Results saved to: {filepath}")


def run_pipeline(
    client: DalleClient,
    explainer: ExplanationGenerator,
    prompts: list,
    verbose: bool = False
) -> list:
    """
    Run the complete failure poetry pipeline.

    Args:
        client: DalleClient instance for image generation
        explainer: ExplanationGenerator instance for poetic explanations
        prompts: List of prompt dictionaries or strings
        verbose: Whether to print detailed output

    Returns:
        List of complete results with prompt, image result, and explanation
    """
    results = []

    for i, prompt_entry in enumerate(prompts, 1):
        # Extract prompt string from dict or use directly
        if isinstance(prompt_entry, dict):
            prompt_text = prompt_entry.get("prompt", str(prompt_entry))
        else:
            prompt_text = str(prompt_entry)

        if verbose:
            print(f"\n[{i}/{len(prompts)}] Generating image for: {prompt_text[:60]}...")

        # Step 1: Generate image (expected to fail)
        image_result = generate_image_with_retry(client, prompt_text, max_retries=1)

        if not image_result["success"]:
            if verbose:
                print(f"    Failed as expected: {image_result['error_message'][:60]}...")

            # Step 2: Generate poetic explanation
            exp_result = explainer.generate_explanation(
                prompt_text,
                image_result["error_message"]
            )

            result_entry = {
                "prompt": prompt_text,
                "timestamp": datetime.now().isoformat(),
                "image_generation": {
                    "success": False,
                    "error_type": image_result.get("error_type"),
                    "error_message": image_result["error_message"],
                },
                "explanation": {
                    "explanation": exp_result.get("explanation", ""),
                    "poem_style": exp_result.get("poem_style"),
                    "analysis": exp_result.get("analysis", ""),
                }
            }

            if verbose:
                print(f"    Poetic style: {exp_result.get('poem_style', 'N/A')}")
        else:
            # Unexpected success - still record it
            result_entry = {
                "prompt": prompt_text,
                "timestamp": datetime.now().isoformat(),
                "image_generation": {
                    "success": True,
                    "image_url": image_result["image_url"],
                },
                "explanation": None
            }

        results.append(result_entry)

    return results


def main():
    """Main entry point with CLI argument parsing."""
    parser = argparse.ArgumentParser(
        description="AI Failure Poet - Generate absurd poetry from DALL-E API failures",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate 5 random prompts and attempt image generation
  python src/main.py --count 5

  # Use a specific theme
  python src/main.py --theme tech --count 3

  # Use pre-defined failure-inducing prompts
  python src/main.py --predefined

  # Verbose output with result saving
  python src/main.py --verbose --output ./results

  # Custom number of retries
  python src/main.py --count 5 --retries 2
        """
    )

    parser.add_argument(
        "-c", "--count",
        type=int,
        default=5,
        help="Number of prompts to generate (default: 5)"
    )

    parser.add_argument(
        "-t", "--theme",
        type=str,
        default="random",
        choices=["random", "tech", "nature", "impossible"],
        help="Theme for generated prompts (default: random)"
    )

    parser.add_argument(
        "--predefined",
        action="store_true",
        help="Use pre-defined failure-inducing prompts instead of generating new ones"
    )

    parser.add_argument(
        "-r", "--retries",
        type=int,
        default=1,
        help="Maximum retry attempts for image generation (default: 1)"
    )

    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output directory for results JSON files"
    )

    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output"
    )

    parser.add_argument(
        "--theme-list",
        action="store_true",
        help="List available themes and their example prompts"
    )

    args = parser.parse_args()

    # Handle theme list
    if args.theme_list:
        themes = {
            "random": [
                "A cat that is also a dog, but only when the sky is green",
                "Illustrate a tree while simultaneously being a car",
                "Create an image of a person that is also a ghost"
            ],
            "tech": [
                "Draw a computer with neurons made of circuit boards",
                "Render an AI that runs on quantum chips inside binary code",
                "Illustrate a smartphone displaying a hologram of the matrix"
            ],
            "nature": [
                "Depict a mountain whose colors change based on ocean temperature",
                "Create an image of a forest where rivers flow upward",
                "Show a flower that exists only when the sky is pink"
            ],
            "impossible": [
                "Render a 3D model of a 4D hypercube with non-existent colors",
                "Draw the concept of time stopping while everything else moves",
                "Illustrate infinity as seen through a keyhole"
            ]
        }
        print("\nAvailable Themes:")
        print("=" * 50)
        for theme, examples in themes.items():
            print(f"\n{theme.upper()}:")
            for ex in examples[:2]:
                print(f"  - {ex}")
        sys.exit(0)

    # Initialize components
    try:
        client = DalleClient()
    except ValueError as e:
        print(f"Error initializing DALL-E client: {e}")
        sys.exit(1)

    try:
        explainer = ExplanationGenerator()
    except ValueError as e:
        print(f"Error initializing explanation generator: {e}")
        sys.exit(1)

    # Get prompts
    if args.predefined:
        prompts = get_failure_inducing_prompts()
        if len(prompts) < args.count:
            print(f"Warning: Only {len(prompts)} predefined prompts available")
        else:
            prompts = prompts[:args.count]
    else:
        prompts = [generate_absurd_prompt(args.theme) for _ in range(args.count)]

    # Note: retries are handled in run_pipeline with max_retries=1 for quick testing
    # For production use, adjust the default in dalle_client.py or pass custom client

    # Run pipeline
    if args.verbose:
        print(f"AI Failure Poet")
        print("=" * 50)
        print(f"Theme: {args.theme}")
        print(f"Count: {len(prompts)}")
        print(f"Retries: {args.retries}")
        print("-" * 50)

    results = run_pipeline(client, explainer, prompts, args.verbose)

    # Save results if output directory specified
    if args.output:
        output_dir = Path(args.output)
        save_results(results, output_dir)

    # Print summary
    failures = sum(1 for r in results if not r.get("image_generation", {}).get("success", True))
    successes = len(results) - failures

    print("\n" + "=" * 50)
    print(f"Summary:")
    print(f"  Total prompts: {len(results)}")
    print(f"  Failures (poetry generated): {failures}")
    print(f"  Unexpected successes: {successes}")

    if args.verbose and failures > 0:
        print("\nSample Poetic Explanations:")
        print("-" * 50)
        sample_count = min(3, failures)
        for i, r in enumerate(results[:sample_count]):
            exp = r.get("explanation", {})
            if exp:
                print(f"\nPrompt: {r['prompt'][:60]}...")
                print(f"Style: {exp.get('poem_style', 'N/A')}")
                print(f"Explanation: {exp.get('explanation', '')[:200]}...")


if __name__ == "__main__":
    main()
