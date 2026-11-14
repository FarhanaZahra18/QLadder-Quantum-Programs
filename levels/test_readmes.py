"""Repo check: every program folder has a real README (not empty, no unfilled placeholder)."""
from pathlib import Path

import pytest

PROGRAMS = sorted(p for p in Path(__file__).parent.glob("*/*") if p.is_dir() and (p / "qiskit_impl.py").exists())


@pytest.mark.parametrize("folder", PROGRAMS, ids=lambda p: p.name)
def test_readme_is_filled(folder):
    readme = folder / "README.md"
    assert readme.exists(), "README.md missing"
    text = readme.read_text(encoding="utf-8")
    assert len(text) > 300, "README.md is empty or too short"
    assert "PLACEHOLDER" not in text and "\nOUTPUT\n" not in text, "README.md has an unfilled placeholder"
