#!/usr/bin/env python3
"""Run 2 oracle tests closing every Clean-Room Round 1 P1 and P2 finding (CR-1..CR-6)."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

import design_auditor as da

SKILL_ROOT = Path(__file__).resolve().parent.parent


class TestCleanRoomR1Fixes(unittest.TestCase):
    """Covers CR-1 (DTCG gradient & all composites), CR-2 (all 26 DOIs + AC-14 refs), CR-4/5/6."""

    def test_cr1_dtcg_gradient_and_all_composite_tokens(self) -> None:
        # AC-7: gradient, typography, shadow, border, transition, $root, $deprecated, bool rejection
        valid_doc = {
            "primitive": {
                "color": {
                    "$type": "color",
                    "brand": {
                        "$root": {"$value": {"colorSpace": "oklch", "components": [0.5, 0.14, 30], "hex": "#B53A1B"}},
                        "old": {"$deprecated": True, "$value": "#B53A1B"},
                    },
                }
            },
            "semantic": {
                "gradient": {
                    "surface": {
                        "$type": "gradient",
                        "$value": [
                            {"color": "{primitive.color.brand}", "position": 0.0},
                            {"color": "#FAF8F5", "position": 1.0},
                        ],
                    }
                },
                "shadow": {
                    "card": {
                        "$type": "shadow",
                        "$value": {
                            "color": "#1C1917",
                            "offsetX": {"value": 0, "unit": "px"},
                            "offsetY": {"value": 2, "unit": "px"},
                            "blur": {"value": 4, "unit": "px"},
                            "spread": {"value": 0, "unit": "px"},
                        },
                    }
                },
            },
        }
        with tempfile.TemporaryDirectory() as td:
            p_ok = Path(td) / "valid_comp.json"
            p_ok.write_text(json.dumps(valid_doc), encoding="utf-8")
            rep_ok = da.audit_tokens_file(p_ok)
            self.assertEqual(rep_ok["verdict"], "PASS", rep_ok["findings"])
            self.assertEqual(rep_ok["deprecated_count"], 1)

            bad_doc = {
                "primitive": {
                    "color": {"$type": "color", "b": {"$value": {"colorSpace": "oklch", "components": [True, 0.1, 30]}}},
                },
                "semantic": {
                    "grad": {"$type": "gradient", "$value": [{"color": "#000", "position": 1.5}]},
                    "grad_bool": {"$type": "gradient", "$value": [{"color": "#000", "position": True}, {"color": "#fff", "position": 1}]},
                    "typo": {"$type": "typography", "$value": {"fontFamily": "serif"}},
                    "bdr": {"$type": "border", "$value": {"color": "#000"}},
                    "trn": {"$type": "transition", "$value": {"duration": "100ms"}},
                    "shd": {"$type": "shadow", "$value": {"color": "#000"}},
                },
            }
            p_bad = Path(td) / "bad_comp.json"
            p_bad.write_text(json.dumps(bad_doc), encoding="utf-8")
            rep_bad = da.audit_tokens_file(p_bad)
            self.assertEqual(rep_bad["verdict"], "FAIL")
            ids = [f["rule_id"] for f in rep_bad["findings"]]
            self.assertIn("DTCG-COLOR-04", ids)
            self.assertGreaterEqual(ids.count("DTCG-COMP-01"), 6)

    def test_cr2_all_26_dois_and_all_ac14_reference_packs(self) -> None:
        # AC-13: all 26 verified DOIs/arXiv IDs present in global-references-and-citations.md
        refs = (SKILL_ROOT / "references" / "global-references-and-citations.md").read_text(encoding="utf-8")
        all_26_dois = (
            "10.1145/3635636.3656204",
            "10.1145/169059.169179",
            "10.1080/01621459.1984.10478080",
            "10.1038/s41467-020-19160-7",
            "10.1126/sciadv.adn5290",
            "10.1037/h0055392",
            "10.1145/3173574.3174108",
            "10.1145/3613904.3642436",
            "10.1145/1753326.1753357",
            "10.1080/17470215208416600",
            "10.1109/TVCG.2015.2473855",
            "10.1145/223355.223680",
            "10.1007/s10664-022-10181-y",
            "10.1007/978-3-540-89350-9_6",
            "10.48550/arXiv.2505.15049",
            "10.1167/11.5.8",
            "10.48550/arXiv.2604.09577",
            "10.1109/TVCG.2009.113",
            "10.1109/TVCG.2009.111",
            "10.1145/191666.191729",
            "10.1080/10447318.2024.2304912",
            "10.48550/arXiv.2603.13036",
            "10.1207/s15516709cog1202_4",
            "10.1016/S0953-5438%2800%2900031-X",
            "10.1145/3502222",
            "10.1109/ICSE55347.2025.00109",
        )
        self.assertEqual(len(all_26_dois), 26)
        for doi in all_26_dois:
            self.assertIn(doi, refs, f"Missing DOI {doi}")

        # AC-14: verify all three other reference packs contain required upgraded sections
        slop_doc = (SKILL_ROOT / "references" / "anti-slop-taxonomy.md").read_text(encoding="utf-8")
        for kw in ("WebAIM Million 2026", "83.9%", "DesignRepair", "Gray et al., 2018, 2024"):
            self.assertIn(kw, slop_doc)

        domains_doc = (SKILL_ROOT / "references" / "universal-design-domains.md").read_text(encoding="utf-8")
        for kw in ("2.5.8", "2.4.11", "2.4.13", "WAI-ARIA", "Legge & Bigelow", "Wallace et al., 2022", "Kramida", "Crameri et al., 2020"):
            self.assertIn(kw, domains_doc)

        tokens_doc = (SKILL_ROOT / "references" / "global-systems-and-tokens.md").read_text(encoding="utf-8")
        for kw in ("$root", "resolutionOrder", "etalab-2.0", "USWDS", "Primer", "Polaris", "Radix", "Open Props", "Style Dictionary", "Machado"):
            self.assertIn(kw, tokens_doc)

    def test_cr4_cr5_cr6_mixed_case_aria_arabic_fractional_zoom_order_and_ja_zh_copy(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # CR-4: mixed-case Aria-Label should NOT trigger empty link/button false positive
            p_aria = Path(td) / "mixed_aria.html"
            p_aria.write_text(
                '<!doctype html><html lang="en"><body><h1>Ok</h1>'
                '<a href="/home" Aria-Label="Home"></a>'
                '<button ARIA-LABEL="Close"></button></body></html>',
                encoding="utf-8",
            )
            self.assertEqual(da.audit_code_path(p_aria)["findings"], [])

            # CR-5 & CR-6: fractional Arabic letter-spacing (0.05em) + content before name="viewport"
            p_ar = Path(td) / "ar_zoom.html"
            p_ar.write_text(
                '<!doctype html><html lang="ar"><head>'
                '<meta content="width=device-width, maximum-scale=1" name="viewport">'
                '<style>.t { letter-spacing: 0.05em; }</style></head>'
                '<body><h1>مرحبا بالعالم</h1></body></html>',
                encoding="utf-8",
            )
            ids = {f["rule_id"] for f in da.audit_code_path(p_ar)["findings"]}
            self.assertIn("SLOP-RTL-02", ids)
            self.assertIn("A11Y-ZOOM-01", ids)

            # AC-2: JA and ZH microcopy slop detection
            p_cjk = Path(td) / "ja_zh.md"
            p_cjk.write_text("次世代のシームレス体験\n赋能行业重塑未来体验\n", encoding="utf-8")
            cjk_ids = {f["rule_id"] for f in da.audit_copy_file(p_cjk)["findings"]}
            self.assertIn("COPY-SLOP-03", cjk_ids)
            self.assertIn("COPY-SLOP-04", cjk_ids)


if __name__ == "__main__":
    unittest.main(verbosity=2)
