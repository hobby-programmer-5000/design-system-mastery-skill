#!/usr/bin/env python3
"""Input-robustness and exit-code contract tests for design_auditor.py (E2).

Covers the paths the existing suite does not: malformed or missing inputs must
produce a structured error with exit code 2 instead of a traceback, while a
valid file with no tokens stays a Finding-level failure (exit code 1).

A 100 MB time-limit fixture is intentionally not created here: there is no size
cap yet (planned in A10), so the only assertion would be wall-clock flakiness.
That measurement belongs in the performance benchmark.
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

MINIMAL_TOKENS = {
    "primitive": {
        "color": {
            "$type": "color",
            "ink": {"$value": {"colorSpace": "srgb", "components": [0, 0, 0]}},
        }
    },
    "semantic": {
        "color": {
            "$type": "color",
            "text": {"$value": "{primitive.color.ink}"},
        }
    },
}


class TestInputRobustnessAndExitCodes(unittest.TestCase):
    """A6 + E2: no traceback for bad input; 0/1/2 contract is explicit."""

    def _run(self, argv: list[str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = da.main(argv)
        return code, out.getvalue(), err.getvalue()

    def _run_json(self, argv: list[str]) -> tuple[int, dict]:
        code, out, _ = self._run(argv + ["--format", "json"])
        return code, json.loads(out)

    def test_empty_token_file_exits_2_with_structured_error(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "empty.json"
            p.write_text("", encoding="utf-8")
            code, payload = self._run_json(["audit-tokens", str(p)])
            self.assertEqual(code, 2)
            self.assertEqual(payload["error"]["code"], "INPUT-JSON-01")
            self.assertIn(str(p), payload["error"]["input"])

    def test_truncated_json_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "truncated.json"
            p.write_text("{", encoding="utf-8")
            code, payload = self._run_json(["audit-resolver", str(p)])
            self.assertEqual(code, 2)
            self.assertEqual(payload["error"]["code"], "INPUT-JSON-01")

    def test_nonexistent_paths_exit_2_for_every_file_command(self) -> None:
        missing = str(Path(tempfile.gettempdir()) / "definitely-missing-dsm-input.json")
        for argv in (
            ["audit-code", missing],
            ["audit-tokens", missing],
            ["audit-resolver", missing],
            ["audit-copy", missing],
            ["audit-brief", missing],
        ):
            with self.subTest(argv=argv[0]):
                code, payload = self._run_json(argv)
                self.assertEqual(code, 2)
                self.assertEqual(payload["error"]["code"], "INPUT-PATH-01")

    def test_directory_as_file_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            code, payload = self._run_json(["audit-tokens", td])
            self.assertEqual(code, 2)
            self.assertIn(payload["error"]["code"], {"INPUT-PATH-02", "INPUT-PATH-03"})

    def test_invalid_color_and_single_color_palette_exit_2(self) -> None:
        code, payload = self._run_json(["check-contrast", "not-a-color", "#FFFFFF"])
        self.assertEqual(code, 2)
        self.assertEqual(payload["error"]["code"], "INPUT-VALUE-01")

        code, payload = self._run_json(["check-palette", "#FFFFFF"])
        self.assertEqual(code, 2)
        self.assertEqual(payload["error"]["code"], "INPUT-VALUE-01")

    def test_bom_prefixed_token_file_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bom.json"
            p.write_text(json.dumps(MINIMAL_TOKENS), encoding="utf-8-sig")
            code, _, _ = self._run(["audit-tokens", str(p)])
            self.assertEqual(code, 0)

    def test_invalid_utf8_token_file_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad-encoding.json"
            p.write_bytes(b'{"primitive": "\xff\xfe"}')
            code, payload = self._run_json(["audit-tokens", str(p)])
            self.assertEqual(code, 2)
            self.assertEqual(payload["error"]["code"], "INPUT-ENCODING-01")

    def test_invalid_utf8_code_file_does_not_crash(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.html"
            p.write_bytes(b'<html lang="en"><body>\xff\xfe<img src="x.png"></body></html>')
            code, _, _ = self._run(["audit-code", str(p)])
            self.assertEqual(code, 1)  # missing alt is a P0 Finding, not a crash

    def test_crlf_line_numbers_are_exact(self) -> None:
        html = '<!doctype html>\r\n<html lang="en">\r\n<body>\r\n\r\n<img src="x.png">\r\n</body>\r\n</html>\r\n'
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "crlf.html"
            p.write_bytes(html.encode("utf-8"))
            rep = da.audit_code_path(p)
            img = [f for f in rep["findings"] if f["rule_id"] == "A11Y-IMG-01"]
            self.assertEqual(len(img), 1)
            self.assertEqual(img[0]["line"], 5)

    def test_token_file_without_value_is_a_finding_not_a_crash(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "no-value.json"
            p.write_text('{"primitive": {"not-a-token": 1}}', encoding="utf-8")
            code, out, _ = self._run(["audit-tokens", str(p), "--format", "json"])
            self.assertEqual(code, 1)
            self.assertIn("DTCG-EMPTY-01", {f["rule_id"] for f in json.loads(out)["findings"]})

    def test_non_object_json_is_handled(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            arr = Path(td) / "array.json"
            arr.write_text("[]", encoding="utf-8")
            code, out, _ = self._run(["audit-tokens", str(arr), "--format", "json"])
            self.assertEqual(code, 1)
            self.assertIn("DTCG-EMPTY-01", {f["rule_id"] for f in json.loads(out)["findings"]})

            code, out, _ = self._run(["audit-resolver", str(arr), "--format", "json"])
            self.assertEqual(code, 1)
            self.assertIn("RES-SCHEMA-01", {f["rule_id"] for f in json.loads(out)["findings"]})

    def test_human_error_goes_to_stderr_and_stdout_stays_empty(self) -> None:
        missing = str(Path(tempfile.gettempdir()) / "definitely-missing-dsm-input.json")
        code, out, err = self._run(["audit-tokens", missing])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("ERROR [INPUT-PATH-01]", err)

    def test_valid_starter_tokens_still_pass_with_exit_0(self) -> None:
        code, out, _ = self._run(
            ["audit-tokens", str(SKILL_ROOT / "examples" / "design-tokens.dtcg.json"), "--format", "json"]
        )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["verdict"], "PASS")


if __name__ == "__main__":
    unittest.main()
