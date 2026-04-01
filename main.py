#!/usr/bin/env python3
"""
H4CK.TRAIN — CTF Training Terminal
Entry point: launches the Textual TUI application.
"""

import sys
import os

# Ensure our package root is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    try:
        from ui.app import H4CKTrainApp
    except ImportError as e:
        print(f"[ERROR] Missing dependency: {e}")
        print("\nInstall requirements with:")
        print("  pip install -r requirements.txt")
        sys.exit(1)

    app = H4CKTrainApp()
    app.run()


if __name__ == "__main__":
    main()
