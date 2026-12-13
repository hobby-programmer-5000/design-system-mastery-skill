#!/usr/bin/env python3
"""Verifies 100% standalone independence (zero references to external/companion skills)."""

from __future__ import annotations

from pathlib import Path
import re
import unittest

SKILL_ROOT = Path(__file__).resolve().parent.parent


class TestStandaloneIndependence(unittest.TestCase):
    """Ensures design-system-mastery has zero cross-skill or external plugin dependencies."""

    def test_zero_cross_skill_references(self) -> None:
        forbidden = re.compile(
            r"\b(?:anti-slop-editor|reference-fact-check|slop_engine|ref_factcheck|companion\s+skill)\b",
            re.I,
        )
        for p in sorted(SKILL_ROOT.rglob("*")):
            if not p.is_file() or p.suffix.lower() not in {".md", ".json", ".txt", ".py"}:
                continue
            if p.name == "test_standalone_independence.py":
                continue
            txt = p.read_text(encoding="utf-8")
            m = forbidden.search(txt)
            self.assertIsNone(
                m,
                f"Cross-skill reference {m.group(0)!r} found in {p.relative_to(SKILL_ROOT)}" if m else "",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
