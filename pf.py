"""Launcher for paper-fetcher that works without pip entry-point registration.

`pip install -e .` registers console scripts, but that can fail in locked-down
environments (no write access to site-packages metadata, no network for the
build backend). This launcher runs the CLI straight from the package directory,
so `python pf.py <command>` always works.

Usage:
    python pf.py status
    python pf.py login
    python pf.py fetch 10.1038/nature14539
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

# Fix Windows console encoding before any CJK/emoji output.
if sys.platform == "win32":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] in ("mcp", "server"):
        from paper_fetcher.mcp_server import main as mcp_main

        mcp_main()
        return 0
    from paper_fetcher.cli import app

    app()
    return 0


if __name__ == "__main__":
    sys.exit(main())
