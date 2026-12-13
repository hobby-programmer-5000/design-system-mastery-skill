#!/usr/bin/env python3
"""Boundary, hostile-input, and mutant-hardening oracle tests for design_auditor.py."""

from __future__ import annotations

import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
import unittest

import design_auditor as da


class TestBoundaryAndMutantOracle(unittest.TestCase):
    """Targeted boundary assertions ensuring zero tautological tests."""

    def test_srgb_linear_exact_004045_boundary(self) -> None:
        # Kills LtE -> Lt mutant at WCAG 2.2 threshold 0.04045
        val = da._srgb_to_linear(0.04045)
        self.assertEqual(val, 0.04045 / 12.92)

    def test_apca_size_exact_boundaries(self) -> None:
        # Kills GtE -> Gt on size_px >= 28.0 and >= 18.0 and weight >= 600
        r28 = da.evaluate_contrast("#1C1917", "#FAF8F5", size_px=28.0, weight=400)
        self.assertEqual(r28["apca_w3"]["recommended_min_abs_lc"], 45.0)
        r18 = da.evaluate_contrast("#1C1917", "#FAF8F5", size_px=18.0, weight=400)
        self.assertEqual(r18["apca_w3"]["recommended_min_abs_lc"], 60.0)
        r600 = da.evaluate_contrast("#1C1917", "#FAF8F5", size_px=16.0, weight=600)
        self.assertEqual(r600["apca_w3"]["recommended_min_abs_lc"], 60.0)

    def test_single_p0_finding_fails_code_audit_and_reports_first_blob_line(self) -> None:
        # Kills counts["P0"] > 0 -> > 1 AND blob_matches[0] -> [1]
        with tempfile.TemporaryDirectory() as td:
            p1 = Path(td) / "one_p0.html"
            p1.write_text('<!doctype html><html lang="en"><body><h1>Ok</h1><img src="x.png"></body></html>', encoding="utf-8")
            rep1 = da.audit_code_path(p1)
            self.assertEqual(rep1["severity_counts"]["P0"], 1)
            self.assertEqual(rep1["verdict"], "FAIL")

            p2 = Path(td) / "blobs.html"
            p2.write_text(
                '<!doctype html><html lang="en"><body>\n'
                '<h1>Title</h1>\n'
                '<div class="blur-3xl"></div>\n'
                '<div class="blur-3xl"></div>\n'
                '</body></html>\n',
                encoding="utf-8",
            )
            rep2 = da.audit_code_path(p2)
            blob_f = [f for f in rep2["findings"] if f["rule_id"] == "SLOP-LAYOUT-03"]
            self.assertEqual(len(blob_f), 1)
            self.assertEqual(blob_f[0]["line"], 3)

    def test_display_p3_none_component_and_non_dict_resolver(self) -> None:
        # Kills c == "none" -> != in display-p3 extraction AND non-dict resolver counts
        with tempfile.TemporaryDirectory() as td:
            tok = {
                "primitive": {
                    "color": {
                        "$type": "color",
                        "p3": {"$value": {"colorSpace": "display-p3", "components": [0.85, 0.25, "none"]}},
                    }
                },
                "semantic": {
                    "color": {"$type": "color", "accent": {"$value": "{primitive.color.p3}"}}
                },
            }
            tp = Path(td) / "p3.json"
            tp.write_text(json.dumps(tok), encoding="utf-8")
            trep = da.audit_tokens_file(tp)
            self.assertEqual(trep["verdict"], "PASS", trep["findings"])

            rp = Path(td) / "list.resolver.json"
            rp.write_text("[]", encoding="utf-8")
            rrep = da.audit_resolver_file(rp)
            self.assertEqual(rrep["verdict"], "FAIL")
            self.assertEqual(rrep["severity_counts"], {"P0": 1, "P1": 0, "P2": 0, "P3": 0})

    def test_cli_defaults_markdown_and_json_indent(self) -> None:
        # Kills default weight=400 -> 401 and json indent=2 -> 1
        args = da.build_parser().parse_args(["check-contrast", "#1C1917", "#FAF8F5"])
        self.assertEqual(args.weight, 400)
        self.assertEqual(args.size, 16.0)

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = da.main(["check-contrast", "#1C1917", "#FAF8F5", "--format", "json"])
        self.assertEqual(rc, 0)
        self.assertIn('\n  "foreground":', buf.getvalue())

        # Markdown formatting smoke for check-contrast and check-palette
        md_c = da.format_markdown(da.evaluate_contrast("#1C1917", "#FAF8F5"), "check-contrast")
        self.assertIn("WCAG 2.2 (Normative)", md_c)
        md_p = da.format_markdown(da.evaluate_palette(["#0072B2", "#E69F00"]), "check-palette")
        self.assertIn("deuteranopia", md_p)

    def test_palette_error_on_single_color(self) -> None:
        with self.assertRaises(ValueError):
            da.evaluate_palette(["#1C1917"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
