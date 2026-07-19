"""Shared helpers used across the tutorial modules."""
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)


def banner(title: str) -> None:
    """Print a readable section header so each module's console output
    reads like a walkthrough when run top to bottom."""
    line = "=" * len(title)
    print(f"\n{line}\n{title}\n{line}")
