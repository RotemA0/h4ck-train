"""Main Textual application for H4CK.TRAIN."""

import asyncio
from typing import Optional

from textual.app import App, ComposeResult
from textual.widgets import Input, Static, Label
from textual.containers import Horizontal, Vertical, Container
from textual import events

from challenges.loader import (
    load_all_challenges, get_categories, get_challenges_by_category,
    get_challenge_by_id, get_challenge_count, get_all_challenges_flat,
)
from challenges.validator import check_flag, extract_flag_from_input
from challenges.fetcher import fetch_ctf_events, list_available_packs
from progress.tracker import (
    load_progress, save_progress, mark_solved, record_attempt,
    record_hint, get_stats_summary, is_solved, reset_progress,
    should_show_level_up, mark_level_up_shown, get_solved_count,
)
from assets.ascii_art import ACCESS_GRANTED, ACCESS_DENIED, LEVEL_UP, BOOT_SEQUENCE
from ui.panels import HeaderBar, CategoryPanel, ChallengePanel, BottomBar
from ui.tools_panel import ToolsPanel, TOOLS, TOOL_BY_NAME
from ui.animations import typing_effect


CSS = """
Screen {
    background: #0a0a0a;
    color: #00ff41;
}

#header-bar {
    height: 1;
    background: #001100;
    color: #00ff41;
    border-bottom: solid #00ff41;
    padding: 0 2;
}

#main-container {
    height: 1fr;
}

#left-panel {
    width: 32;
    border-right: solid #00ff41;
    background: #050f05;
    overflow-y: auto;
    padding: 1;
}

#challenge-panel {
    width: 1fr;
    background: #030a03;
    padding: 1 2;
    overflow-y: auto;
}

#tools-panel {
    width: 38;
    border-left: solid #00ff41;
    background: #030808;
    padding: 1;
    display: none;
}

#tools-panel.tools-visible {
    display: block;
}

#tools-output {
    width: 1fr;
}

#input-area {
    height: 3;
    border-top: solid #00ff41;
    background: #001100;
    padding: 0 1;
}

#cmd-input {
    background: #001100;
    color: #00ff41;
    border: none;
    height: 1;
}

#cmd-label {
    color: #00ff41;
    width: 12;
}

#bottom-bar {
    height: 1;
    background: #001100;
    color: #00ff41;
    border-top: solid #005500;
    padding: 0 1;
}

.flash-green {
    background: #003300;
}

.flash-red {
    background: #330000;
}

HeaderBar {
    color: #00ff41;
}

CategoryPanel {
    color: #00ff41;
}

ChallengePanel {
    color: #00ff41;
}

ToolsPanel {
    color: #00ff41;
}
"""


class H4CKTrainApp(App):
    """Main CTF Training Terminal Application."""

    CSS = CSS
    TITLE = "H4CK.TRAIN :: CTF Training Terminal"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._progress = load_progress()
        self._current_challenge: Optional[dict] = None
        self._current_category:  Optional[str]  = None
        self._hint_pending   = False
        self._typing_skip    = asyncio.Event()
        self._booted         = False
        # Tools panel state
        self._tools_open     = False
        self._tools_awaiting_input = False  # True after tool is selected, waiting for data

    # ─── Layout ────────────────────────────────────────────────────────────

    def compose(self) -> ComposeResult:
        yield HeaderBar(id="header-bar")
        with Horizontal(id="main-container"):
            yield CategoryPanel(id="left-panel")
            yield ChallengePanel(id="challenge-panel")
            yield ToolsPanel(id="tools-panel")
        with Horizontal(id="input-area"):
            yield Label("[green]H4CK>[/green] ", id="cmd-label")
            yield Input(placeholder="enter command...", id="cmd-input")
        yield BottomBar(id="bottom-bar")

    # ─── Lifecycle ─────────────────────────────────────────────────────────

    def on_mount(self) -> None:
        self._refresh_header()
        self._refresh_category_panel()
        self._refresh_bottom_bar()
        self.query_one("#cmd-input", Input).focus()
        self.set_timer(0.3, self._boot_sequence)

    async def _boot_sequence(self):
        panel = self.query_one("#challenge-panel", ChallengePanel)
        for msg in BOOT_SEQUENCE:
            panel.add_output(f"[green]>[/green] {msg}")
            await asyncio.sleep(0.15)
        panel.add_output("")
        panel.add_output("[cyan]Type [green]help[/green] for commands · [green]list[/green] to browse · [green]Ctrl+T[/green] for tools[/cyan]")
        self._booted = True

    # ─── Input Handling ────────────────────────────────────────────────────

    def on_input_submitted(self, event: Input.Submitted) -> None:
        raw = event.value.strip()
        event.input.value = ""
        if not raw:
            return
        self._typing_skip.set()
        self._typing_skip.clear()
        self._handle_command(raw)

    def on_key(self, event: events.Key) -> None:
        """Space skips typing animation; Ctrl+T toggles tools panel."""
        if event.key == "space":
            self._typing_skip.set()
        elif event.key == "ctrl+t":
            event.prevent_default()
            self._toggle_tools()

    def _handle_command(self, raw: str) -> None:
        # ── Tools-panel routing ──────────────────────────────────────────
        if self._tools_open:
            handled = self._handle_tools_input(raw)
            if handled:
                return

        parts = raw.strip().split(maxsplit=1)
        cmd   = parts[0].lower()
        arg   = parts[1] if len(parts) > 1 else ""

        commands = {
            "list":    self._cmd_list,
            "ls":      self._cmd_list,
            "select":  self._cmd_select,
            "s":       self._cmd_select,
            "answer":  self._cmd_answer,
            "a":       self._cmd_answer,
            "submit":  self._cmd_answer,
            "hint":    self._cmd_hint,
            "h":       self._cmd_hint,
            "skip":    self._cmd_skip,
            "stats":   self._cmd_stats,
            "fetch":   self._cmd_fetch,
            "clear":   self._cmd_clear,
            "help":    self._cmd_help,
            "back":    self._cmd_back,
            "tools":   self._cmd_tools,
            "reset":   self._cmd_reset,
            "exit":    self._cmd_exit,
            "quit":    self._cmd_exit,
            "q":       self._cmd_exit,
            "y":       self._cmd_confirm_y,
            "n":       self._cmd_confirm_n,
        }

        handler = commands.get(cmd)
        if handler:
            handler(arg)
        elif raw.lower().startswith("flag{"):
            self._cmd_answer(raw)
        else:
            self._output(f"[red]Unknown command:[/red] [white]{raw}[/white]  — type [green]help[/green]")

    # ─── Tools Panel Logic ─────────────────────────────────────────────────

    def _toggle_tools(self):
        if self._tools_open:
            self._close_tools()
        else:
            self._open_tools()

    def _open_tools(self):
        self._tools_open = True
        panel = self.query_one("#tools-panel", ToolsPanel)
        panel.add_class("tools-visible")
        panel.clear_tool()
        self._set_prompt("[green]TOOL>[/green]")
        self._refresh_bottom_bar()
        self._bottom_msg("[cyan]Tools panel open — type number (1-11) or name to select a tool[/cyan]")

    def _close_tools(self):
        self._tools_open = False
        self._tools_awaiting_input = False
        panel = self.query_one("#tools-panel", ToolsPanel)
        panel.remove_class("tools-visible")
        panel.clear_tool()
        self._set_prompt("[green]H4CK>[/green]")
        self._refresh_bottom_bar()
        self._bottom_msg("[dim]Tools panel closed[/dim]")

    def _set_prompt(self, markup: str):
        self.query_one("#cmd-label", Label).update(markup + " ")

    def _handle_tools_input(self, raw: str) -> bool:
        """
        Handle input while the tools panel is open.
        Returns True if the input was consumed by the tools panel.
        """
        # Always allow closing via 'tools' command
        if raw.strip().lower() == "tools":
            self._close_tools()
            return True

        tp = self.query_one("#tools-panel", ToolsPanel)

        # Shortcut: "N:data" runs tool N with data in one step (e.g. "6:KEY:deadbeef")
        colon_match = raw.split(":", 1)
        if len(colon_match) == 2:
            potential_num = colon_match[0].strip()
            potential_data = colon_match[1]
            try:
                n = int(potential_num)
                if 1 <= n <= len(TOOLS):
                    tp.select_tool(str(n))
                    tp.run_tool(potential_data)
                    self._tools_awaiting_input = False
                    self._set_prompt("[green]TOOL>[/green]")
                    return True
            except ValueError:
                pass

        # Always try to select a tool first (number or name).
        # This allows switching tools even when one is already active.
        if tp.select_tool(raw):
            self._tools_awaiting_input = True
            self._bottom_msg("[cyan]Tool selected — paste your data and press Enter[/cyan]")
            return True

        # No tool matched the input as a selector.
        if not tp.has_active_tool():
            # Nothing selected and not a recognizable tool — pass to main handler.
            return False

        # A tool IS active — treat the input as data and run it.
        tp.run_tool(raw)
        self._tools_awaiting_input = False
        self._bottom_msg("[green]Tool ran — select another tool or type a command[/green]")
        return True

    def _cmd_tools(self, arg: str):
        self._toggle_tools()

    # ─── Back Navigation ───────────────────────────────────────────────────

    def _cmd_back(self, arg: str):
        """
        Smart back: challenge → challenge list → category list.
        Preserves current category when backing out of a challenge.
        """
        if self._current_challenge is not None:
            # Level 2 → Level 1: go back to challenge list for this category
            cat = self._current_challenge.get("category") or self._current_category
            self._current_challenge = None

            if cat:
                self._current_category = cat
                challenges = get_challenges_by_category(cat)
                stats = get_stats_summary(self._progress)

                cat_panel = self.query_one("#left-panel", CategoryPanel)
                cat_panel.show_challenges_for(cat, challenges, stats)

                self._list_challenges(cat, challenges)
                self._bottom_msg(f"[dim]Back to {cat} challenge list[/dim]")
            else:
                # Fallback: go all the way to categories
                self._current_category = None
                self._go_to_categories()

        elif self._current_category is not None:
            # Level 1 → Level 0: go back to category list
            self._current_category = None
            self._go_to_categories()

        else:
            # Already at root
            self._output("[dim]Already at the top level.[/dim]")

    def _go_to_categories(self):
        categories = get_categories()
        stats = get_stats_summary(self._progress)

        cat_panel = self.query_one("#left-panel", CategoryPanel)
        cat_panel.show_categories()
        cat_panel.set_data(categories, stats)

        panel = self.query_one("#challenge-panel", ChallengePanel)
        panel.clear_challenge()
        panel.clear_output()
        self._list_categories(categories)
        self._bottom_msg("[dim]Back to categories[/dim]")

    # ─── Commands ──────────────────────────────────────────────────────────

    def _cmd_list(self, arg: str):
        categories = get_categories()
        if not categories:
            self._output("[red]No challenges found![/red]")
            return

        if arg:
            cat = self._resolve_category(arg)
            if cat:
                self._show_category(cat)
            else:
                self._output(f"[red]Unknown category:[/red] {arg}")
            return

        if self._current_category:
            challenges = get_challenges_by_category(self._current_category)
            self._list_challenges(self._current_category, challenges)
        else:
            self._list_categories(categories)

    def _list_categories(self, categories: list):
        panel = self.query_one("#challenge-panel", ChallengePanel)
        panel.clear_challenge()
        panel.clear_output()

        stats = get_stats_summary(self._progress)
        from challenges.loader import CATEGORY_DISPLAY_NAMES
        from assets.ascii_art import CATEGORY_ICONS

        panel.add_output("[bold green]=== AVAILABLE CATEGORIES ===[/bold green]")
        panel.add_output("")
        for cat in categories:
            display    = CATEGORY_DISPLAY_NAMES.get(cat, cat.upper())
            challenges = get_challenges_by_category(cat)
            total      = len(challenges)
            solved     = stats.get("by_category", {}).get(cat, 0)
            panel.add_output(f"  [cyan]{cat}[/cyan] — [white]{display}[/white] ({solved}/{total} solved)")

        panel.add_output("")
        panel.add_output("[dim]Use [cyan]list <category>[/cyan] or [cyan]select <id>[/cyan] to load a challenge.[/dim]")

    def _list_challenges(self, category: str, challenges: list):
        panel = self.query_one("#challenge-panel", ChallengePanel)
        panel.clear_challenge()
        panel.clear_output()

        from challenges.loader import CATEGORY_DISPLAY_NAMES
        display = CATEGORY_DISPLAY_NAMES.get(category, category.upper())
        panel.add_output(f"[bold green]=== {display} CHALLENGES ===[/bold green]")
        panel.add_output("")

        diff_colors = {"easy": "green", "medium": "yellow", "hard": "red"}
        for ch in challenges:
            ch_id       = ch.get("id", "")
            title       = ch.get("title", "")
            diff        = ch.get("difficulty", "easy")
            pts         = ch.get("points", 100)
            color       = diff_colors.get(diff, "white")
            solved_mark = "[green]✓[/green]" if is_solved(self._progress, ch_id) else "[dim]○[/dim]"
            panel.add_output(
                f"  {solved_mark} [bold]{ch_id}[/bold] [{color}]{diff}[/{color}] "
                f"[yellow]{pts}pts[/yellow] — [white]{title}[/white]"
            )

        panel.add_output("")
        panel.add_output("[dim]Use [cyan]select <id>[/cyan] to load a challenge · [cyan]back[/cyan] to go up[/dim]")

    def _show_category(self, category: str):
        self._current_category = category
        challenges = get_challenges_by_category(category)
        cat_panel  = self.query_one("#left-panel", CategoryPanel)
        cat_panel.show_challenges_for(category, challenges, get_stats_summary(self._progress))
        self._list_challenges(category, challenges)
        self._refresh_bottom_bar()

    def _resolve_category(self, arg: str) -> Optional[str]:
        categories = get_categories()
        arg_lower  = arg.lower()
        if arg_lower in categories:
            return arg_lower
        for cat in categories:
            if arg_lower in cat or cat.startswith(arg_lower):
                return cat
        from challenges.loader import CATEGORY_DISPLAY_NAMES
        for cat, display in CATEGORY_DISPLAY_NAMES.items():
            if arg_lower in display.lower():
                return cat
        return None

    def _cmd_select(self, arg: str):
        if not arg:
            self._output("[red]Usage:[/red] select <challenge_id>")
            return

        challenge = get_challenge_by_id(arg)
        if not challenge:
            from challenges.loader import search_challenges
            results = search_challenges(arg)
            if results:
                panel = self.query_one("#challenge-panel", ChallengePanel)
                panel.clear_challenge()
                panel.clear_output()
                panel.add_output(f"[yellow]No exact match for '{arg}'. Did you mean:[/yellow]")
                for r in results[:5]:
                    panel.add_output(f"  [cyan]{r['id']}[/cyan] — {r['title']}")
            else:
                self._output(f"[red]Challenge not found:[/red] {arg}")
            return

        self._load_challenge(challenge)

    def _load_challenge(self, challenge: dict):
        self._current_challenge = challenge
        self._hint_pending      = False

        solved = is_solved(self._progress, challenge["id"])
        panel  = self.query_one("#challenge-panel", ChallengePanel)
        panel.set_challenge(challenge, is_solved=solved)

        category = challenge.get("category", "")
        if category != self._current_category:
            self._current_category = category
            challenges = get_challenges_by_category(category)
            cat_panel  = self.query_one("#left-panel", CategoryPanel)
            cat_panel.show_challenges_for(category, challenges, get_stats_summary(self._progress))

        self._bottom_msg(f"Challenge loaded: {challenge['id']} · [dim]back[/dim] to return")

        self._typing_skip.clear()
        asyncio.create_task(self._animate_description(challenge))

    async def _animate_description(self, challenge: dict):
        description = challenge.get("description", "")
        panel       = self.query_one("#challenge-panel", ChallengePanel)

        def update_cb(text):
            panel.update_description(text)

        await typing_effect(description, update_cb, delay=0.008, skip_event=self._typing_skip)

    def _cmd_answer(self, arg: str):
        if not self._current_challenge:
            self._output("[red]No challenge loaded.[/red] Use [cyan]select <id>[/cyan] first.")
            return

        if not arg:
            self._output("[red]Usage:[/red] answer <flag>  or  flag{...}")
            return

        if self._hint_pending:
            if arg.lower() in ("y", "yes"):
                self._give_hint()
                return
            else:
                self._hint_pending = False
                self._output("[dim]Hint cancelled.[/dim]")
                return

        submitted = extract_flag_from_input(arg)
        challenge = self._current_challenge

        if is_solved(self._progress, challenge["id"]):
            self._output(f"[yellow]Already solved![/yellow] Flag: [green]{challenge['flag']}[/green]")
            return

        if check_flag(submitted, challenge):
            self._on_correct()
        else:
            self._on_incorrect(submitted)

    def _on_correct(self):
        challenge  = self._current_challenge
        hint_used  = self._progress.get("hints_pending", {}).get(challenge["id"], False)

        self._progress = mark_solved(self._progress, challenge, hint_used=hint_used)
        # Clear hint-pending marker now that it's solved
        self._progress.get("hints_pending", {}).pop(challenge["id"], None)
        save_progress(self._progress)

        panel = self.query_one("#challenge-panel", ChallengePanel)
        panel.add_output("")
        panel.add_output("[bold green]╔══════════════════════════╗[/bold green]")
        panel.add_output("[bold green]║    ACCESS GRANTED  ✓     ║[/bold green]")
        panel.add_output("[bold green]╚══════════════════════════╝[/bold green]")

        pts = self._progress["solved"][challenge["id"]]["points_earned"]
        panel.add_output(f"[green]+{pts} points![/green] [cyan]Challenge: {challenge['title']}[/cyan]")
        panel.add_output("[dim]Type [cyan]back[/cyan] to return to the list or [cyan]skip[/cyan] for next challenge.[/dim]")
        panel.add_output("")

        # Also refresh left panel to show new solve checkmark
        if self._current_category:
            challenges = get_challenges_by_category(self._current_category)
            self.query_one("#left-panel", CategoryPanel).show_challenges_for(
                self._current_category, challenges, get_stats_summary(self._progress)
            )

        self._refresh_header()
        self._refresh_bottom_bar()
        self._bottom_msg(f"[green]Correct! +{pts} pts[/green]")

        asyncio.create_task(self._flash_correct())

        if should_show_level_up(self._progress):
            asyncio.create_task(self._show_level_up())

    async def _flash_correct(self):
        panel = self.query_one("#challenge-panel", ChallengePanel)
        for _ in range(3):
            panel.add_class("flash-green")
            await asyncio.sleep(0.1)
            panel.remove_class("flash-green")
            await asyncio.sleep(0.1)

    async def _show_level_up(self):
        await asyncio.sleep(0.5)
        panel = self.query_one("#challenge-panel", ChallengePanel)
        panel.add_output("")
        panel.add_output("[bold yellow]╔══════════════════════════╗[/bold yellow]")
        panel.add_output("[bold yellow]║    ★  LEVEL UP!  ★      ║[/bold yellow]")
        panel.add_output("[bold yellow]╚══════════════════════════╝[/bold yellow]")
        solved = get_solved_count(self._progress)
        panel.add_output(f"[yellow]{solved} challenges solved! Keep going![/yellow]")
        self._progress = mark_level_up_shown(self._progress)
        save_progress(self._progress)

    def _on_incorrect(self, submitted: str):
        self._progress = record_attempt(self._progress, self._current_challenge["id"])
        save_progress(self._progress)

        panel = self.query_one("#challenge-panel", ChallengePanel)
        panel.add_output("")
        panel.add_output("[bold red]╔══════════════════════════╗[/bold red]")
        panel.add_output("[bold red]║    ACCESS DENIED   ✗     ║[/bold red]")
        panel.add_output("[bold red]╚══════════════════════════╝[/bold red]")
        panel.add_output(f"[red]Incorrect:[/red] [dim]{submitted[:50]}[/dim]")
        panel.add_output("[dim]Try again · type [cyan]hint[/cyan] for help · [cyan]Ctrl+T[/cyan] for tools[/dim]")

        asyncio.create_task(self._flash_incorrect())
        self._bottom_msg("[red]Wrong answer — keep trying![/red]")

    async def _flash_incorrect(self):
        panel = self.query_one("#challenge-panel", ChallengePanel)
        for _ in range(3):
            panel.add_class("flash-red")
            await asyncio.sleep(0.1)
            panel.remove_class("flash-red")
            await asyncio.sleep(0.1)

    def _cmd_hint(self, arg: str):
        if not self._current_challenge:
            self._output("[red]No challenge loaded.[/red]")
            return

        if is_solved(self._progress, self._current_challenge["id"]):
            self._output("[yellow]Already solved — no hint needed![/yellow]")
            return

        pts = self._current_challenge.get("points", 100)
        self._hint_pending = True
        panel = self.query_one("#challenge-panel", ChallengePanel)
        panel.add_output(f"[yellow]⚠ Hint costs 50% of points ({pts//2} pts instead of {pts}).[/yellow]")
        panel.add_output("[yellow]Type [green]y[/green] to confirm, [red]n[/red] to cancel.[/yellow]")

    def _give_hint(self):
        self._hint_pending = False
        challenge = self._current_challenge
        hint      = challenge.get("hint", "No hint available.")

        self._progress = record_hint(self._progress, challenge["id"])
        self._progress.setdefault("hints_pending", {})[challenge["id"]] = True
        save_progress(self._progress)

        panel = self.query_one("#challenge-panel", ChallengePanel)
        panel.add_output(f"[yellow]HINT:[/yellow] [white]{hint}[/white]")
        self._bottom_msg("[yellow]Hint used — 50% points if solved[/yellow]")

    def _cmd_confirm_y(self, arg: str):
        if self._hint_pending:
            self._give_hint()
        else:
            self._output("[dim]Nothing to confirm.[/dim]")

    def _cmd_confirm_n(self, arg: str):
        if self._hint_pending:
            self._hint_pending = False
            self._output("[dim]Cancelled.[/dim]")
        else:
            self._output("[dim]Nothing to cancel.[/dim]")

    def _cmd_skip(self, arg: str):
        if not self._current_challenge:
            self._output("[red]No challenge loaded.[/red]")
            return

        category   = self._current_challenge.get("category", "")
        challenges = get_challenges_by_category(category)
        current_id = self._current_challenge["id"]

        for i, ch in enumerate(challenges):
            if ch["id"] == current_id:
                if i + 1 < len(challenges):
                    self._load_challenge(challenges[i + 1])
                else:
                    self._output("[yellow]No more challenges in this category. Type [cyan]back[/cyan] to pick another.[/yellow]")
                return

        self._output("[dim]Could not find next challenge.[/dim]")

    def _cmd_stats(self, arg: str):
        stats = get_stats_summary(self._progress)
        panel = self.query_one("#challenge-panel", ChallengePanel)
        panel.clear_challenge()
        panel.clear_output()

        total = get_challenge_count()
        panel.add_output("[bold green]=== YOUR STATS ===[/bold green]")
        panel.add_output("")
        panel.add_output(f"  [cyan]Rank:[/cyan]          [yellow]{stats['rank']}[/yellow]")
        panel.add_output(f"  [cyan]Total Points:[/cyan]  [green]{stats['total_points']}[/green]")
        panel.add_output(f"  [cyan]Solved:[/cyan]        [green]{stats['solved_count']}/{total}[/green]")
        panel.add_output(f"  [cyan]Streak:[/cyan]        [yellow]{stats['streak']} days[/yellow] (best: {stats['longest_streak']})")
        panel.add_output(f"  [cyan]Total Attempts:[/cyan][white]{stats['total_attempts']}[/white]")
        panel.add_output(f"  [cyan]Hints Used:[/cyan]    [yellow]{stats['total_hints']}[/yellow]")
        panel.add_output("")
        panel.add_output("[dim]─── BY CATEGORY ───[/dim]")

        from challenges.loader import CATEGORY_DISPLAY_NAMES
        for cat, count in stats.get("by_category", {}).items():
            display   = CATEGORY_DISPLAY_NAMES.get(cat, cat)
            total_cat = len(get_challenges_by_category(cat))
            panel.add_output(f"  [cyan]{display}:[/cyan] [green]{count}/{total_cat}[/green]")

        panel.add_output("")
        panel.add_output("[dim]Type [cyan]list[/cyan] to continue training.[/dim]")

    def _cmd_fetch(self, arg: str):
        panel = self.query_one("#challenge-panel", ChallengePanel)
        panel.clear_challenge()
        panel.clear_output()
        panel.add_output("[cyan]Fetching online CTF data...[/cyan]")
        asyncio.create_task(self._fetch_online())

    async def _fetch_online(self):
        panel = self.query_one("#challenge-panel", ChallengePanel)
        try:
            events = fetch_ctf_events(timeout=5)
            panel.add_output(f"[green]Found {len(events)} upcoming CTF events:[/green]")
            panel.add_output("")
            for event in events[:8]:
                title = event.get("title", "Unknown")
                start = event.get("start", "TBD")[:10]
                fmt   = event.get("format", "?")
                panel.add_output(f"  [cyan]▶[/cyan] [white]{title}[/white] [{fmt}] — [yellow]{start}[/yellow]")
            panel.add_output("")
            panel.add_output("[dim]Visit ctftime.org for full event details.[/dim]")
        except Exception as e:
            panel.add_output(f"[red]Fetch failed:[/red] {e}")
            panel.add_output("[dim]Running in offline mode with built-in challenges.[/dim]")

    def _cmd_clear(self, arg: str):
        panel = self.query_one("#challenge-panel", ChallengePanel)
        panel.clear_challenge()
        panel.clear_output()

    def _cmd_help(self, arg: str):
        panel = self.query_one("#challenge-panel", ChallengePanel)
        panel.clear_challenge()
        panel.clear_output()

        panel.add_output("[bold green]=== H4CK.TRAIN COMMANDS ===[/bold green]")
        panel.add_output("")
        cmds = [
            ("list",              "Show all categories"),
            ("list <category>",   "Show challenges in category"),
            ("select <id>",       "Load a challenge (e.g. select crypto_001)"),
            ("answer <flag>",     "Submit your answer (e.g. answer flag{...})"),
            ("flag{...}",         "Shortcut — submit flag directly"),
            ("hint",              "Get hint (costs 50% of points, y/n confirm)"),
            ("y / n",             "Confirm or cancel hint request"),
            ("skip",              "Skip to next challenge in category"),
            ("back",              "Go back (challenge→list→categories)"),
            ("tools",             "Toggle tools panel (also: Ctrl+T)"),
            ("stats",             "Show your progress and rankings"),
            ("fetch",             "Fetch upcoming CTF events online"),
            ("clear",             "Clear the screen"),
            ("reset progress",    "⚠ Reset ALL progress (irreversible!)"),
            ("exit / quit",       "Exit H4CK.TRAIN"),
        ]
        for cmd, desc in cmds:
            panel.add_output(f"  [green]{cmd:<25}[/green] [dim]{desc}[/dim]")

        panel.add_output("")
        panel.add_output("[bold green]=== TOOLS PANEL COMMANDS ===[/bold green]")
        panel.add_output("[dim](active when tools panel is open)[/dim]")
        panel.add_output("")
        panel.add_output("  [green]Ctrl+T[/green]               Toggle tools panel")
        panel.add_output("  [green]tools[/green]                Toggle tools panel")
        panel.add_output("  [green]1-11 or name[/green]         Select a tool")
        panel.add_output("  [green]<data>[/green]               Run selected tool on data")
        panel.add_output("  [green]N:data[/green]               Select tool N and run (e.g. 1:hello)")
        panel.add_output("")
        panel.add_output("[dim]Categories: cryptography, steganography, forensics,")
        panel.add_output("            reverse_engineering, web_exploitation, binary_pwn[/dim]")

    def _cmd_reset(self, arg: str):
        if "progress" in arg.lower():
            self._progress         = reset_progress()
            self._current_challenge = None
            self._current_category  = None
            panel = self.query_one("#challenge-panel", ChallengePanel)
            panel.clear_challenge()
            panel.clear_output()
            panel.add_output("[red]⚠ All progress has been reset.[/red]")
            self._refresh_header()
            self._refresh_bottom_bar()
        else:
            self._output("[yellow]To reset, type:[/yellow] [cyan]reset progress[/cyan]")

    def _cmd_exit(self, arg: str):
        self.exit()

    # ─── Helpers ───────────────────────────────────────────────────────────

    def _output(self, msg: str):
        self.query_one("#challenge-panel", ChallengePanel).add_output(msg)

    def _bottom_msg(self, msg: str):
        self.query_one("#bottom-bar", BottomBar).set_message(msg)

    def _refresh_header(self):
        stats = get_stats_summary(self._progress)
        self.query_one("#header-bar", HeaderBar).update_stats(stats)

    def _refresh_category_panel(self):
        stats = get_stats_summary(self._progress)
        self.query_one("#left-panel", CategoryPanel).set_data(get_categories(), stats)

    def _refresh_bottom_bar(self):
        solved = get_solved_count(self._progress)
        total  = get_challenge_count()
        bar    = self.query_one("#bottom-bar", BottomBar)
        bar.set_progress(solved, total)
        bar.set_tools_open(self._tools_open)
