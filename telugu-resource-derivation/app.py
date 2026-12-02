"""Launcher for the CESCT Classical Telugu Resource Derivation Web Workbench."""

from __future__ import annotations

import argparse
import threading
import time
import webbrowser

import uvicorn


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Launch the CESCT Classical Telugu Resource Derivation Web Interface"
    )
    parser.add_argument("--host", default="127.0.0.1", help="Host address (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8050, help="Port number (default: 8050)")
    parser.add_argument("--no-browser", action="store_true", help="Do not automatically open browser")
    args = parser.parse_args()

    url = f"http://{args.host}:{args.port}"
    print(f"Starting CESCT Classical Telugu Resource Derivation Workbench at {url}")

    if not args.no_browser:
        def _open():
            time.sleep(1.2)
            webbrowser.open(url)
        threading.Thread(target=_open, daemon=True).start()

    uvicorn.run("telugu_rd.web.server:app", host=args.host, port=args.port, reload=False)


if __name__ == "__main__":
    main()
