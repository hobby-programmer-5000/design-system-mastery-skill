#!/usr/bin/env python3
"""Comprehensive AC-1..AC-14 specification oracle tests for design-system-mastery v2.0."""

from __future__ import annotations

import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

import design_auditor as da

SKILL_ROOT = Path(__file__).resolve().parent.parent
AUDITOR = SKILL_ROOT / "scripts" / "design_auditor.py"


class TestOpenSourcePortabilityAndDocs(unittest.TestCase):
    """AC-1, AC-3, AC-13, AC-14: Open-source hygiene, starter artifacts, and verified citations."""

    def test_ac1_zero_private_paths_and_valid_frontmatter(self) -> None:
        # AC-1
        private_re = re.compile(r"(?:[A-Za-z]:\\Users\\|/Users/[a-zA-Z0-9._-]+/|/home/[a-zA-Z0-9._-]+/|custom-plugins)")
        for p in sorted(SKILL_ROOT.rglob("*")):
            if not p.is_file() or p.suffix.lower() not in {".md", ".json", ".txt", ".py"}:
                continue
            if p.name.startswith("test_"):
                continue
            txt = p.read_text(encoding="utf-8")
            if p.name == "design_auditor.py":
                # Exclude the regex definition line itself
                lines = [ln for ln in txt.splitlines() if "PRIVATE_HOST_PATH_RE" not in ln]
                txt = "\n".join(lines)
            self.assertIsNone(private_re.search(txt), f"Private host path leaked in {p.relative_to(SKILL_ROOT)}")

        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("license: MIT", skill_md)
        self.assertIn("compatibility:", skill_md)
        self.assertIn('version: "2.0.0"', skill_md)

    def test_ac3_starter_artifacts_exist_and_validate(self) -> None:
        # AC-3
        ex = SKILL_ROOT / "examples"
        for name in ("DESIGN.template.md", "design-tokens.dtcg.json", "tokens.resolver.json", "llms.template.txt"):
            self.assertTrue((ex / name).is_file(), f"Missing starter artifact {name}")

        tok_rep = da.audit_tokens_file(ex / "design-tokens.dtcg.json")
        self.assertEqual(tok_rep["verdict"], "PASS", tok_rep["findings"])
        self.assertGreaterEqual(len(tok_rep["semantic_contrast_checks"]), 6)

        res_rep = da.audit_resolver_file(ex / "tokens.resolver.json")
        self.assertEqual(res_rep["verdict"], "PASS", res_rep["findings"])
        self.assertEqual(res_rep["sets_count"], 1)
        self.assertEqual(res_rep["modifiers_count"], 1)

    def test_ac13_ac14_verified_citations_and_zero_redirects(self) -> None:
        # AC-13, AC-14
        refs = (SKILL_ROOT / "references" / "global-references-and-citations.md").read_text(encoding="utf-8")
        self.assertNotIn("vertexaisearch.cloud.google.com", refs)
        self.assertNotIn("google.com/url?", refs)
        for doi in (
            "10.1038/s41467-020-19160-7",
            "10.1109/TVCG.2009.113",
            "10.1145/3613904.3642436",
            "10.1167/11.5.8",
            "10.1145/3502222",
            "10.1145/1753326.1753357",
            "10.1109/TVCG.2015.2473855",
            "10.1007/s10664-022-10181-y",
            "10.1080/10447318.2024.2304912",
            "10.1109/ICSE55347.2025.00109",
            "10.48550/arXiv.2603.13036",
            "10.48550/arXiv.2505.15049",
            "10.48550/arXiv.2604.09577",
        ):
            self.assertIn(doi, refs, f"Missing verified DOI {doi}")
        self.assertIn("etalab-2.0", refs)
        self.assertIn("Apache-2.0", refs)


class TestColorScienceContrastAndCVD(unittest.TestCase):
    """AC-4, AC-5, AC-6: CSS Color 4, gamut mapping, WCAG 2.2 vs advisory APCA, Machado CVD."""

    def test_ac5_css_color_4_parsers_and_roundtrip_invariants(self) -> None:
        # AC-5
        r, g, b, ig = da.parse_color("#B53A1B")
        self.assertTrue(ig)
        L, C, H = da.srgb_to_oklch(r, g, b)
        r2, g2, b2, ig2 = da.oklch_to_srgb(L, C, H)
        self.assertTrue(ig2)
        self.assertAlmostEqual(r, r2, places=3)
        self.assertAlmostEqual(g, g2, places=3)
        self.assertAlmostEqual(b, b2, places=3)

        # HSL pure red -> #FF0000
        hr, hg, hb, _ = da.parse_color("hsl(0deg, 100%, 50%)")
        self.assertEqual(da.rgb_to_hex(hr, hg, hb), "#FF0000")

        # OKLab round-trip
        ol, oa, ob = da.srgb_to_oklab(r, g, b)
        r3, g3, b3, _ = da.parse_color(f"oklab({ol:.4f} {oa:.4f} {ob:.4f})")
        self.assertAlmostEqual(r, r3, places=2)
        self.assertAlmostEqual(g, g3, places=2)
        self.assertAlmostEqual(b, b3, places=2)

        # Display P3 wide-gamut green maps to sRGB with in_gamut=False
        pr, pg, pb, pig = da.parse_color("color(display-p3 0 1 0)")
        self.assertFalse(pig)
        self.assertGreater(pg, pr)
        self.assertGreater(pg, pb)

        # Out-of-gamut OKLCH preserves hue angle while reducing chroma
        mr, mg, mb, mig = da.oklch_to_srgb(0.65, 0.38, 145.0)
        self.assertFalse(mig)
        mL, mC, mH = da.srgb_to_oklch(mr, mg, mb)
        self.assertAlmostEqual(mL, 0.65, places=1)
        self.assertLess(mC, 0.38)
        self.assertLess(abs(mH - 145.0), 3.0)

        with self.assertRaises(ValueError):
            da.parse_color("not-a-color")
        with self.assertRaises(ValueError):
            da.parse_color("rgb(300, 0, 0)")

    def test_ac4_normative_wcag_vs_advisory_apca_cli(self) -> None:
        # AC-4: #5C564F on #FAF8F5 passes WCAG 2.2 AA (>= 4.5:1)
        res = da.evaluate_contrast("#5C564F", "#FAF8F5", size_px=16, weight=400)
        self.assertTrue(res["wcag_2_2"]["pass_aa"])
        self.assertIn("normative", res["wcag_2_2"]["normative_status"].lower())
        self.assertIn("advisory", res["apca_w3"]["normative_status"].lower())

        # Pair passing WCAG 2.2 AA (~4.6:1) but below advisory APCA 75: #FF9B7D on #141312 (9.05:1, |Lc|~62)
        borderline = da.evaluate_contrast("#FF9B7D", "#141312", size_px=16, weight=400)
        self.assertTrue(borderline["wcag_2_2"]["pass_aa"])
        self.assertFalse(borderline["apca_w3"]["pass_recommended"])
        self.assertEqual(da.main(["check-contrast", "#FF9B7D", "#141312", "--format", "json"]), 0)
        self.assertEqual(da.main(["check-contrast", "#FF9B7D", "#141312", "--strict-apca", "--format", "json"]), 1)

    def test_ac6_machado_cvd_and_crameri_palette_audit(self) -> None:
        # AC-6: Okabe-Ito 4-color subset passes categorical CVD check
        okabe_ito = ["#0072B2", "#E69F00", "#009E73", "#CC79A7"]
        ok_rep = da.evaluate_palette(okabe_ito, mode="categorical")
        self.assertIn(ok_rep["verdict"], {"PASS", "WARN"}, ok_rep["issues"])
        self.assertGreater(ok_rep["vision_checks"]["deuteranopia"]["min_oklab_delta_e"], 0.04)

        # Classic red-green collision fails under protanopia/deuteranopia
        bad_rg = ["#C0392B", "#6E8B3D"]
        bad_rep = da.evaluate_palette(bad_rg, mode="categorical")
        self.assertEqual(bad_rep["verdict"], "FAIL")

        # Monotonic OKLCH sequential ramp passes; non-monotonic rainbow fails Crameri monotonicity
        seq_ok = ["oklch(0.25 0.06 250)", "oklch(0.45 0.08 245)", "oklch(0.68 0.09 235)", "oklch(0.88 0.05 225)"]
        seq_rep = da.evaluate_palette(seq_ok, mode="sequential")
        self.assertEqual(seq_rep["verdict"], "PASS", seq_rep["issues"])
        self.assertTrue(seq_rep["monotonic_lightness"])

        rainbow_bad = ["#0000FF", "#00FF00", "#FFFF00", "#FF0000"]
        rb_rep = da.evaluate_palette(rainbow_bad, mode="sequential")
        self.assertEqual(rb_rep["verdict"], "FAIL")
        self.assertFalse(rb_rep["monotonic_lightness"])


class TestDTCG202510AndResolver(unittest.TestCase):
    """AC-7, AC-8: DTCG 2025.10 Format, Color, $root, composites, Resolver, and CSS export."""

    def test_ac7_ac8_root_composites_errors_and_css_export(self) -> None:
        # AC-7, AC-8
        with tempfile.TemporaryDirectory() as td:
            css_out = Path(td) / "tokens.css"
            rep = da.audit_tokens_file(SKILL_ROOT / "examples" / "design-tokens.dtcg.json", export_css_path=css_out)
            self.assertEqual(rep["verdict"], "PASS")
            css_txt = css_out.read_text(encoding="utf-8")
            self.assertIn(":root {", css_txt)
            self.assertIn("@media (prefers-color-scheme: dark)", css_txt)
            self.assertIn("--semantic-color-accent-primary: oklch(0.515 0.165 31);", css_txt)

            # Invalid DTCG Color Module object + invalid cubicBezier + invalid duration
            bad = {
                "primitive": {
                    "color": {
                        "$type": "color",
                        "badspace": {"$value": {"colorSpace": "cmyk-fake", "components": [0, 0, 0]}},
                        "badalpha": {"$value": {"colorSpace": "oklch", "components": [0.5, 0.1, 30], "alpha": 1.5, "hex": "#FFF"}},
                    },
                    "motion": {
                        "badcurve": {"$type": "cubicBezier", "$value": [1.5, 0, 0.5, 1]},
                        "baddur": {"$type": "duration", "$value": {"value": 100, "unit": "px"}},
                    },
                },
                "semantic": {
                    "color": {"$type": "color", "surface-canvas": {"$value": "{primitive.color.badalpha}"}}
                },
            }
            bad_path = Path(td) / "bad_dtcg.json"
            bad_path.write_text(json.dumps(bad), encoding="utf-8")
            bad_rep = da.audit_tokens_file(bad_path)
            ids = {f["rule_id"] for f in bad_rep["findings"]}
            self.assertEqual(bad_rep["verdict"], "FAIL")
            for code in ("DTCG-COLOR-03", "DTCG-COLOR-05", "DTCG-COLOR-06", "DTCG-COMP-01"):
                self.assertIn(code, ids)

            # Invalid resolver manifest
            bad_res = {
                "version": "1.0",
                "sets": {"core": {"sources": [{"$ref": "./missing.json"}]}},
                "modifiers": {"theme": {"default": "nope", "contexts": {"light": []}}},
                "resolutionOrder": [{"$ref": "#/sets/undefined"}],
            }
            res_path = Path(td) / "bad.resolver.json"
            res_path.write_text(json.dumps(bad_res), encoding="utf-8")
            rr = da.audit_resolver_file(res_path)
            rids = {f["rule_id"] for f in rr["findings"]}
            self.assertEqual(rr["verdict"], "FAIL")
            for code in ("RES-VER-01", "RES-REF-01", "RES-MOD-02", "RES-ORDER-02"):
                self.assertIn(code, rids)


class TestWebAIMTop6MultilingualCopyAndComments(unittest.TestCase):
    """AC-2, AC-9, AC-10, AC-11, AC-12: WebAIM Top-6, WCAG 2.2, CJK/RTL, comment immunity, copy slop."""

    def test_ac9_ac10_ac11_webaim_top6_and_multilingual_rules(self) -> None:
        # AC-9, AC-10, AC-11
        bad_html = """<!doctype html>
<html>
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no">
  <style>.ar { margin-left: 8px; letter-spacing: 2px; }</style>
</head>
<body>
  <form><input type="text" name="email"></form>
  <a href="/next"></a>
  <button></button>
  <div tabindex="3">مرحبا بالعالم</div>
  <svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/></svg>
</body>
</html>"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad_a11y.html"
            p.write_text(bad_html, encoding="utf-8")
            rep = da.audit_code_path(p)
            ids = {f["rule_id"] for f in rep["findings"]}
            self.assertEqual(rep["verdict"], "FAIL")
            for code in (
                "A11Y-LANG-01",
                "A11Y-LABEL-01",
                "A11Y-LINK-01",
                "A11Y-BTN-01",
                "A11Y-TABINDEX-01",
                "A11Y-ZOOM-01",
                "A11Y-SVG-01",
                "SLOP-RTL-01",
                "SLOP-RTL-02",
            ):
                self.assertIn(code, ids, f"Missing expected rule {code}")

            zh_p = Path(td) / "zh.html"
            zh_p.write_text('<html lang="zh"><body><h1>标题</h1></body></html>', encoding="utf-8")
            zh_ids = {f["rule_id"] for f in da.audit_code_path(zh_p)["findings"]}
            self.assertIn("SLOP-CJK-02", zh_ids)

    def test_ac12_comments_do_not_trigger_false_positives(self) -> None:
        # AC-12
        commented_html = """<!doctype html>
<html lang="en">
<head>
<style>
/* Do not use outline: none; or font-family: Inter, sans-serif; or transition: all; */
:root { --bg: #FAF8F5; --ink: #1C1917; }
body { background: var(--bg); color: var(--ink); }
</style>
</head>
<body>
  <!-- <img src="no-alt.png"> <a href="/"></a> <button></button> -->
  <main>
    <h1>Accessible Page</h1>
    <label for="q">Search</label>
    <input id="q" type="search">
    <a href="/docs">Read documentation</a>
    <button type="submit">Search</button>
    <svg aria-hidden="true" viewBox="0 0 16 16"><path d="M0 0h16"/></svg>
  </main>
</body>
</html>"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "clean_comments.html"
            p.write_text(commented_html, encoding="utf-8")
            rep = da.audit_code_path(p)
            self.assertEqual(rep["verdict"], "PASS", rep["findings"])
            self.assertEqual(rep["findings"], [])

    def test_ac2_standalone_audit_copy_and_brief_pii_gate(self) -> None:
        # AC-2, AC-1
        with tempfile.TemporaryDirectory() as td:
            slop_copy = Path(td) / "slop.md"
            slop_copy.write_text(
                "Supercharge your workflow with our next-gen platform.\n"
                "혁신적인 올인원 솔루션으로 완벽한 시너지를 경험하세요.\n"
                "Many experts say it may potentially help.\n",
                encoding="utf-8",
            )
            rep = da.audit_copy_file(slop_copy)
            self.assertEqual(rep["verdict"], "FAIL")
            ids = {f["rule_id"] for f in rep["findings"]}
            self.assertIn("COPY-SLOP-01", ids)
            self.assertIn("COPY-SLOP-02", ids)
            self.assertIn("COPY-WEASEL-01", ids)

            clean_copy = Path(td) / "clean.md"
            clean_copy.write_text(
                "WebAIM (2026) measured low-contrast text on 83.9% of homepages (range 79.1%–83.9% across 2025–2026).\n"
                "WCAG 3.0 remains a working draft with exploratory contrast criteria not yet finalized.\n"
                "```txt\nSupercharge your workflow (ignored inside code block)\n```\n",
                encoding="utf-8",
            )
            ok = da.audit_copy_file(clean_copy)
            self.assertEqual(ok["verdict"], "PASS", ok["findings"])
            self.assertGreaterEqual(ok["calibrated_uncertainty_preserved"], 3)

            pii_brief = Path(td) / "DESIGN.md"
            pii_brief.write_text(
                "# DESIGN.md\nDomain, Visual Thesis, Anti-Slop Banlist, Color OKLCH, Typography, Layout Grid, Accessibility, Voice.\n"
                "Run script at C:\\Users\\alice\\secret\\tool.py\n",
                encoding="utf-8",
            )
            br = da.audit_brief_file(pii_brief)
            self.assertIn("BRIEF-PII-01", {f["rule_id"] for f in br["findings"]})

    def test_cli_subprocess_smoke(self) -> None:
        # Subprocess end-to-end check on check-palette & audit-resolver
        proc = subprocess.run(
            [sys.executable, "-X", "utf8", "-B", str(AUDITOR), "audit-resolver", str(SKILL_ROOT / "examples" / "tokens.resolver.json"), "--format", "json"],
            capture_output=True, text=True, encoding="utf-8", check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["verdict"], "PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
