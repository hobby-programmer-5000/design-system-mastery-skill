#!/usr/bin/env python3
"""Additional edge-case tests closing mutant gaps discovered during Stage 3 re-gate."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

import design_auditor as da


class TestStage3RegressionEdges(unittest.TestCase):
    """Covers exact 2x <h1>, cubicBezier y1 overshoot vs x2 invalid, and markdown table formatting."""

    def test_exact_two_h1_triggers_heading_01(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "two_h1.html"
            p.write_text('<!doctype html><html lang="en"><body><h1>First</h1><h1>Second</h1></body></html>', encoding="utf-8")
            rep = da.audit_code_path(p)
            ids = {f["rule_id"] for f in rep["findings"]}
            self.assertIn("A11Y-HEADING-01", ids)

    def test_cubic_bezier_allows_y_overshoot_but_rejects_invalid_x2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # y1 = 1.4 is valid CSS spring overshoot; x1 and x2 are in [0, 1] -> PASS
            ok_tok = {
                "primitive": {"motion": {"spring": {"$type": "cubicBezier", "$value": [0.2, 1.4, 0.5, 1.0]}}},
                "semantic": {"motion": {"spring": {"$type": "cubicBezier", "$value": "{primitive.motion.spring}"}}},
            }
            p_ok = Path(td) / "ok_cb.json"
            p_ok.write_text(json.dumps(ok_tok), encoding="utf-8")
            self.assertEqual(da.audit_tokens_file(p_ok)["verdict"], "PASS")

            # x2 = 1.4 is invalid even when x1 and y1 are valid -> FAIL
            bad_tok = {
                "primitive": {"motion": {"bad": {"$type": "cubicBezier", "$value": [0.2, 0.5, 1.4, 1.0]}}},
                "semantic": {"motion": {"bad": {"$type": "cubicBezier", "$value": "{primitive.motion.bad}"}}},
            }
            p_bad = Path(td) / "bad_cb.json"
            p_bad.write_text(json.dumps(bad_tok), encoding="utf-8")
            self.assertEqual(da.audit_tokens_file(p_bad)["verdict"], "FAIL")

    def test_format_markdown_empty_and_non_empty_findings(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            clean_p = Path(td) / "ok.html"
            clean_p.write_text('<!doctype html><html lang="en"><body><h1>Ok</h1></body></html>', encoding="utf-8")
            clean_md = da.format_markdown(da.audit_code_path(clean_p), "audit-code")
            self.assertIn("No issues detected.", clean_md)

            bad_p = Path(td) / "bad.html"
            bad_p.write_text('<!doctype html><html lang="en"><body><img src="x.png"></body></html>', encoding="utf-8")
            bad_md = da.format_markdown(da.audit_code_path(bad_p), "audit-code")
            self.assertIn("| Severity | Rule | Location | Diagnosis | Fix |", bad_md)
            self.assertIn("A11Y-IMG-01", bad_md)


if __name__ == "__main__":
    unittest.main(verbosity=2)
