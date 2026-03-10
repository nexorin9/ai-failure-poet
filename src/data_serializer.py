"""
Data Serializer - Handles result persistence for AI Failure Poet.

This module provides functionality to:
- Serialize results to JSON format
- Save/load results from files
- Query and filter saved results
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


def ensure_directory(dir_path: Path) -> None:
    """Ensure a directory exists, creating it if necessary."""
    dir_path.mkdir(parents=True, exist_ok=True)


def serialize_result(result: dict) -> str:
    """
    Serialize a single result to JSON string.

    Args:
        result: Dictionary containing the result data

    Returns:
        JSON string representation
    """
    return json.dumps(result, indent=2, ensure_ascii=False)


def save_results_to_file(
    results: List[Dict[str, Any]],
    output_dir: Path,
    filename: Optional[str] = None
) -> Path:
    """
    Save results to a JSON file.

    Args:
        results: List of result dictionaries
        output_dir: Directory to save the file
        filename: Optional filename. If not provided, generates timestamp-based name

    Returns:
        Path to the saved file
    """
    ensure_directory(output_dir)

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"results_{timestamp}.json"

    filepath = output_dir / filename

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    return filepath


def load_results_from_file(filepath: Path) -> List[Dict[str, Any]]:
    """
    Load results from a JSON file.

    Args:
        filepath: Path to the JSON file

    Returns:
        List of result dictionaries
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_example_results(
    results: List[Dict[str, Any]],
    output_dir: Path = Path(__file__).parent.parent / "data"
) -> None:
    """
    Save example results for documentation.

    Args:
        results: List of result dictionaries
        output_dir: Directory to save examples.json
    """
    ensure_directory(output_dir)
    filepath = output_dir / "examples.json"

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"Example results saved to: {filepath}")


def filter_results_by_status(
    results: List[Dict[str, Any]],
    status: str = "failed"
) -> List[Dict[str, Any]]:
    """
    Filter results by their generation status.

    Args:
        results: List of result dictionaries
        status: Status to filter by ('failed' or 'success')

    Returns:
        Filtered list of results
    """
    if status == "failed":
        return [
            r for r in results
            if not r.get("image_generation", {}).get("success", True)
        ]
    else:
        return [
            r for r in results
            if r.get("image_generation", {}).get("success", False)
        ]


def get_summary_stats(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Calculate summary statistics from results.

    Args:
        results: List of result dictionaries

    Returns:
        Dictionary containing summary statistics
    """
    total = len(results)
    failed = sum(1 for r in results if not r.get("image_generation", {}).get("success", True))
    success = total - failed

    return {
        "total": total,
        "failed": failed,
        "success": success,
        "failure_rate": f"{(failed / total * 100):.1f}%" if total > 0 else "0%"
    }


# Convenience functions for CLI usage
def save_to_output(results: List[Dict[str, Any]], output_path: str) -> Path:
    """
    Save results to a specified output path.

    Args:
        results: List of result dictionaries
        output_path: File path or directory

    Returns:
        Path to the saved file
    """
    output_dir = Path(output_path)
    return save_results_to_file(results, output_dir.parent if output_dir.suffix else output_dir)


def load_from_input(input_path: str) -> List[Dict[str, Any]]:
    """
    Load results from a specified input path.

    Args:
        input_path: File path

    Returns:
        List of result dictionaries
    """
    return load_results_from_file(Path(input_path))


if __name__ == "__main__":
    # Demo usage
    print("Data Serializer Demo")
    print("=" * 50)

    # Create sample results
    sample_results = [
        {
            "prompt": "A cat that is also a dog",
            "timestamp": datetime.now().isoformat(),
            "image_generation": {
                "success": False,
                "error_type": "content_policy_violation",
                "error_message": "Prompt contains prohibited content"
            },
            "explanation": {
                "explanation": "The AI detected a quantum superposition in the prompt.",
                "poem_style": "philosophical",
                "analysis": "The cat/dog duality violates the observer effect."
            }
        }
    ]

    # Save to file
    output_dir = Path(__file__).parent.parent / "data"
    filepath = save_results_to_file(sample_results, output_dir)
    print(f"Saved to: {filepath}")

    # Load from file
    loaded = load_results_from_file(filepath)
    print(f"Loaded {len(loaded)} results")

    # Calculate stats
    stats = get_summary_stats(loaded)
    print(f"\nStats: {stats}")
