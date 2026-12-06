"""Convenience entry point so `uv run main.py` works like `uv run update.py`."""

from update import main

if __name__ == "__main__":
    raise SystemExit(main())
