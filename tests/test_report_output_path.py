"""Tests for report destination resolution."""

from pathlib import Path

from pytest import MonkeyPatch

from remora_fin.commands.report import resolve_output_path


def test_dot_output_uses_current_directory(monkeypatch: MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)

    result = resolve_output_path(".", filename="costs.csv")

    assert result == Path("costs.csv")
    assert result.absolute() == tmp_path / "costs.csv"


def test_existing_directory_uses_generated_filename(tmp_path: Path) -> None:
    destination = tmp_path / "exports"
    destination.mkdir()

    result = resolve_output_path(str(destination), filename="costs.json")

    assert result == destination / "costs.json"


def test_explicit_file_path_is_preserved(tmp_path: Path) -> None:
    destination = tmp_path / "exports" / "monthly-costs.csv"

    result = resolve_output_path(str(destination), filename="generated.csv")

    assert result == destination
