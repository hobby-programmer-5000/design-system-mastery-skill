#!/usr/bin/env python3
"""Cross-platform and encoding tests for design_auditor.py (E7).

Windows specifics exercised here: a cp949 console must not crash on emoji
output, Korean file paths must round-trip through JSON, and CRLF sources must
report the same line numbers as LF sources.
"""

from __future__ import annotations

import io
import json
import os
from contextlib import redirect_stdout
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import design_auditor as da

SCRIPT = Path(__file__).resolve().parent / "design_auditor.py"
SKILL_ROOT = Path(__file__).resolve().parent.parent


def _run_script(args: list[str], extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[bytes]:
    env = os.environ.copy()
    env.pop("PYTHONUTF8", None)
    env.pop("PYTHONIOENCODING", None)
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [sys.executable, "-B", str(SCRIPT), *args],
        capture_output=True,
        env=env,
        timeout=60,
    )


class TestCrossPlatformEncoding(unittest.TestCase):
    def test_cp949_console_does_not_crash_on_emoji_output(self) -> None:
        html = (
            '<!doctype html>\n<html lang="ko">\n<head>'
            '<meta name="viewport" content="width=device-width, initial-scale=1"></head>\n'
            "<body><div>🚀 ✨ ⚡</div></body>\n</html>\n"
        )
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "이모지.html"
            p.write_text(html, encoding="utf-8")
            proc = _run_script(["audit-code", str(p), "--format", "json"], {"PYTHONIOENCODING": "cp949"})
            self.assertEqual(proc.returncode, 0, proc.stderr)
            payload = json.loads(proc.stdout.decode("utf-8"))  # the CLI reconfigures stdout to UTF-8
            icon = [f for f in payload["findings"] if f["rule_id"] == "SLOP-ICON-01"]
            self.assertTrue(icon)
            self.assertIn("🚀", icon[0]["evidence"])

    def test_korean_path_roundtrips_through_json(self) -> None:
        src = SKILL_ROOT / "examples" / "design-tokens.dtcg.json"
        with tempfile.TemporaryDirectory() as td:
            kdir = Path(td) / "한글 경로"
            kdir.mkdir()
            p = kdir / "토큰.json"
            p.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                code = da.main(["audit-tokens", str(p), "--format", "json"])
            self.assertEqual(code, 0)
            rep = json.loads(out.getvalue())
            self.assertEqual(Path(rep["file"]), p)

    def test_crlf_and_lf_report_the_same_line_numbers(self) -> None:
        lines = ['<!doctype html>', '<html lang="en">', "<body>", "", '<img src="x.png">', "</body>", "</html>"]
        line_numbers: list[int] = []
        with tempfile.TemporaryDirectory() as td:
            for newline in ("\n", "\r\n"):
                p = Path(td) / ("crlf.html" if newline == "\r\n" else "lf.html")
                p.write_bytes(newline.join(lines).encode("utf-8"))
                rep = da.audit_code_path(p)
                img = [f for f in rep["findings"] if f["rule_id"] == "A11Y-IMG-01"]
                self.assertEqual(len(img), 1)
                line_numbers.append(img[0]["line"])
        self.assertEqual(line_numbers, [5, 5])


if __name__ == "__main__":
    unittest.main()
