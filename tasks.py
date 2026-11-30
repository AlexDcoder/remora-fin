"""Project automation tasks executed through Invoke and uv."""

from __future__ import annotations

import socket
import time
import webbrowser
from pathlib import Path
from threading import Thread

from invoke import Context, task

MKDOCS_ENV = {
    "NO_MKDOCS_2_WARNING": "1",
    "DISABLE_MKDOCS_2_WARNING": "true",
}
LOCAL_DOCS_URL = "http://127.0.0.1:8000/"


def _open_local_docs_when_ready() -> None:
    """Open the browser only after the MkDocs server accepts connections."""
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", 8000), timeout=0.5):
                webbrowser.open_new_tab(LOCAL_DOCS_URL)
                return
        except OSError:
            time.sleep(0.5)


@task(
    help={
        "open-browser": "Open localhost when serving or site/index.html when building.",
        "serve": "Run the local MkDocs server; disable with --no-serve for a static build.",
        "strict": "Treat MkDocs warnings as errors during a build.",
    }
)
def docs(context: Context, serve: bool = True, strict: bool = True, open_browser: bool = True) -> None:
    """Serve and open the docs, or create an offline build with --no-serve."""
    strict_flag = " --strict" if strict else ""
    context.run("uv run python scripts/gen_api_reference.py", pty=False)
    context.run(f"uv run --group docs mkdocs build{strict_flag}", env=MKDOCS_ENV, pty=False)

    if serve:
        if open_browser:
            Thread(target=_open_local_docs_when_ready, daemon=True).start()
        print(f"Documentation available at {LOCAL_DOCS_URL} (press Ctrl+C to stop)")
        context.run(
            "uv run python -m http.server 8000 --bind 127.0.0.1 --directory site",
            pty=False,
        )
        return

    if open_browser:
        index_uri = (Path.cwd() / "site" / "index.html").resolve().as_uri()
        print(f"Opening documentation at {index_uri}")
        webbrowser.open_new_tab(index_uri)

