"""Tools side panel — encoders, decoders, and cipher utilities."""

from __future__ import annotations

import base64
import binascii
import re
import urllib.parse
from typing import Optional

from textual.app import ComposeResult
from textual.containers import ScrollableContainer
from textual.widgets import Static


# ─── Tool Definitions ────────────────────────────────────────────────────────

TOOLS: list[dict] = [
    {"id": 1,  "name": "base64",   "label": "Base64 Encode / Decode",       "hint": "paste any text or base64"},
    {"id": 2,  "name": "hex",      "label": "Hex Encode / Decode",           "hint": "paste text or hex string"},
    {"id": 3,  "name": "binary",   "label": "Binary ↔ ASCII",                "hint": "paste binary or ascii text"},
    {"id": 4,  "name": "caesar",   "label": "Caesar Brute Force",            "hint": "paste ciphertext (shows all 26 shifts)"},
    {"id": 5,  "name": "rot13",    "label": "ROT13",                         "hint": "paste text"},
    {"id": 6,  "name": "xor",      "label": "XOR Decoder",                   "hint": "format: KEY:hex_ciphertext"},
    {"id": 7,  "name": "hash",     "label": "Hash Identifier",               "hint": "paste a hash to identify its type"},
    {"id": 8,  "name": "url",      "label": "URL Encode / Decode",           "hint": "paste url or encoded string"},
    {"id": 9,  "name": "morse",    "label": "Morse Code Decode",             "hint": "paste morse (dots, dashes, spaces)"},
    {"id": 10, "name": "atbash",   "label": "Atbash Cipher",                 "hint": "paste ciphertext"},
    {"id": 11, "name": "vigenere", "label": "Vigenere Decode",               "hint": "format: KEY:ciphertext"},
]

TOOL_BY_NAME  = {t["name"]: t for t in TOOLS}
TOOL_BY_NUM   = {t["id"]: t   for t in TOOLS}

MORSE_MAP = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E",
    "..-.": "F", "--.": "G", "....": "H", "..": "I", ".---": "J",
    "-.-": "K", ".-..": "L", "--": "M", "-.": "N", "---": "O",
    ".--.": "P", "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X", "-.--": "Y",
    "--..": "Z", "-----": "0", ".----": "1", "..---": "2",
    "...--": "3", "....-": "4", ".....": "5", "-....": "6",
    "--...": "7", "---..": "8", "----.": "9",
}


# ─── Tool Implementations ────────────────────────────────────────────────────

def _run_base64(data: str) -> str:
    data = data.strip()
    # Try decode first (if it looks like base64)
    b64_pat = re.compile(r'^[A-Za-z0-9+/=]+$')
    if b64_pat.match(data.replace('\n', '').replace(' ', '')):
        try:
            decoded = base64.b64decode(data + '==').decode('utf-8', errors='replace')
            encoded = base64.b64encode(data.encode()).decode()
            return (
                f"[green]DECODED:[/green]\n{decoded}\n\n"
                f"[dim]RE-ENCODED:[/dim]\n[dim]{encoded}[/dim]"
            )
        except Exception:
            pass
    # Encode
    encoded = base64.b64encode(data.encode()).decode()
    # Also try url-safe
    url_encoded = base64.urlsafe_b64encode(data.encode()).decode()
    return (
        f"[green]ENCODED (standard):[/green]\n{encoded}\n\n"
        f"[green]ENCODED (url-safe):[/green]\n{url_encoded}"
    )


def _run_hex(data: str) -> str:
    data = data.strip().replace(' ', '').replace('\n', '')
    # Try decode if it's hex
    if re.match(r'^[0-9a-fA-F]+$', data) and len(data) % 2 == 0:
        try:
            decoded = bytes.fromhex(data).decode('utf-8', errors='replace')
            encoded = data.encode().hex()
            return (
                f"[green]HEX → ASCII:[/green]\n{decoded}\n\n"
                f"[dim]RE-ENCODED HEX:[/dim]\n[dim]{encoded}[/dim]"
            )
        except Exception:
            pass
    # Encode to hex
    encoded = data.encode().hex()
    spaced  = ' '.join(encoded[i:i+2] for i in range(0, len(encoded), 2))
    return f"[green]ASCII → HEX:[/green]\n{spaced}\n\n[dim]Compact:[/dim]\n[dim]{encoded}[/dim]"


def _run_binary(data: str) -> str:
    data = data.strip()
    # Try binary → ASCII
    tokens = data.replace('\n', ' ').split()
    if all(re.match(r'^[01]{4,8}$', t) for t in tokens):
        try:
            chars = [chr(int(t, 2)) for t in tokens]
            result = ''.join(chars)
            return f"[green]BINARY → ASCII:[/green]\n{result}"
        except Exception:
            pass
    # ASCII → binary
    bits = ' '.join(format(ord(c), '08b') for c in data)
    return f"[green]ASCII → BINARY:[/green]\n{bits}"


def _run_caesar(data: str) -> str:
    lines = ["[green]ALL 26 CAESAR SHIFTS:[/green]\n"]
    for shift in range(26):
        result = []
        for ch in data:
            if ch.isalpha():
                base = ord('A') if ch.isupper() else ord('a')
                result.append(chr((ord(ch) - base - shift) % 26 + base))
            else:
                result.append(ch)
        shifted = ''.join(result)
        lines.append(f"[cyan]ROT-{shift:02d}:[/cyan] {shifted}")
    return '\n'.join(lines)


def _run_rot13(data: str) -> str:
    result = []
    for ch in data:
        if 'a' <= ch <= 'z':
            result.append(chr((ord(ch) - ord('a') + 13) % 26 + ord('a')))
        elif 'A' <= ch <= 'Z':
            result.append(chr((ord(ch) - ord('A') + 13) % 26 + ord('A')))
        else:
            result.append(ch)
    return f"[green]ROT13:[/green]\n{''.join(result)}"


def _run_xor(data: str) -> str:
    # Expect: KEY:hex_ciphertext  or  KEY:plain_ciphertext
    if ':' not in data:
        return "[red]Format:[/red] KEY:hex_ciphertext\nExample: 0x42:1a2b3c  or  HACK:deadbeef"
    key_part, cipher_part = data.split(':', 1)
    key_part    = key_part.strip()
    cipher_part = cipher_part.strip().replace(' ', '')

    # Resolve key: hex byte like 0x42, or string
    try:
        if key_part.lower().startswith('0x') and len(key_part) <= 4:
            key_bytes = bytes([int(key_part, 16)])
        elif re.match(r'^[0-9a-fA-F]{1,2}$', key_part):
            key_bytes = bytes([int(key_part, 16)])
        else:
            key_bytes = key_part.encode()
    except ValueError:
        return f"[red]Invalid key:[/red] {key_part}"

    # Resolve ciphertext: hex or raw
    try:
        if re.match(r'^[0-9a-fA-F]+$', cipher_part) and len(cipher_part) % 2 == 0:
            ct = bytes.fromhex(cipher_part)
        else:
            ct = cipher_part.encode()
    except Exception:
        ct = cipher_part.encode()

    key_len = len(key_bytes)
    result  = bytes([b ^ key_bytes[i % key_len] for i, b in enumerate(ct)])
    try:
        decoded = result.decode('utf-8', errors='replace')
    except Exception:
        decoded = repr(result)

    hex_out = result.hex()
    return (
        f"[green]XOR RESULT:[/green]\n{decoded}\n\n"
        f"[dim]HEX:[/dim] [dim]{hex_out}[/dim]\n"
        f"[dim]KEY:[/dim] [dim]{key_part}[/dim]"
    )


def _run_hash_id(data: str) -> str:
    h = data.strip().replace(' ', '')
    length = len(h)
    is_hex = bool(re.match(r'^[0-9a-fA-F]+$', h))

    guesses = []
    if is_hex:
        if length == 32:  guesses.append("MD5 (128-bit)")
        if length == 40:  guesses.append("SHA-1 (160-bit)")
        if length == 56:  guesses.append("SHA-224 (224-bit)")
        if length == 64:  guesses.append("SHA-256 (256-bit)")
        if length == 96:  guesses.append("SHA-384 (384-bit)")
        if length == 128: guesses.append("SHA-512 (512-bit)")
        if length == 32:  guesses.append("NTLM / MD5")
        if length == 40:  guesses.append("SHA-1 / MySQL 4.1+")

    if h.startswith('$2'):  guesses.append("bcrypt")
    if h.startswith('$1$'): guesses.append("MD5-crypt (Unix)")
    if h.startswith('$6$'): guesses.append("SHA-512-crypt (Unix)")
    if h.startswith('$5$'): guesses.append("SHA-256-crypt (Unix)")

    # Base64-like with = padding
    if re.match(r'^[A-Za-z0-9+/]+=*$', h):
        if length in (24, 28, 44, 88):
            guesses.append(f"Base64-encoded hash ({length} chars)")

    if not guesses:
        guesses.append(f"Unknown — length {length}, hex={is_hex}")

    lines = [f"[green]HASH IDENTIFIED:[/green]\n[dim]Input length:[/dim] {length}\n"]
    for g in guesses:
        lines.append(f"  [cyan]→[/cyan] {g}")
    lines.append("")
    lines.append("[dim]Try cracking at: crackstation.net[/dim]")
    return '\n'.join(lines)


def _run_url(data: str) -> str:
    data = data.strip()
    # If it contains % encoding, decode it
    if '%' in data or '+' in data:
        decoded = urllib.parse.unquote_plus(data)
        encoded = urllib.parse.quote_plus(data)
        return (
            f"[green]URL DECODED:[/green]\n{decoded}\n\n"
            f"[dim]RE-ENCODED:[/dim]\n[dim]{encoded}[/dim]"
        )
    encoded = urllib.parse.quote_plus(data)
    return f"[green]URL ENCODED:[/green]\n{encoded}"


def _run_morse(data: str) -> str:
    data = data.strip()
    # Split words by / and letters by space
    words = data.split('/')
    decoded_words = []
    for word in words:
        letters = word.strip().split()
        decoded_letters = []
        for code in letters:
            code = code.strip()
            if not code:
                continue
            ch = MORSE_MAP.get(code, f'[?{code}]')
            decoded_letters.append(ch)
        decoded_words.append(''.join(decoded_letters))
    result = ' '.join(decoded_words)
    if not result.strip():
        return "[red]No valid morse code found.[/red]\n[dim]Use dots (.) dashes (-) and spaces. Words separated by /[/dim]"
    return f"[green]MORSE DECODED:[/green]\n{result}"


def _run_atbash(data: str) -> str:
    result = []
    for ch in data:
        if 'a' <= ch <= 'z':
            result.append(chr(ord('z') - (ord(ch) - ord('a'))))
        elif 'A' <= ch <= 'Z':
            result.append(chr(ord('Z') - (ord(ch) - ord('A'))))
        else:
            result.append(ch)
    return f"[green]ATBASH:[/green]\n{''.join(result)}"


def _run_vigenere(data: str) -> str:
    if ':' not in data:
        return "[red]Format:[/red] KEY:ciphertext\nExample: HACK:OIWWPZTXZQNPC"
    key_raw, cipher = data.split(':', 1)
    key    = key_raw.strip().upper()
    cipher = cipher.strip()

    if not key.isalpha():
        return f"[red]Key must be letters only:[/red] {key}"

    result = []
    key_idx = 0
    for ch in cipher:
        if ch.isalpha():
            shift = ord(key[key_idx % len(key)]) - ord('A')
            if ch.isupper():
                result.append(chr((ord(ch) - ord('A') - shift) % 26 + ord('A')))
            else:
                result.append(chr((ord(ch) - ord('a') - shift) % 26 + ord('a')))
            key_idx += 1
        else:
            result.append(ch)

    return f"[green]VIGENERE DECODED (key={key}):[/green]\n{''.join(result)}"


_RUNNERS = {
    1:  _run_base64,
    2:  _run_hex,
    3:  _run_binary,
    4:  _run_caesar,
    5:  _run_rot13,
    6:  _run_xor,
    7:  _run_hash_id,
    8:  _run_url,
    9:  _run_morse,
    10: _run_atbash,
    11: _run_vigenere,
}


# ─── Panel Widget ────────────────────────────────────────────────────────────

class ToolsPanel(ScrollableContainer):
    """Right-side tools panel: encoders, decoders, cipher utilities."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._active_tool: Optional[dict] = None
        self._last_input:  str = ""
        self._last_output: str = ""

    def compose(self) -> ComposeResult:
        yield Static("", id="tools-output")

    # ── Public API ───────────────────────────────────────────────────────────

    def select_tool(self, query: str) -> bool:
        """
        Attempt to select a tool by number or name.
        Returns True if a tool was matched.
        """
        q = query.strip().lower()

        # By number
        try:
            n = int(q)
            if n in TOOL_BY_NUM:
                self._active_tool  = TOOL_BY_NUM[n]
                self._last_input   = ""
                self._last_output  = ""
                self._rebuild()
                return True
        except ValueError:
            pass

        # By name (exact or prefix)
        for t in TOOLS:
            if t["name"] == q or t["name"].startswith(q):
                self._active_tool  = t
                self._last_input   = ""
                self._last_output  = ""
                self._rebuild()
                return True

        return False

    def run_tool(self, data: str) -> str:
        """Run the active tool on data. Returns formatted output."""
        if not self._active_tool:
            return "[red]No tool selected.[/red]"
        self._last_input  = data
        runner = _RUNNERS.get(self._active_tool["id"], lambda d: f"[red]No runner for tool {self._active_tool['id']}[/red]")
        try:
            self._last_output = runner(data)
        except Exception as e:
            self._last_output = f"[red]Error:[/red] {e}"
        self._rebuild()
        return self._last_output

    def clear_tool(self):
        """Deselect current tool and clear output."""
        self._active_tool  = None
        self._last_input   = ""
        self._last_output  = ""
        self._rebuild()

    def has_active_tool(self) -> bool:
        return self._active_tool is not None

    # ── Rendering ────────────────────────────────────────────────────────────

    def _rebuild(self):
        try:
            self.query_one("#tools-output", Static).update(self._build())
        except Exception:
            pass

    def _build(self) -> str:
        lines = [
            "[bold green]=== TOOLS ===  [dim]Ctrl+T to close[/dim][/bold green]",
            "",
        ]

        # Tool list
        for t in TOOLS:
            active = self._active_tool and self._active_tool["id"] == t["id"]
            num    = f"[cyan]{t['id']:2d}.[/cyan]"
            label  = t["label"]
            if active:
                lines.append(f" {num} [bold green]{label}[/bold green] [green]◄[/green]")
            else:
                lines.append(f" {num} [white]{label}[/white]")

        lines.append("")
        lines.append("[dim]─────────────────────────────[/dim]")

        if not self._active_tool:
            lines.append("")
            lines.append("[dim]Type a number (1-11) or name[/dim]")
            lines.append("[dim]to select a tool, then paste[/dim]")
            lines.append("[dim]your data and press Enter.[/dim]")
            lines.append("")
            lines.append("[dim]Examples:[/dim]")
            lines.append("[dim]  1  → select Base64[/dim]")
            lines.append("[dim]  xor → select XOR tool[/dim]")
            lines.append("[dim]  6:KEY:deadbeef → run XOR[/dim]")
        else:
            t = self._active_tool
            lines.append("")
            lines.append(f"[bold cyan]TOOL: {t['label']}[/bold cyan]")
            lines.append(f"[dim]{t['hint']}[/dim]")
            lines.append("")
            if self._last_input:
                # Truncate long inputs in display
                inp_display = self._last_input[:60]
                if len(self._last_input) > 60:
                    inp_display += "…"
                lines.append(f"[dim]INPUT:[/dim] [white]{inp_display}[/white]")
                lines.append("")
            if self._last_output:
                lines.append("[dim]─── OUTPUT ───[/dim]")
                lines.append(self._last_output)
                lines.append("")
            if not self._last_input:
                lines.append("[dim]Paste data + Enter to run.[/dim]")
                lines.append("[dim]Type a different number to[/dim]")
                lines.append("[dim]switch tools.[/dim]")

        return "\n".join(lines)
