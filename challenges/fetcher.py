"""Fetches additional challenges and CTF event info from online sources."""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

CTFTIME_EVENTS_URL = "https://ctftime.org/api/v1/events/?limit=10&start={start}&finish={finish}"
CHALLENGE_PACKS_URL = "https://raw.githubusercontent.com/h4cktrain/challenge-packs/main/index.json"

CACHE_DIR = Path(__file__).parent.parent / "cache"
CACHE_FILE = CACHE_DIR / "online_challenges.json"
EVENTS_CACHE = CACHE_DIR / "ctf_events.json"


def _ensure_cache_dir():
    CACHE_DIR.mkdir(exist_ok=True)


def fetch_ctf_events(timeout: int = 5) -> list[dict]:
    """Fetch upcoming CTF events from CTFtime API."""
    if not REQUESTS_AVAILABLE:
        return _get_cached_events()

    try:
        now = int(datetime.now().timestamp())
        future = now + (30 * 24 * 3600)  # 30 days ahead
        url = CTFTIME_EVENTS_URL.format(start=now, finish=future)

        headers = {"User-Agent": "H4CK.TRAIN CTF Trainer/1.0"}
        resp = requests.get(url, timeout=timeout, headers=headers)
        resp.raise_for_status()

        events = resp.json()
        _cache_events(events)
        return events

    except Exception:
        return _get_cached_events()


def fetch_challenge_pack(pack_name: str, timeout: int = 10) -> Optional[dict]:
    """Fetch a challenge pack from the online repository."""
    if not REQUESTS_AVAILABLE:
        return None

    try:
        url = f"https://raw.githubusercontent.com/h4cktrain/challenge-packs/main/{pack_name}.json"
        headers = {"User-Agent": "H4CK.TRAIN CTF Trainer/1.0"}
        resp = requests.get(url, timeout=timeout, headers=headers)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None


def list_available_packs(timeout: int = 5) -> list[dict]:
    """List available challenge packs from the online index."""
    if not REQUESTS_AVAILABLE:
        return _get_builtin_packs()

    try:
        headers = {"User-Agent": "H4CK.TRAIN CTF Trainer/1.0"}
        resp = requests.get(CHALLENGE_PACKS_URL, timeout=timeout, headers=headers)
        resp.raise_for_status()
        return resp.json().get("packs", [])
    except Exception:
        return _get_builtin_packs()


def _get_builtin_packs() -> list[dict]:
    """Return built-in offline pack info."""
    return [
        {"name": "cryptography", "description": "25 cryptography challenges (built-in)", "offline": True},
        {"name": "steganography", "description": "15 steganography challenges (built-in)", "offline": True},
        {"name": "forensics", "description": "15 forensics challenges (built-in)", "offline": True},
        {"name": "reverse_engineering", "description": "15 reverse engineering challenges (built-in)", "offline": True},
        {"name": "web_exploitation", "description": "15 web exploitation challenges (built-in)", "offline": True},
        {"name": "binary_pwn", "description": "10 binary/pwn challenges (built-in)", "offline": True},
    ]


def save_online_challenges(challenges: list[dict]):
    """Save fetched challenges to local cache."""
    _ensure_cache_dir()
    existing = _load_online_cache()
    existing_ids = {ch.get("id") for ch in existing}

    new_challenges = [ch for ch in challenges if ch.get("id") not in existing_ids]
    all_challenges = existing + new_challenges

    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(all_challenges, f, indent=2)

    return len(new_challenges)


def load_online_challenges() -> list[dict]:
    """Load cached online challenges."""
    return _load_online_cache()


def _load_online_cache() -> list[dict]:
    if not CACHE_FILE.exists():
        return []
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _cache_events(events: list[dict]):
    _ensure_cache_dir()
    with open(EVENTS_CACHE, "w", encoding="utf-8") as f:
        json.dump(events, f, indent=2)


def _get_cached_events() -> list[dict]:
    if not EVENTS_CACHE.exists():
        return _get_sample_events()
    try:
        with open(EVENTS_CACHE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return _get_sample_events()


def _get_sample_events() -> list[dict]:
    """Return sample CTF events for offline use."""
    return [
        {
            "title": "picoCTF 2024",
            "url": "https://picoctf.org",
            "start": "2024-03-01T00:00:00",
            "finish": "2024-03-31T23:59:59",
            "format": "Jeopardy",
            "description": "Annual beginner-friendly CTF competition by CMU",
            "onsite": False,
        },
        {
            "title": "HTB Cyber Apocalypse 2024",
            "url": "https://ctf.hackthebox.com",
            "start": "2024-03-13T12:00:00",
            "finish": "2024-03-18T12:00:00",
            "format": "Jeopardy",
            "description": "HackTheBox annual CTF competition",
            "onsite": False,
        },
        {
            "title": "DEF CON CTF Qualifier",
            "url": "https://quals.shallweplayaga.me",
            "start": "2024-05-04T00:00:00",
            "finish": "2024-05-05T23:59:59",
            "format": "Attack-Defense",
            "description": "World's most prestigious CTF competition qualifier",
            "onsite": False,
        },
    ]
