"""Animation helpers: typing effect, flash, ASCII art display."""

import asyncio
from typing import Callable, Optional


async def typing_effect(
    text: str,
    callback: Callable[[str], None],
    delay: float = 0.02,
    skip_event: Optional[asyncio.Event] = None,
):
    """
    Simulate text appearing character by character.
    callback receives the cumulative text so far.
    skip_event: if set and triggered, dumps all text immediately.
    """
    displayed = ""
    for char in text:
        if skip_event and skip_event.is_set():
            # Skip animation — show all at once
            callback(text)
            return
        displayed += char
        callback(displayed)
        await asyncio.sleep(delay)


async def flash_effect(
    set_class: Callable[[str], None],
    remove_class: Callable[[str], None],
    css_class: str,
    flashes: int = 3,
    interval: float = 0.15,
):
    """
    Flash a CSS class on/off for visual effect.
    set_class/remove_class are called to toggle the class.
    """
    for _ in range(flashes):
        set_class(css_class)
        await asyncio.sleep(interval)
        remove_class(css_class)
        await asyncio.sleep(interval)


def format_difficulty_badge(difficulty: str) -> str:
    """Return colored difficulty label."""
    badges = {
        "easy": "[green][ EASY ][/green]",
        "medium": "[yellow][ MEDIUM ][/yellow]",
        "hard": "[red][ HARD ][/red]",
        "extreme": "[bold red][ EXTREME ][/bold red]",
    }
    return badges.get(difficulty.lower(), f"[white][{difficulty.upper()}][/white]")


def format_points_badge(points: int) -> str:
    """Return colored points display."""
    if points >= 400:
        color = "red"
    elif points >= 250:
        color = "yellow"
    else:
        color = "green"
    return f"[{color}]{points} pts[/{color}]"


def format_category_color(category: str) -> str:
    """Return category display name with color."""
    colors = {
        "cryptography": "cyan",
        "steganography": "magenta",
        "forensics": "blue",
        "reverse_engineering": "yellow",
        "web_exploitation": "red",
        "binary_pwn": "bright_red",
    }
    display = {
        "cryptography": "CRYPTO",
        "steganography": "STEG",
        "forensics": "FORENSICS",
        "reverse_engineering": "REV",
        "web_exploitation": "WEB",
        "binary_pwn": "PWN",
    }
    color = colors.get(category, "white")
    name = display.get(category, category.upper())
    return f"[{color}]{name}[/{color}]"


def build_progress_bar(solved: int, total: int, width: int = 40) -> str:
    """Build a text-based progress bar."""
    if total == 0:
        return "[dim]" + "─" * width + "[/dim]"
    pct = solved / total
    filled = int(pct * width)
    bar = "█" * filled + "░" * (width - filled)
    pct_str = f"{pct * 100:.1f}%"
    return f"[green]{bar}[/green] [cyan]{pct_str}[/cyan] ({solved}/{total})"
