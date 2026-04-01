"""Tracks user progress: solved challenges, points, streaks, ranks."""

import json
import os
from datetime import datetime, date
from pathlib import Path
from typing import Optional

from assets.ascii_art import RANK_THRESHOLDS

PROGRESS_FILE = Path(__file__).parent.parent / "progress.json"


def _default_progress() -> dict:
    return {
        "user": "H4CK3R",
        "total_points": 0,
        "solved": {},        # challenge_id -> {solved_at, points_earned, hints_used, attempts}
        "attempts": {},      # challenge_id -> count
        "streak": {
            "current": 0,
            "last_solve_date": None,
            "longest": 0,
        },
        "stats": {
            "total_attempts": 0,
            "total_hints": 0,
            "sessions": 0,
        },
        "milestones": {
            "level_ups_shown": 0,
        },
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
    }


def load_progress() -> dict:
    """Load progress from file, creating default if not exists."""
    if not PROGRESS_FILE.exists():
        progress = _default_progress()
        save_progress(progress)
        return progress

    try:
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Merge with defaults for any missing keys
        defaults = _default_progress()
        for key, val in defaults.items():
            if key not in data:
                data[key] = val
        return data
    except (json.JSONDecodeError, OSError):
        return _default_progress()


def save_progress(progress: dict):
    """Save progress to file."""
    progress["updated_at"] = datetime.now().isoformat()
    PROGRESS_FILE.parent.mkdir(exist_ok=True)
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(progress, f, indent=2)


def mark_solved(progress: dict, challenge: dict, hint_used: bool = False) -> dict:
    """Mark a challenge as solved and update stats. Returns updated progress."""
    challenge_id = challenge["id"]
    points = challenge.get("points", 100)

    if hint_used:
        points = points // 2

    # Don't double-count solved challenges
    already_solved = challenge_id in progress.get("solved", {})
    if not already_solved:
        progress.setdefault("solved", {})[challenge_id] = {
            "solved_at": datetime.now().isoformat(),
            "points_earned": points,
            "hints_used": hint_used,
            "attempts": progress.get("attempts", {}).get(challenge_id, 0) + 1,
            "category": challenge.get("category", "unknown"),
            "difficulty": challenge.get("difficulty", "unknown"),
        }
        progress["total_points"] = progress.get("total_points", 0) + points
        _update_streak(progress)

    return progress


def record_attempt(progress: dict, challenge_id: str) -> dict:
    """Record a failed attempt."""
    attempts = progress.setdefault("attempts", {})
    attempts[challenge_id] = attempts.get(challenge_id, 0) + 1
    stats = progress.setdefault("stats", {})
    stats["total_attempts"] = stats.get("total_attempts", 0) + 1
    return progress


def record_hint(progress: dict, challenge_id: str) -> dict:
    """Record hint usage."""
    stats = progress.setdefault("stats", {})
    stats["total_hints"] = stats.get("total_hints", 0) + 1
    return progress


def _update_streak(progress: dict):
    """Update daily solve streak."""
    today = date.today().isoformat()
    streak = progress.setdefault("streak", {"current": 0, "last_solve_date": None, "longest": 0})

    last_date = streak.get("last_solve_date")

    if last_date is None:
        streak["current"] = 1
    elif last_date == today:
        pass  # Same day, no change
    else:
        last = date.fromisoformat(last_date)
        today_date = date.today()
        diff = (today_date - last).days

        if diff == 1:
            streak["current"] = streak.get("current", 0) + 1
        elif diff > 1:
            streak["current"] = 1  # Streak broken

    streak["last_solve_date"] = today
    streak["longest"] = max(streak.get("longest", 0), streak.get("current", 0))


def is_solved(progress: dict, challenge_id: str) -> bool:
    return challenge_id in progress.get("solved", {})


def get_solved_count(progress: dict) -> int:
    return len(progress.get("solved", {}))


def get_rank(progress: dict) -> str:
    """Return current rank based on total points."""
    points = progress.get("total_points", 0)
    rank = "Script Kiddie"
    for threshold, rank_name in RANK_THRESHOLDS:
        if points >= threshold:
            rank = rank_name
    return rank


def get_solved_count_for_category(progress: dict, category: str) -> int:
    """Count solved challenges in a specific category."""
    return sum(
        1 for v in progress.get("solved", {}).values()
        if v.get("category") == category
    )


def should_show_level_up(progress: dict) -> bool:
    """Check if we should show level up animation (every 10 solves)."""
    solved_count = get_solved_count(progress)
    last_shown = progress.get("milestones", {}).get("level_ups_shown", 0)
    return solved_count > 0 and solved_count % 10 == 0 and solved_count // 10 > last_shown


def mark_level_up_shown(progress: dict) -> dict:
    """Mark that level up has been shown."""
    milestones = progress.setdefault("milestones", {})
    solved_count = get_solved_count(progress)
    milestones["level_ups_shown"] = solved_count // 10
    return progress


def reset_progress() -> dict:
    """Reset all progress."""
    progress = _default_progress()
    save_progress(progress)
    return progress


def get_stats_summary(progress: dict) -> dict:
    """Get a summary of user stats for display."""
    solved = progress.get("solved", {})
    cats = {}
    for v in solved.values():
        cat = v.get("category", "unknown")
        cats[cat] = cats.get(cat, 0) + 1

    return {
        "total_points": progress.get("total_points", 0),
        "solved_count": len(solved),
        "streak": progress.get("streak", {}).get("current", 0),
        "longest_streak": progress.get("streak", {}).get("longest", 0),
        "total_attempts": progress.get("stats", {}).get("total_attempts", 0),
        "total_hints": progress.get("stats", {}).get("total_hints", 0),
        "rank": get_rank(progress),
        "by_category": cats,
    }
