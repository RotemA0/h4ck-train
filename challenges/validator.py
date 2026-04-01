"""Validates submitted flags against challenge answers."""

import hashlib
import re


def normalize_flag(flag: str) -> str:
    """Normalize a flag for comparison."""
    return flag.strip().lower()


def check_flag(submitted: str, challenge: dict) -> bool:
    """
    Check if the submitted flag is correct.
    Returns True if correct.
    """
    correct_flag = challenge.get("flag", "")
    solution_type = challenge.get("solution_type", "text")

    if solution_type == "text":
        return _check_text(submitted, correct_flag)
    elif solution_type == "regex":
        return _check_regex(submitted, correct_flag)
    elif solution_type == "hash":
        return _check_hash(submitted, correct_flag)
    else:
        return _check_text(submitted, correct_flag)


def _check_text(submitted: str, correct: str) -> bool:
    """Case-insensitive exact match."""
    return normalize_flag(submitted) == normalize_flag(correct)


def _check_regex(submitted: str, pattern: str) -> bool:
    """Regex match for flexible flag formats."""
    try:
        return bool(re.fullmatch(pattern, submitted.strip(), re.IGNORECASE))
    except re.error:
        return False


def _check_hash(submitted: str, correct_hash: str) -> bool:
    """Compare hash of submitted answer."""
    submitted_hash = hashlib.sha256(submitted.strip().encode()).hexdigest()
    return submitted_hash == correct_hash


def extract_flag_from_input(user_input: str) -> str:
    """
    Try to extract a flag from user input.
    Handles cases where users might type extra text.
    """
    user_input = user_input.strip()

    # Try to find flag{...} pattern
    match = re.search(r'flag\{[^}]*\}', user_input, re.IGNORECASE)
    if match:
        return match.group(0)

    return user_input


def validate_flag_format(flag: str) -> bool:
    """Check if a string looks like a valid CTF flag."""
    return bool(re.match(r'^flag\{.+\}$', flag.strip(), re.IGNORECASE))
