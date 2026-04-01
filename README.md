# h4ck-train

A terminal-based CTF training platform for learning hacking fundamentals through hands-on challenges.

## Features

- Interactive terminal UI with categorized CTF challenges
- Built-in crypto/encoding tools (XOR, hex, binary, morse, base64, Caesar, Vigenère, Beaufort)
- Progress tracking across sessions
- Live CTF event feed from CTFtime
- Challenge hint system

## Requirements

- Python 3.8+
- Dependencies listed in `requirements.txt`

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Or on Windows:

```bat
run.bat
```

## Navigation

| Command | Description |
|---------|-------------|
| `help` | Show available commands |
| `ls` | List challenges in current category |
| `cd <category>` | Navigate to a category |
| `select <id>` | Select a challenge |
| `answer <flag>` | Submit a flag |
| `hint` | Request a hint for the current challenge |
| `tools` | Open the encoding/crypto tools panel |
| `progress` | View your solve progress |
| `exit` | Quit |

## Challenge Categories

Challenges are organized by topic (e.g., cryptography, forensics, web, reversing). Each challenge includes a description, difficulty rating, and optional hints.

## Tools Panel

The built-in tools panel supports:

- **Hex** — encode/decode hex
- **Binary** — encode/decode binary
- **Base64** — encode/decode base64
- **Morse** — encode/decode morse code
- **XOR** — XOR with a key
- **Caesar** — Caesar cipher brute-force
- **Vigenère** — Vigenère cipher encrypt/decrypt
- **Beaufort** — Beaufort cipher encrypt/decrypt

## Progress

Solve history is saved to `progress.json` in the project root. Delete this file to reset your progress.

## Verifying Challenges

```bash
python verify_challenges.py
```

Runs automated tests against all challenge solutions to confirm correctness.

## Project Structure

```
h4ck-train/
├── main.py               # Entry point
├── run.bat               # Windows launcher
├── requirements.txt
├── progress.json         # Auto-generated solve history
├── challenges/
│   ├── loader.py         # Challenge loader
│   ├── fetcher.py        # CTF event fetcher
│   └── *.json            # Challenge definitions
├── ui/
│   ├── app.py            # Main app / command handler
│   └── tools_panel.py    # Encoding/crypto tools
└── progress/
    └── tracker.py        # Progress persistence
```
