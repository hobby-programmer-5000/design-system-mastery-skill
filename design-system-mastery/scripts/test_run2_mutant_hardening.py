#!/usr/bin/env python3
"""Run 2 mutant-hardening boundary tests (kills 11 real boundary/formatting survivors)."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

import design_auditor as da


class TestRun2MutantHardening(unittest.TestCase):
    """Exact assertions for oklab %, weight=599, weakest_pair hex, line numbers, cubic-bezier CSS, and non-dict modifiers."""

    def test_oklab_percent_and_weight_599_and_weakest_pair_hex(self) -> None:
        r, g, b, _ = da.parse_color("oklab(50% 0.04 -0.02)")
        r2, g2, b2, _ = da.parse_color("oklab(0.5 0.04 -0.02)")
        self.assertAlmostEqual(r, r2, places=4)
        self.assertAlmostEqual(g, g2, places=4)
        self.assertAlmostEqual(b, b2, places=4)

        res599 = da.evaluate_contrast("#1C1917", "#FAF8F5", size_px=16.0, weight=599)
        self.assertEqual(res599["apca_w3"]["recommended_min_abs_lc"], 75.0)

        pal = da.evaluate_palette(["#0072B2", "#E69F00"])
        self.assertEqual(pal["vision_checks"]["normal"]["weakest_pair"], ["#0072B2", "#E69F00"])

    def test_exact_first_line_for_offgrid_and_duplicate_h1(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "lines.html"
            p.write_text(
                '<!doctype html>\n<html lang="en">\n<body>\n'
                '<div class="p-7">a</div>\n'
                '<h1>First</h1>\n'
                '<div class="p-9">b</div>\n'
                '<h1>Second</h1>\n'
                '</body></html>\n',
                encoding="utf-8",
            )
            rep = da.audit_code_path(p)
            by_id = {f["rule_id"]: f for f in rep["findings"]}
            self.assertEqual(by_id["SLOP-LAYOUT-02"]["line"], 4)
            self.assertEqual(by_id["A11Y-HEADING-01"]["line"], 5)

    def test_oklab_token_cubic_bezier_css_and_exact_line_and_non_dict_modifiers(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # Valid oklab token + cubicBezier with distinct val[1] vs val[2]
            tok = {
                "primitive": {
                    "color": {"$type": "color", "ol": {"$value": {"colorSpace": "oklab", "components": [0.55, 0.04, -0.02]}}},
                    "motion": {"ease": {"$type": "cubicBezier", "$value": [0.2, 0.9, 0.1, 1.0]}},
                },
                "semantic": {"color": {"$type": "color", "accent": {"$value": "{primitive.color.ol}"}}},
            }
            tp = Path(td) / "oklab.json"
            css_p = Path(td) / "out.css"
            tp.write_text(json.dumps(tok), encoding="utf-8")
            rep = da.audit_tokens_file(tp, export_css_path=css_p)
            self.assertEqual(rep["verdict"], "PASS", rep["findings"])
            css_txt = css_p.read_text(encoding="utf-8")
            self.assertIn("cubic-bezier(0.2, 0.9, 0.1, 1.0)", css_txt)
            self.assertIn("oklab(0.55 0.04 -0.02)", css_txt)

            # Duration & colorSpace error line == 1
            bad_tok = {
                "primitive": {
                    "color": {"$type": "color", "c": {"$value": {"colorSpace": "oklch", "components": [0.5, 0.1]}}},
                    "motion": {"d": {"$type": "duration", "$value": {"value": 100, "unit": "px"}}},
                },
                "semantic": {"color": {"$type": "color", "x": {"$value": "{primitive.color.c}"}}},
            }
            bp = Path(td) / "bad.json"
            bp.write_text(json.dumps(bad_tok), encoding="utf-8")
            brep = da.audit_tokens_file(bp)
            bmap = {f["rule_id"]: f for f in brep["findings"]}
            self.assertEqual(bmap["DTCG-COMP-01"]["line"], 1)
            self.assertEqual(bmap["DTCG-COLOR-04"]["line"], 1)

            # Non-dict resolver line == 1 and non-dict modifiers -> modifiers_count == 0
            r1 = Path(td) / "r1.json"
            r1.write_text("[]", encoding="utf-8")
            self.assertEqual(da.audit_resolver_file(r1)["findings"][0]["line"], 1)

            r2 = Path(td) / "r2.json"
            r2.write_text(json.dumps({"version": "2025.10", "sets": {}, "modifiers": [], "resolutionOrder": []}), encoding="utf-8")
            self.assertEqual(da.audit_resolver_file(r2)["modifiers_count"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
