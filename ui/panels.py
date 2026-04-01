"""Textual widget panels for H4CK.TRAIN TUI."""

from textual.widgets import Static, Label
from textual.reactive import reactive

from assets.ascii_art import CATEGORY_ICONS
from challenges.loader import CATEGORY_DISPLAY_NAMES
from ui.animations import build_progress_bar


class HeaderBar(Static):
    """Top header with logo and user stats."""

    def update_stats(self, stats: dict):
        rank = stats.get("rank", "Script Kiddie")
        points = stats.get("total_points", 0)
        solved = stats.get("solved_count", 0)
        streak = stats.get("streak", 0)

        content = (
            f"[bold green]H4CK.TRAIN[/bold green] [dim]v1.0[/dim]  "
            f"[cyan]║[/cyan]  "
            f"[yellow]{rank}[/yellow]  "
            f"[cyan]║[/cyan]  "
            f"[green]{points}[/green] pts  "
            f"[cyan]║[/cyan]  "
            f"[magenta]{solved}[/magenta] solved  "
            f"[cyan]║[/cyan]  "
            f"[yellow]★ {streak}[/yellow] day streak"
        )
        self.update(content)


class CategoryPanel(Static):
    """Left panel: category list and challenge browser."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._categories = []
        self._challenges = []
        self._progress = {}
        self._selected_category = ""
        self._show_challenges = False

    def set_data(self, categories: list, progress: dict):
        self._categories = categories
        self._progress = progress
        self._show_challenges = False
        self._rebuild()

    def show_challenges_for(self, category: str, challenges: list, progress: dict):
        self._show_challenges = True
        self._selected_category = category
        self._challenges = challenges
        self._progress = progress
        self._rebuild()

    def show_categories(self):
        self._show_challenges = False
        self._rebuild()

    def _rebuild(self):
        if self._show_challenges:
            self.update(self._build_challenges())
        else:
            self.update(self._build_categories())

    def _build_categories(self) -> str:
        lines = ["[bold green]=== CATEGORIES ===[/bold green]\n"]
        for cat in self._categories:
            display = CATEGORY_DISPLAY_NAMES.get(cat, cat.upper())
            icon = CATEGORY_ICONS.get(cat, ">")
            solved = self._progress.get("by_category", {}).get(cat, 0)
            marker = "[green]●[/green]" if solved > 0 else "[dim]○[/dim]"
            lines.append(f" {marker} [cyan]{display}[/cyan] [dim]({solved}✓)[/dim]")
        lines.append("")
        lines.append("[dim]list to view[/dim]")
        return "\n".join(lines)

    def _build_challenges(self) -> str:
        category = self._selected_category
        display = CATEGORY_DISPLAY_NAMES.get(category, category.upper())
        lines = [f"[bold cyan]=== {display} ===[/bold cyan]\n"]

        solved_ids = set(self._progress.get("solved", {}).keys())

        for ch in self._challenges:
            ch_id = ch.get("id", "")
            title = ch.get("title", "")[:22]
            diff = ch.get("difficulty", "easy")
            pts = ch.get("points", 100)

            is_solved = ch_id in solved_ids
            status = "[green]✓[/green]" if is_solved else "[dim]○[/dim]"

            diff_colors = {"easy": "green", "medium": "yellow", "hard": "red"}
            diff_color = diff_colors.get(diff, "white")

            lines.append(
                f" {status} [bold]{ch_id}[/bold]\n"
                f"   [white]{title}[/white]\n"
                f"   [{diff_color}]{diff}[/{diff_color}] [yellow]{pts}p[/yellow]\n"
            )

        lines.append("[dim]← back to categories[/dim]")
        return "\n".join(lines)


class ChallengePanel(Static):
    """Main panel: displays active challenge and output."""

    def __init__(self, **kwargs):
        super().__init__("", **kwargs)
        self._challenge = None
        self._description_text = ""
        self._output_lines: list[str] = []
        self._solved = False

    def clear_challenge(self):
        self._challenge = None
        self._description_text = ""
        self._solved = False
        self._rebuild()

    def clear_output(self):
        self._output_lines = []
        self._rebuild()

    def set_challenge(self, challenge: dict, is_solved: bool = False):
        self._challenge = challenge
        self._description_text = challenge.get("description", "")
        self._solved = is_solved
        self._output_lines = []
        if is_solved:
            self._output_lines.append("[green]✓ Already solved![/green]")
        self._rebuild()

    def update_description(self, text: str):
        self._description_text = text
        self._rebuild()

    def add_output(self, line: str):
        self._output_lines.append(line)
        if len(self._output_lines) > 30:
            self._output_lines = self._output_lines[-30:]
        self._rebuild()

    def show_hint(self, hint: str):
        self._output_lines.append(f"[yellow]HINT:[/yellow] {hint}")
        self._rebuild()

    def _rebuild(self):
        if not self._challenge:
            self.update(self._build_welcome())
        else:
            self.update(self._build_challenge())

    def _build_welcome(self) -> str:
        lines = [
            "",
            "[bold green]  H4CK.TRAIN[/bold green] [cyan]-- CTF Training Terminal[/cyan]",
            "",
            "  [dim]Commands:[/dim]",
            "  [green]list[/green]          browse challenges",
            "  [green]select <id>[/green]   load a challenge",
            "  [green]answer <flag>[/green] submit your answer",
            "  [green]hint[/green]          get a hint (costs 50% pts)",
            "  [green]skip[/green]          next challenge",
            "  [green]stats[/green]         view progress",
            "  [green]fetch[/green]         fetch CTF events online",
            "  [green]help[/green]          show all commands",
            "  [green]exit[/green]          quit",
            "",
            "  [dim]Type [cyan]list[/cyan] to see available challenges.[/dim]",
        ]
        if self._output_lines:
            lines.append("")
            lines.append("[dim]--- OUTPUT ---[/dim]")
            lines.extend(self._output_lines)
        return "\n".join(lines)

    def _build_challenge(self) -> str:
        ch = self._challenge
        ch_id = ch.get("id", "")
        title = ch.get("title", "")
        difficulty = ch.get("difficulty", "easy")
        points = ch.get("points", 100)

        diff_colors = {"easy": "green", "medium": "yellow", "hard": "red"}
        diff_color = diff_colors.get(difficulty, "white")

        solved_marker = " [green][SOLVED][/green]" if self._solved else ""

        lines = [
            f"[bold green]=== CHALLENGE ===[/bold green]{solved_marker}",
            f"[bold cyan]{title}[/bold cyan]",
            f"[dim]{ch_id}[/dim]  [{diff_color}]{difficulty.upper()}[/{diff_color}]"
            f"  [yellow]{points} pts[/yellow]",
            "",
            self._description_text,
            "",
        ]

        if self._output_lines:
            lines.append("[dim]--- OUTPUT ---[/dim]")
            lines.extend(self._output_lines)
            lines.append("")

        lines.append("[dim]--- Type command below ---[/dim]")
        return "\n".join(lines)


class BottomBar(Static):
    """Bottom status bar with keybindings and progress."""

    def __init__(self, **kwargs):
        super().__init__("", **kwargs)
        self._message = ""
        self._solved = 0
        self._total = 0
        self._tools_open = False

    def set_message(self, msg: str):
        self._message = msg
        self._rebuild()

    def set_progress(self, solved: int, total: int):
        self._solved = solved
        self._total = total
        self._rebuild()

    def _rebuild(self):
        bar = build_progress_bar(self._solved, self._total, width=25)
        msg = self._message or "[dim]Ready[/dim]"
        tools_hint = "[green]Ctrl+T[/green] tools" if not self._tools_open else "[green]Ctrl+T[/green] [bold]TOOLS ON[/bold]"
        content = (
            f"[dim][cyan]list[/cyan]  "
            f"[cyan]select[/cyan]  "
            f"[cyan]answer[/cyan]  "
            f"[cyan]hint[/cyan]  "
            f"[cyan]back[/cyan]  "
            f"[cyan]stats[/cyan]  "
            f"[cyan]exit[/cyan][/dim]  "
            f"{tools_hint}"
            f"  | {bar}"
            f"  | {msg}"
        )
        self.update(content)

    def set_tools_open(self, open: bool):
        self._tools_open = open
        self._rebuild()
