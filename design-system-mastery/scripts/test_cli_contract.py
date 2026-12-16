#!/usr/bin/env python3
"""CLI contract tests for design_auditor.py (E4).

Pins the observable contract after A6: exit codes 0 (PASS/WARN), 1 (FAIL) and
2 (input/usage error), the minimum JSON shape of every subcommand, and the
argparse usage-error path.
"""

from __future__ import annotations

import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import tempfile
import unittest

import design_auditor as da

SKILL_ROOT = Path(__file__).resolve().parent.parent

CLEAN_HTML = """<!doctype html>
<html lang="en">
<head><meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body>
<form><label for="email">Email</label><input id="email" type="text"></form>
<a href="/next">Next</a>
<button type="button">Save</button>
<svg aria-hidden="true" viewBox="0 0 10 10"><circle cx="5" cy="5" r="4"/></svg>
</body>
</html>
"""

FILLED_BRIEF = """# DESIGN.md
## Domain & viewing context
Web editorial. Audience: developers.
## Visual thesis
Material & tone: warm paper with 1px hairlines.
## Anti-slop banlist
No gradients.
## Color palette & contrast
OKLCH palette, WCAG AA.
## Typography & script
Body font stack, type scale.
## Layout geometry & spacing
12-column grid, spacing scale.
## Accessibility & motion
focus-visible rings, reduced-motion.
## Voice & microcopy
Direct tone; run audit-copy.
"""


class TestCliContract(unittest.TestCase):
    def _run(self, argv: list[str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = da.main(argv)
        return code, out.getvalue(), err.getvalue()

    def _run_json(self, argv: list[str]) -> tuple[int, dict]:
        code, out, _ = self._run(argv + ["--format", "json"])
        return code, json.loads(out)

    def test_all_subcommands_return_0_on_valid_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            html = Path(td) / "clean.html"
            html.write_text(CLEAN_HTML, encoding="utf-8")
            copy = Path(td) / "clean.md"
            copy.write_text("Email address required. Save changes.", encoding="utf-8")
            brief = Path(td) / "DESIGN.md"
            brief.write_text(FILLED_BRIEF, encoding="utf-8")
            cases = (
                ["audit-code", str(html)],
                ["audit-tokens", str(SKILL_ROOT / "examples" / "design-tokens.dtcg.json")],
                ["audit-resolver", str(SKILL_ROOT / "examples" / "tokens.resolver.json")],
                ["check-contrast", "#1C1917", "#FAF8F5"],
                ["check-palette", "#0072B2", "#E69F00", "#009E73", "#CC79A7"],
                ["audit-copy", str(copy)],
                ["audit-brief", str(brief)],
            )
            for argv in cases:
                with self.subTest(cmd=argv[0]):
                    code, _, _ = self._run(argv)
                    self.assertEqual(code, 0, argv)

    def test_minimum_json_schema_per_subcommand(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            html = Path(td) / "clean.html"
            html.write_text(CLEAN_HTML, encoding="utf-8")
            copy = Path(td) / "clean.md"
            copy.write_text("Email address required.", encoding="utf-8")
            brief = Path(td) / "DESIGN.md"
            brief.write_text(FILLED_BRIEF, encoding="utf-8")
            required = {
                "audit-code": {"target", "verdict", "severity_counts", "findings"},
                "audit-tokens": {"file", "token_count", "verdict", "findings"},
                "audit-resolver": {"file", "verdict", "findings"},
                "check-contrast": {"foreground", "background", "wcag_2_2", "apca_w3"},
                "check-palette": {"verdict", "mode", "colors", "vision_checks", "issues"},
                "audit-copy": {"file", "verdict", "findings"},
                "audit-brief": {"file", "verdict", "missing_topics", "findings"},
            }
            cases = (
                ["audit-code", str(html)],
                ["audit-tokens", str(SKILL_ROOT / "examples" / "design-tokens.dtcg.json")],
                ["audit-resolver", str(SKILL_ROOT / "examples" / "tokens.resolver.json")],
                ["check-contrast", "#1C1917", "#FAF8F5"],
                ["check-palette", "#0072B2", "#E69F00", "#009E73", "#CC79A7"],
                ["audit-copy", str(copy)],
                ["audit-brief", str(brief)],
            )
            for argv in cases:
                with self.subTest(cmd=argv[0]):
                    code, payload = self._run_json(argv)
                    self.assertEqual(code, 0, payload)
                    self.assertTrue(required[argv[0]].issubset(payload), required[argv[0]] - set(payload))

    def test_warn_is_exit_0_and_fail_is_exit_1(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "slop.md"
            p.write_text("We supercharge your workflow.", encoding="utf-8")
            code, payload = self._run_json(["audit-copy", str(p)])
            self.assertEqual(payload["verdict"], "WARN")
            self.assertEqual(code, 0)

            bad = Path(td) / "bad.html"
            bad.write_text('<html lang="en"><body><img src="x.png"></body></html>', encoding="utf-8")
            code, _, _ = self._run(["audit-code", str(bad)])
            self.assertEqual(code, 1)

    def test_argparse_usage_errors_exit_2(self) -> None:
        for argv in ([], ["not-a-subcommand"], ["audit-tokens", "x.json", "--format", "xml"]):
            with self.subTest(argv=argv):
                with redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as ctx:
                        da.main(argv)
                self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
