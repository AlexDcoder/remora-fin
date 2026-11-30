"""Tests for shared terminal presentation helpers."""

from rich.console import Console

from remora_fin.presentation import COMMAND, INSIGHT, animated_status


def test_animated_status_uses_consistent_spinner_and_tone() -> None:
    status = animated_status("Loading data...", Console(), tone=INSIGHT)

    assert status._spinner.name == "dots12"
    assert status.spinner_style == INSIGHT
    assert f"bold {INSIGHT}" in str(status.status)
    assert COMMAND.startswith("#")
