"""Shared semantic presentation tokens for Rich terminal output."""

from __future__ import annotations

from rich.console import Console
from rich.status import Status

BACKGROUND = "#081018"
SURFACE = "#121b24"
TEXT = "#e6f4f8"
MUTED = "#7f95a6"
COMMAND = "#35d6e8"
SUCCESS = "#43d17a"
WARNING = "#f6b84a"
ERROR = "#ff6b6b"
INSIGHT = "#a78bfa"


def animated_status(message: str, console: Console, *, tone: str = COMMAND) -> Status:
    """Return a consistent, animated terminal status indicator."""
    return Status(
        f"[bold {tone}]{message}[/]",
        console=console,
        spinner="dots12",
        spinner_style=tone,
    )
