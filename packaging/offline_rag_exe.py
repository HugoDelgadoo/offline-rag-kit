"""Entry point for the standalone Windows executable (offline-rag.exe), built with PyInstaller.

With arguments it is exactly the `offline-rag` command. Started with no arguments (for example by
double-clicking the .exe), it opens the local web interface; if there is no index yet, it first
asks for a folder to index. The console window is kept open on errors so the message can be read.
"""

import sys
from pathlib import Path

from offline_rag.cli import main, resolve_db


def _pause() -> None:
    try:
        input("\nPress Enter to close this window.")
    except (EOFError, KeyboardInterrupt):
        pass


def _no_arguments() -> None:
    if not Path(resolve_db(None)).is_file():
        print("Offline RAG: search your documents on this computer. Nothing is sent anywhere.\n")
        print("There is no index yet. Type or paste a folder with PDF, .md or .txt files")
        print("(or close this window and run: offline-rag.exe ingest \"C:\\path\\to\\folder\").")
        try:
            folder = input("\nFolder to index: ").strip().strip('"')
        except (EOFError, KeyboardInterrupt):
            return
        if not folder:
            return
        main(["ingest", folder])
    main(["serve", "--open"])


def run() -> None:
    if len(sys.argv) > 1:
        main()
        return
    try:
        _no_arguments()
    except SystemExit as exc:
        if exc.code not in (None, 0):
            _pause()
        raise


if __name__ == "__main__":
    run()
