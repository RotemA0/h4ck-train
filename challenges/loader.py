"""Loads built-in challenges from JSON category files."""

import json
import os
from pathlib import Path
from typing import Optional

CATEGORIES_DIR = Path(__file__).parent / "categories"

CATEGORY_DISPLAY_NAMES = {
    "cryptography": "CRYPTOGRAPHY",
    "steganography": "STEGANOGRAPHY",
    "forensics": "FORENSICS",
    "reverse_engineering": "REVERSE ENG",
    "web_exploitation": "WEB EXPLOIT",
    "binary_pwn": "BINARY/PWN",
}

_challenges_cache: Optional[dict] = None


def load_all_challenges() -> dict:
    """Load all challenges from JSON files, keyed by category."""
    global _challenges_cache
    if _challenges_cache is not None:
        return _challenges_cache

    all_challenges = {}

    if not CATEGORIES_DIR.exists():
        return all_challenges

    for json_file in sorted(CATEGORIES_DIR.glob("*.json")):
        category_name = json_file.stem  # filename without .json
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            challenges = data.get("challenges", [])
            all_challenges[category_name] = challenges
        except (json.JSONDecodeError, OSError) as e:
            print(f"Warning: Failed to load {json_file}: {e}")

    _challenges_cache = all_challenges
    return all_challenges


def get_categories() -> list[str]:
    """Return list of available category names."""
    return list(load_all_challenges().keys())


def get_challenges_by_category(category: str) -> list[dict]:
    """Return all challenges for a given category."""
    return load_all_challenges().get(category, [])


def get_challenge_by_id(challenge_id: str) -> Optional[dict]:
    """Find a challenge by its ID across all categories."""
    for category_challenges in load_all_challenges().values():
        for ch in category_challenges:
            if ch.get("id") == challenge_id:
                return ch
    return None


def get_all_challenges_flat() -> list[dict]:
    """Return all challenges as a flat list."""
    result = []
    for challenges in load_all_challenges().values():
        result.extend(challenges)
    return result


def get_challenge_count() -> int:
    """Return total number of challenges."""
    return sum(len(v) for v in load_all_challenges().values())


def search_challenges(query: str) -> list[dict]:
    """Search challenges by title or description."""
    query = query.lower()
    results = []
    for ch in get_all_challenges_flat():
        if (query in ch.get("title", "").lower() or
                query in ch.get("description", "").lower() or
                query in ch.get("id", "").lower()):
            results.append(ch)
    return results


def invalidate_cache():
    """Force reload of challenge data."""
    global _challenges_cache
    _challenges_cache = None
