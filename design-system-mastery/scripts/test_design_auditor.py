#!/usr/bin/env python3
"""Unit test suite for design_auditor.py."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

import design_auditor as da

SKILL_ROOT = Path(__file__).resolve().parent.parent


class TestContrastAndColorMath(unittest.TestCase):
    def test_black_on_white_wcag_and_apca(self) -> None:
        res = da.evaluate_contrast("#000000", "#FFFFFF", size_px=16, weight=400)
        self.assertAlmostEqual(res["wcag_2_2"]["ratio"], 21.0, places=2)
        self.assertTrue(res["wcag_2_2"]["pass_aa"])
        self.assertTrue(res["wcag_2_2"]["pass_aaa"])
        self.assertGreater(res["apca_w3"]["lc"], 105.0)
        self.assertEqual(res["apca_w3"]["polarity"], "dark-on-light")
        self.assertTrue(any("halation" in w.lower() for w in res["warnings"]))

    def test_white_on_black_apca_polarity(self) -> None:
        res = da.evaluate_contrast("#FFFFFF", "#000000", size_px=16, weight=400)
        self.assertLess(res["apca_w3"]["lc"], -105.0)
        self.assertEqual(res["apca_w3"]["polarity"], "light-on-dark")

    def test_oklch_roundtrip_and_parse(self) -> None:
        L, C, H = da.srgb_to_oklch(0.1098, 0.0980, 0.0902)  # #1C1917
        res = da.evaluate_contrast(f"oklch({L} {C} {H})", "#FAF8F5")
        self.assertGreater(res["wcag_2_2"]["ratio"], 15.0)
        self.assertTrue(res["wcag_2_2"]["pass_aaa"])
        self.assertTrue(res["apca_w3"]["pass_recommended"])

    def test_low_contrast_fails(self) -> None:
        res = da.evaluate_contrast("#999999", "#CCCCCC", size_px=16, weight=400)
        self.assertFalse(res["wcag_2_2"]["pass_aa"])
        self.assertFalse(res["apca_w3"]["pass_recommended"])


class TestCodeAuditor(unittest.TestCase):
    def test_slop_html_triggers_multiple_families_and_fail(self) -> None:
        slop_html = """<!doctype html>
<html lang="ko">
<head>
<style>
body { font-family: Inter, sans-serif; color: #ffffff; background: #000000; }
.btn { outline: none; transition: all 0.3s; }
</style>
</head>
<body>
  <section class="bg-gradient-to-r from-indigo-500 via-purple-500 to-cyan-400">
    <div class="blur-3xl opacity-30"></div>
    <div class="blur-3xl opacity-20"></div>
    <h1 class="bg-clip-text text-transparent">🚀 Supercharge your workflow</h1>
    <h3>✨ 혁신적인 올인원 솔루션입니다</h3>
    <img src="hero.png">
    <div class="rounded-2xl shadow-xl backdrop-blur-md p-7">Card 1</div>
    <div class="rounded-2xl shadow-xl backdrop-blur-md p-7">Card 2</div>
    <div class="rounded-2xl shadow-xl backdrop-blur-md p-7">Card 3</div>
  </section>
</body>
</html>"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "slop.html"
            p.write_text(slop_html, encoding="utf-8")
            report = da.audit_code_path(p)
            ids = {f["rule_id"] for f in report["findings"]}
            self.assertEqual(report["verdict"], "FAIL")
            self.assertTrue(report["multi_family_slop_risk"])
            for expected in (
                "SLOP-COLOR-01",
                "SLOP-LAYOUT-01",
                "SLOP-TYPE-01",
                "SLOP-TYPE-02",
                "SLOP-ICON-01",
                "SLOP-CJK-01",
                "A11Y-FOCUS-01",
                "A11Y-IMG-01",
                "A11Y-HEADING-02",
                "MOTION-REDUCE-01",
                "SLOP-COPY-01",
            ):
                self.assertIn(expected, ids, f"Missing expected rule {expected}")

    def test_clean_craft_code_passes_zero_p0_p1(self) -> None:
        clean_html = """<!doctype html>
<html lang="ko">
<head>
<style>
:root { --surface: #FAF8F5; --ink: #1C1917; --accent: #B53A1B; }
body {
  font-family: "IBM Plex Sans", "Pretendard", sans-serif;
  background: var(--surface);
  color: var(--ink);
  word-break: keep-all;
  overflow-wrap: break-word;
}
a:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.metric { font-variant-numeric: tabular-nums; transition: opacity 180ms ease-out; }
@media (prefers-reduced-motion: reduce) { .metric { transition: none; } }
</style>
</head>
<body>
  <main>
    <h1>토큰 명세서</h1>
    <h2>명암비 기준</h2>
    <p>모든 본문 텍스트는 최소 명암비 기준을 충족합니다.</p>
    <img src="diagram.svg" alt="3-tier DTCG token hierarchy diagram" />
  </main>
</body>
</html>"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "clean.html"
            p.write_text(clean_html, encoding="utf-8")
            report = da.audit_code_path(p)
            self.assertEqual(report["verdict"], "PASS", f"Unexpected findings: {report['findings']}")
            self.assertEqual(report["severity_counts"]["P0"], 0)
            self.assertEqual(report["severity_counts"]["P1"], 0)


class TestTokensAndBriefAuditors(unittest.TestCase):
    def test_starter_dtcg_tokens_pass(self) -> None:
        tokens_path = SKILL_ROOT / "examples" / "design-tokens.dtcg.json"
        report = da.audit_tokens_file(tokens_path)
        self.assertEqual(report["verdict"], "PASS", f"Starter tokens failed: {report['findings']}")
        self.assertGreaterEqual(report["token_count"], 20)
        self.assertGreaterEqual(len(report["semantic_contrast_checks"]), 3)

    def test_circular_alias_and_low_contrast_fail(self) -> None:
        bad_tokens = {
            "primitive": {
                "color": {
                    "$type": "color",
                    "a": {"$value": "{primitive.color.b}"},
                    "b": {"$value": "{primitive.color.a}"},
                    "light": {"$value": "#EEEEEE"},
                    "pale": {"$value": "#DDDDDD"},
                }
            },
            "semantic": {
                "color": {
                    "$type": "color",
                    "surface-canvas": {"$value": "{primitive.color.light}"},
                    "ink-primary": {"$value": "{primitive.color.pale}"},
                }
            },
            "component": {
                "btn": {
                    "bg": {"$type": "color", "$value": "#FF00FF"}
                }
            },
        }
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.json"
            p.write_text(json.dumps(bad_tokens), encoding="utf-8")
            report = da.audit_tokens_file(p)
            ids = {f["rule_id"] for f in report["findings"]}
            self.assertEqual(report["verdict"], "FAIL")
            self.assertIn("DTCG-ALIAS-01", ids)
            self.assertIn("DTCG-CONTRAST-01", ids)
            self.assertIn("DTCG-TIER-03", ids)

    def test_brief_auditor_catches_placeholders_and_passes_filled_brief(self) -> None:
        template_path = SKILL_ROOT / "examples" / "DESIGN.template.md"
        tpl_report = da.audit_brief_file(template_path)
        self.assertGreater(tpl_report["unfilled_placeholders"], 0)
        self.assertEqual(tpl_report["verdict"], "WARN")

        filled = """# DESIGN.md
## Domain & Viewing Context
Native desktop IDE + CLI for database engineers (1440px desktop, 80-col terminal, ko-KR + en-US).
## Visual Thesis
Graphite paper surfaces with 1px hairline rules and ochre status indicators.
## Anti-Slop Banlist
No purple-cyan gradients, no Inter-only typography, no emoji icons.
## Color Palette & Contrast
OKLCH 3-tier tokens meeting WCAG 2.2 AA (>= 4.5:1) and APCA |Lc| >= 75.
## Typography & Script
IBM Plex Sans + Pretendard + IBM Plex Mono with keep-all and tabular-nums.
## Layout Geometry & Spacing
4px base grid, 72% primary canvas, hairline elevation.
## Accessibility & Motion
Mandatory :focus-visible rings and prefers-reduced-motion spring fallbacks.
## Voice & Microcopy
Verb-noun labels checked via anti-slop-editor.
"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "DESIGN.md"
            p.write_text(filled, encoding="utf-8")
            ok_report = da.audit_brief_file(p)
            self.assertEqual(ok_report["verdict"], "PASS", f"Unexpected findings: {ok_report['findings']}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
