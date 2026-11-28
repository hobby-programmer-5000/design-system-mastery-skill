#!/usr/bin/env python3
"""Deterministic Design System, Color/Contrast, DTCG Token, and Anti-AI-Slop Auditor.

Zero third-party dependencies (Python 3.10+ standard library only).

Subcommands:
  audit-code     Scan HTML/CSS/JS/TS/JSX/TSX/Vue/Svelte for AI slop, token drift, CJK/RTL & a11y gaps
  audit-tokens   Validate W3C DTCG 2025.10 JSON tokens (schema, aliases, cycles, 3-tier hygiene, contrast)
  check-contrast Compute exact WCAG 2.2 ratio, APCA W3 Lc perceptual contrast, and OKLCH coordinates
  audit-brief    Verify DESIGN.md pre-commit design contract completeness and ban generic filler adjectives
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
import json
import math
from pathlib import Path
import re
import sys
from typing import Any

# Ensure UTF-8 stdout on Windows terminals
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CODE_EXTENSIONS = {".html", ".htm", ".css", ".scss", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte"}

# ---------------------------------------------------------------------------
# Color Math: sRGB <-> Linear RGB <-> OKLab / OKLCH + WCAG 2.2 + APCA W3
# ---------------------------------------------------------------------------


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


def _cbrt(x: float) -> float:
    return math.copysign(abs(x) ** (1.0 / 3.0), x)


def srgb_to_oklch(r: float, g: float, b: float) -> tuple[float, float, float]:
    """Convert normalized sRGB (0..1) to OKLCH (L 0..1, C >=0, H 0..360)."""
    lr, lg, lb = _srgb_to_linear(r), _srgb_to_linear(g), _srgb_to_linear(b)
    l_ = 0.4122214708 * lr + 0.5363325363 * lg + 0.0514459929 * lb
    m_ = 0.2119034982 * lr + 0.6806995451 * lg + 0.1073969566 * lb
    s_ = 0.0883024619 * lr + 0.2817188376 * lg + 0.6299787005 * lb

    l_c, m_c, s_c = _cbrt(l_), _cbrt(m_), _cbrt(s_)

    L = 0.2104542553 * l_c + 0.7936177850 * m_c - 0.0040720468 * s_c
    a = 1.9779984951 * l_c - 2.4285922050 * m_c + 0.4505937099 * s_c
    b_ok = 0.0259040371 * l_c + 0.7827717662 * m_c - 0.8086757660 * s_c

    C = math.hypot(a, b_ok)
    H = (math.degrees(math.atan2(b_ok, a)) + 360.0) % 360.0 if C > 1e-6 else 0.0
    return (round(L, 4), round(C, 4), round(H, 2))


def oklch_to_srgb(L: float, C: float, H: float) -> tuple[float, float, float, bool]:
    """Convert OKLCH to normalized sRGB (0..1) plus in_gamut boolean."""
    h_rad = math.radians(H)
    a = C * math.cos(h_rad)
    b_ok = C * math.sin(h_rad)

    l_c = L + 0.3963377774 * a + 0.2158037573 * b_ok
    m_c = L - 0.1055613458 * a - 0.0638541728 * b_ok
    s_c = L - 0.0894841775 * a - 1.2914855480 * b_ok

    l_ = l_c**3
    m_ = m_c**3
    s_ = s_c**3

    lr = +4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_
    lg = -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_
    lb = -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_

    in_gamut = all(-1e-4 <= ch <= 1.0 + 1e-4 for ch in (lr, lg, lb))
    return (_linear_to_srgb(lr), _linear_to_srgb(lg), _linear_to_srgb(lb), in_gamut)


def parse_color(spec: str) -> tuple[float, float, float, bool]:
    """Parse #RGB, #RRGGBB, rgb(r,g,b), or oklch(L C H) into normalized sRGB + in_gamut."""
    s = spec.strip()
    m_hex = re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", s)
    if m_hex:
        h = m_hex.group(1)
        if len(h) == 3:
            h = "".join(ch * 2 for ch in h)
        return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, True)

    m_rgb = re.fullmatch(
        r"rgb\(\s*(\d{1,3})\s*[,\s]\s*(\d{1,3})\s*[,\s]\s*(\d{1,3})\s*\)", s, re.I
    )
    if m_rgb:
        vals = [int(v) for v in m_rgb.groups()]
        if any(v > 255 for v in vals):
            raise ValueError(f"RGB channel out of 0..255 range: {spec}")
        return (vals[0] / 255.0, vals[1] / 255.0, vals[2] / 255.0, True)

    m_oklch = re.fullmatch(
        r"oklch\(\s*([0-9.]+)(%?)\s+([0-9.]+)\s+([0-9.]+)(?:deg)?\s*\)", s, re.I
    )
    if m_oklch:
        L = float(m_oklch.group(1))
        if m_oklch.group(2) == "%":
            L /= 100.0
        C = float(m_oklch.group(3))
        H = float(m_oklch.group(4))
        return oklch_to_srgb(L, C, H)

    raise ValueError(f"Unsupported color syntax: {spec!r}. Use #RRGGBB, rgb(r,g,b), or oklch(L C H).")


def rgb_to_hex(r: float, g: float, b: float) -> str:
    return "#{:02X}{:02X}{:02X}".format(
        int(round(max(0.0, min(1.0, r)) * 255)),
        int(round(max(0.0, min(1.0, g)) * 255)),
        int(round(max(0.0, min(1.0, b)) * 255)),
    )


def wcag_contrast_ratio(fg: tuple[float, float, float], bg: tuple[float, float, float]) -> float:
    """Exact WCAG 2.2 relative luminance contrast ratio."""
    def rel_lum(rgb: tuple[float, float, float]) -> float:
        r, g, b = (_srgb_to_linear(c) for c in rgb)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    l1, l2 = rel_lum(fg), rel_lum(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def apca_contrast_lc(fg: tuple[float, float, float], bg: tuple[float, float, float]) -> float:
    """APCA W3 0.0.98G-4g perceptual Lightness Contrast (Lc). Positive = dark on light."""
    def apca_y(rgb: tuple[float, float, float]) -> float:
        r, g, b = (max(0.0, min(1.0, c)) ** 2.4 for c in rgb)
        y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
        if y < 0.022:
            y = y + (0.022 - y) ** 1.414
        return y

    txt_y = apca_y(fg)
    bg_y = apca_y(bg)

    if abs(bg_y - txt_y) < 0.0005:
        return 0.0

    if bg_y > txt_y:
        sapc = (bg_y**0.56 - txt_y**0.57) * 1.14
        return 0.0 if sapc < 0.1 else (sapc - 0.027) * 100.0
    sapc = (bg_y**0.65 - txt_y**0.62) * 1.14
    return 0.0 if sapc > -0.1 else (sapc + 0.027) * 100.0


def evaluate_contrast(fg_spec: str, bg_spec: str, size_px: float = 16.0, weight: int = 400) -> dict[str, Any]:
    fr, fg_g, fb, fg_in_gamut = parse_color(fg_spec)
    br, bg_g, bb, bg_in_gamut = parse_color(bg_spec)
    fg_rgb = (fr, fg_g, fb)
    bg_rgb = (br, bg_g, bb)

    ratio = wcag_contrast_ratio(fg_rgb, bg_rgb)
    lc = apca_contrast_lc(fg_rgb, bg_rgb)
    abs_lc = abs(lc)

    is_large = size_px >= 24.0 or (size_px >= 18.66 and weight >= 700)
    wcag_aa_req = 3.0 if is_large else 4.5
    wcag_aaa_req = 4.5 if is_large else 7.0

    apca_req = 45.0 if size_px >= 28.0 else (60.0 if size_px >= 18.0 or weight >= 600 else 75.0)

    fg_hex = rgb_to_hex(*fg_rgb)
    bg_hex = rgb_to_hex(*bg_rgb)
    warnings: list[str] = []
    if not fg_in_gamut:
        warnings.append("Foreground OKLCH value was clamped to sRGB gamut.")
    if not bg_in_gamut:
        warnings.append("Background OKLCH value was clamped to sRGB gamut.")
    if {fg_hex, bg_hex} == {"#000000", "#FFFFFF"}:
        warnings.append("Pure #000000/#FFFFFF pair can cause OLED halation; prefer tinted off-black/off-white.")

    return {
        "foreground": {"input": fg_spec, "hex": fg_hex, "oklch": srgb_to_oklch(*fg_rgb)},
        "background": {"input": bg_spec, "hex": bg_hex, "oklch": srgb_to_oklch(*bg_rgb)},
        "typography_context": {"size_px": size_px, "weight": weight, "wcag_large_text": is_large},
        "wcag_2_2": {
            "ratio": round(ratio, 2),
            "pass_aa": ratio >= wcag_aa_req,
            "pass_aaa": ratio >= wcag_aaa_req,
            "pass_ui_non_text": ratio >= 3.0,
            "required_aa": wcag_aa_req,
        },
        "apca_w3": {
            "lc": round(lc, 1),
            "abs_lc": round(abs_lc, 1),
            "polarity": "dark-on-light" if lc >= 0 else "light-on-dark",
            "recommended_min_abs_lc": apca_req,
            "pass_recommended": abs_lc >= apca_req,
        },
        "warnings": warnings,
    }


# ---------------------------------------------------------------------------
# Findings Data Model
# ---------------------------------------------------------------------------


@dataclass
class Finding:
    rule_id: str
    severity: str  # P0, P1, P2, P3
    family: str
    file: str
    line: int
    message: str
    evidence: str = ""
    fix: str = ""


# ---------------------------------------------------------------------------
# Subcommand 1: audit-code (Deterministic Anti-Slop, Token, CJK/RTL & A11y)
# ---------------------------------------------------------------------------

INDIGO_CYAN_GRADIENT_RE = re.compile(
    r"(?:from-(?:indigo|violet|purple)-\d{2,3}[^\"'\n]{0,80}(?:to|via)-(?:purple|violet|indigo|cyan|blue|fuchsia|pink)-\d{2,3})"
    r"|(?:linear-gradient\([^)]{0,160}(?:#(?:6366f1|7c3aed|8b5cf6|a855f7|4f46e5)[^)]{0,80}#(?:06b6d4|3b82f6|ec4899|8b5cf6|a855f7)))",
    re.I,
)
GLASSMORPHISM_RE = re.compile(r"backdrop-blur(?:-[a-z0-9\[\]]+)?|backdrop-filter\s*:\s*blur\(", re.I)
AMBIENT_BLOB_RE = re.compile(r"blur-(?:2xl|3xl|\[[4-9]\dpx\]|\[1\d\dpx\])", re.I)
CARD_BLOAT_RE = re.compile(r"rounded-(?:2xl|3xl)[^\"'\n]{0,120}shadow-(?:lg|xl|2xl)|shadow-(?:lg|xl|2xl)[^\"'\n]{0,120}rounded-(?:2xl|3xl)", re.I)
OFFGRID_TW_RE = re.compile(r"\b(?:p|px|py|pt|pb|pl|pr|m|mx|my|mt|mb|ml|mr|gap)-(?:7|9|11|13|15|\[\d*(?:1|3|5|7|9)px\])\b")
INTER_DEFAULT_RE = re.compile(r"font-family\s*:\s*['\"]?(?:Inter|Roboto|Space Grotesk)['\"]?\s*(?:,\s*(?:system-ui|-apple-system|sans-serif))+\s*;", re.I)
GRADIENT_TEXT_RE = re.compile(r"(?:bg-clip-text[^\"'\n]{0,80}text-transparent|text-transparent[^\"'\n]{0,80}bg-clip-text|-webkit-background-clip\s*:\s*text)", re.I)
UI_EMOJI_RE = re.compile(r"[🚀✨⚡🔥💡🎯🌟💎🎉🙌🧠🤖]")
HEX_COLOR_RE = re.compile(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?\b")
CSS_VAR_RE = re.compile(r"var\(--[a-zA-Z0-9_-]+\)|--[a-zA-Z0-9_-]+\s*:")
OUTLINE_NONE_RE = re.compile(r"outline\s*:\s*(?:none|0)\b|outline-none\b", re.I)
FOCUS_VISIBLE_RE = re.compile(r":focus-visible|focus-visible:", re.I)
IMG_TAG_RE = re.compile(r"<img\b([^>]*)/?>", re.I)
HEADING_TAG_RE = re.compile(r"<h([1-6])\b", re.I)
ANIMATION_RE = re.compile(r"@keyframes\b|\banimation(?:-name)?\s*:|\btransition\s*:|\banimate-(?:bounce|pulse|ping|spin)\b", re.I)
REDUCED_MOTION_RE = re.compile(r"prefers-reduced-motion|motion-reduce:", re.I)
LAYOUT_THRASH_RE = re.compile(r"transition\s*:\s*all\b|transition-all\b", re.I)
HANGUL_RE = re.compile(r"[가-힣]{4,}")
KEEP_ALL_RE = re.compile(r"word-break\s*:\s*keep-all|break-keep", re.I)
RTL_SCRIPT_RE = re.compile(r"[\u0600-\u06FF\u0590-\u05FF]{3,}")
PHYSICAL_DIR_CSS_RE = re.compile(r"\b(?:margin|padding|border)-(?:left|right)\s*:", re.I)
NUMERIC_UI_RE = re.compile(r"(?:<table\b|price|metric|kpi|counter|stat-value|\$\d)", re.I)
TABULAR_NUMS_RE = re.compile(r"tabular-nums", re.I)

COPY_SLOP_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("EN AI slogan", re.compile(r"\b(?:supercharge your|unlock seamless|elevate your workflow|next-gen(?:eration)? platform|game-changing solution|seamlessly empower|all-in-one powerhouse|revolutionize your)\b", re.I)),
    ("KO AI slogan", re.compile(r"(?:혁신적인\s*올인원|차세대\s*AI\s*솔루션|완벽한\s*시너지|워크플로우를\s*혁신|비즈니스를\s*한\s*단계\s*끌어올)")),
    ("JA AI slogan", re.compile(r"(?:次世代のシームレス|ワークフローを劇的に変革|オールインワンソリューション)")),
    ("ZH AI slogan", re.compile(r"(?:赋能行业|一站式智能解决方案|全面提升工作效率|重塑未来体验)")),
]


def _line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def audit_code_file(path: Path) -> list[Finding]:
    text = path.read_text(encoding="utf-8", errors="replace")
    findings: list[Finding] = []
    fstr = str(path)
    ext = path.suffix.lower()

    # 1. Color & Surface Slop
    m = INDIGO_CYAN_GRADIENT_RE.search(text)
    if m:
        findings.append(Finding(
            "SLOP-COLOR-01", "P1", "color_surface", fstr, _line_of(text, m.start()),
            "Indigo/purple-to-cyan/blue gradient cliché detected (primary LLM SaaS slop signature).",
            m.group(0)[:100],
            "Replace with domain-grounded OKLCH surface/accent tokens from DESIGN.md.",
        ))

    glass_matches = list(GLASSMORPHISM_RE.finditer(text))
    if len(glass_matches) >= 3:
        findings.append(Finding(
            "SLOP-COLOR-02", "P2", "color_surface", fstr, _line_of(text, glass_matches[0].start()),
            f"Heavy glassmorphism overuse ({len(glass_matches)} backdrop-blur instances).",
            glass_matches[0].group(0),
            "Use stepped solid surfaces and 1px hairline borders; reserve blur for intentional overlays.",
        ))

    hexes = {h.lower() for h in HEX_COLOR_RE.findall(text)}
    has_pure_black = "#000" in hexes or "#000000" in hexes
    has_pure_white = "#fff" in hexes or "#ffffff" in hexes
    if has_pure_black and has_pure_white:
        findings.append(Finding(
            "SLOP-COLOR-03", "P2", "color_surface", fstr, 1,
            "Both pure #000000 and #FFFFFF found; risks harsh OLED halation.",
            "#000000 + #FFFFFF",
            "Shift to tinted dark ink (OKLCH L=0.15-0.22) and warm/cool paper white (L=0.96-0.98).",
        ))

    raw_hex_count = len(HEX_COLOR_RE.findall(text))
    if raw_hex_count >= 8 and not CSS_VAR_RE.search(text):
        findings.append(Finding(
            "SLOP-COLOR-04", "P2", "tokens", fstr, 1,
            f"{raw_hex_count} hardcoded hex colors with zero CSS custom property token references.",
            f"{raw_hex_count} raw hex literals",
            "Promote colors into W3C DTCG 2025.10 semantic tokens mapped to CSS custom properties.",
        ))

    # 2. Layout & Card Slop
    card_matches = list(CARD_BLOAT_RE.finditer(text))
    if len(card_matches) >= 3:
        findings.append(Finding(
            "SLOP-LAYOUT-01", "P1", "layout", fstr, _line_of(text, card_matches[0].start()),
            f"Repeated rounded-2xl/3xl + shadow-lg/xl/2xl card-bloat pattern ({len(card_matches)} instances).",
            card_matches[0].group(0)[:100],
            "Remove boxitis; establish hierarchy via grid rhythm, whitespace, typography, and subtle 1px borders.",
        ))

    blob_matches = list(AMBIENT_BLOB_RE.finditer(text))
    if len(blob_matches) >= 2:
        findings.append(Finding(
            "SLOP-LAYOUT-03", "P2", "layout", fstr, _line_of(text, blob_matches[0].start()),
            f"Ambient blurred gradient orbs detected ({len(blob_matches)} heavy blur-2xl/3xl blocks).",
            blob_matches[0].group(0),
            "Replace decorative glow blobs with real product visuals, diagrams, or disciplined negative space.",
        ))

    offgrid_matches = list(OFFGRID_TW_RE.finditer(text))
    if len(offgrid_matches) >= 2:
        findings.append(Finding(
            "SLOP-LAYOUT-02", "P2", "layout", fstr, _line_of(text, offgrid_matches[0].start()),
            f"Off-grid spacing utilities detected ({', '.join(m.group(0) for m in offgrid_matches[:4])}).",
            offgrid_matches[0].group(0),
            "Snap spacing to a 4px/8px (or 2x Grid) token scale.",
        ))

    # 3. Typography, Iconography & Script Hygiene
    m_font = INTER_DEFAULT_RE.search(text)
    if m_font:
        findings.append(Finding(
            "SLOP-TYPE-01", "P1", "typography", fstr, _line_of(text, m_font.start()),
            "Generic Inter/Roboto/Space Grotesk solo font-family default detected.",
            m_font.group(0),
            "Pair a domain-appropriate display face with a curated script-aware body font stack.",
        ))

    m_gtext = GRADIENT_TEXT_RE.search(text)
    if m_gtext:
        findings.append(Finding(
            "SLOP-TYPE-02", "P1", "typography", fstr, _line_of(text, m_gtext.start()),
            "Gradient-clipped headline text detected (high-frequency AI landing page tell).",
            m_gtext.group(0)[:100],
            "Use crisp solid ink with intentional scale, weight contrast, and tight display tracking.",
        ))

    emoji_matches = list(UI_EMOJI_RE.finditer(text))
    if len(emoji_matches) >= 2 and ext in {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"}:
        findings.append(Finding(
            "SLOP-ICON-01", "P1", "iconography", fstr, _line_of(text, emoji_matches[0].start()),
            f"Decorative emoji used as UI icons ({len(emoji_matches)} occurrences).",
            "".join(sorted({m.group(0) for m in emoji_matches})),
            "Replace with a cohesive single-stroke SVG icon system (Lucide, Phosphor, Tabler, SF/Material Symbols).",
        ))

    if NUMERIC_UI_RE.search(text) and not TABULAR_NUMS_RE.search(text) and ext in {".css", ".scss", ".html", ".tsx", ".jsx"}:
        findings.append(Finding(
            "SLOP-TYPE-03", "P3", "typography", fstr, 1,
            "Tabular/numeric UI indicators found without `tabular-nums` alignment.",
            "Missing font-variant-numeric: tabular-nums",
            "Apply `tabular-nums` to KPIs, prices, timestamps, and table numeric columns.",
        ))

    if HANGUL_RE.search(text) and not KEEP_ALL_RE.search(text) and ext in {".html", ".htm", ".css", ".scss", ".tsx", ".jsx"}:
        findings.append(Finding(
            "SLOP-CJK-01", "P1", "multilingual", fstr, 1,
            "Korean Hangul UI content detected without `word-break: keep-all` / `break-keep` (KLREQ).",
            "Missing keep-all rule",
            "Add `word-break: keep-all; overflow-wrap: break-word;` on Korean prose containers.",
        ))

    if RTL_SCRIPT_RE.search(text) and PHYSICAL_DIR_CSS_RE.search(text):
        m_dir = PHYSICAL_DIR_CSS_RE.search(text)
        assert m_dir is not None
        findings.append(Finding(
            "SLOP-RTL-01", "P2", "multilingual", fstr, _line_of(text, m_dir.start()),
            "RTL script present alongside physical left/right CSS properties (ALREQ).",
            m_dir.group(0),
            "Migrate to CSS Logical Properties (`margin-inline-start`, `padding-inline-end`).",
        ))

    # 4. Accessibility & Motion Hygiene
    m_out = OUTLINE_NONE_RE.search(text)
    if m_out and not FOCUS_VISIBLE_RE.search(text):
        findings.append(Finding(
            "A11Y-FOCUS-01", "P0", "accessibility", fstr, _line_of(text, m_out.start()),
            "Focus outline removed (`outline: none` / `outline-none`) with no `:focus-visible` replacement.",
            m_out.group(0),
            "Always provide a high-contrast `>= 3:1` `:focus-visible` ring for keyboard navigation.",
        ))

    if ext in {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"}:
        for m_img in IMG_TAG_RE.finditer(text):
            if not re.search(r"\balt\s*=", m_img.group(1), re.I):
                findings.append(Finding(
                    "A11Y-IMG-01", "P0", "accessibility", fstr, _line_of(text, m_img.start()),
                    "`<img>` tag missing `alt` attribute.",
                    m_img.group(0)[:80],
                    "Provide descriptive `alt` text, or `alt=\"\"` for purely decorative images.",
                ))
                break

        h_levels = [(int(m.group(1)), _line_of(text, m.start())) for m in HEADING_TAG_RE.finditer(text)]
        h1_count = sum(1 for lvl, _ in h_levels if lvl == 1)
        if h1_count > 1:
            findings.append(Finding(
                "A11Y-HEADING-01", "P1", "accessibility", fstr, h_levels[0][1],
                f"Multiple `<h1>` landmarks ({h1_count}) in a single template.",
                f"{h1_count} x <h1>",
                "Maintain a single primary `<h1>` per page/view.",
            ))
        for (prev_lvl, _), (curr_lvl, ln) in zip(h_levels, h_levels[1:]):
            if curr_lvl - prev_lvl > 1:
                findings.append(Finding(
                    "A11Y-HEADING-02", "P0", "accessibility", fstr, ln,
                    f"Skipped heading level (`<h{prev_lvl}>` -> `<h{curr_lvl}>`).",
                    f"h{prev_lvl} -> h{curr_lvl}",
                    "Preserve sequential heading structure; adjust visual size via CSS classes, not heading tags.",
                ))
                break

    m_anim = ANIMATION_RE.search(text)
    if m_anim and not REDUCED_MOTION_RE.search(text) and ext in {".css", ".scss", ".html"}:
        findings.append(Finding(
            "MOTION-REDUCE-01", "P1", "motion", fstr, _line_of(text, m_anim.start()),
            "Animations/transitions defined with no `prefers-reduced-motion` guard.",
            m_anim.group(0),
            "Add `@media (prefers-reduced-motion: reduce)` or `motion-reduce:` fallbacks.",
        ))

    m_thrash = LAYOUT_THRASH_RE.search(text)
    if m_thrash:
        findings.append(Finding(
            "MOTION-LAYOUT-01", "P2", "motion", fstr, _line_of(text, m_thrash.start()),
            "`transition: all` / `transition-all` animates layout properties unnecessarily.",
            m_thrash.group(0),
            "Explicitly transition compositor properties (`transform`, `opacity`) and `color`/`border-color`.",
        ))

    # 5. UI Microcopy Slop
    for label, pat in COPY_SLOP_PATTERNS:
        m_copy = pat.search(text)
        if m_copy:
            findings.append(Finding(
                "SLOP-COPY-01", "P1", "copy", fstr, _line_of(text, m_copy.start()),
                f"Hollow AI marketing copy detected ({label}).",
                m_copy.group(0),
                "Run visible copy through companion skill `anti-slop-editor` and replace with concrete user outcomes.",
            ))
            break

    return findings


def audit_code_path(target: Path) -> dict[str, Any]:
    files = [target] if target.is_file() else sorted(
        p for p in target.rglob("*")
        if p.is_file() and p.suffix.lower() in CODE_EXTENSIONS and "node_modules" not in p.parts
    )
    all_findings: list[Finding] = []
    for f in files:
        all_findings.extend(audit_code_file(f))

    slop_families = sorted({
        f.family for f in all_findings
        if f.rule_id.startswith("SLOP-") and f.severity in {"P0", "P1", "P2"}
    })
    counts = {sev: sum(1 for f in all_findings if f.severity == sev) for sev in ("P0", "P1", "P2", "P3")}

    if counts["P0"] > 0 or len(slop_families) >= 3 or counts["P1"] >= 3:
        verdict = "FAIL"
    elif counts["P1"] > 0 or len(slop_families) >= 2:
        verdict = "WARN"
    else:
        verdict = "PASS"

    return {
        "target": str(target),
        "files_scanned": len(files),
        "verdict": verdict,
        "severity_counts": counts,
        "slop_signal_families": slop_families,
        "multi_family_slop_risk": len(slop_families) >= 2,
        "findings": [asdict(f) for f in all_findings],
    }


# ---------------------------------------------------------------------------
# Subcommand 2: audit-tokens (W3C DTCG 2025.10 Validator)
# ---------------------------------------------------------------------------

ALIAS_RE = re.compile(r"^\{([a-zA-Z0-9_.-]+)\}$")


def _flatten_dtcg(node: Any, prefix: tuple[str, ...] = (), inherited_type: str | None = None) -> dict[str, dict[str, Any]]:
    tokens: dict[str, dict[str, Any]] = {}
    if not isinstance(node, dict):
        return tokens
    cur_type = node.get("$type", inherited_type)
    if "$value" in node:
        tokens[".".join(prefix)] = {
            "value": node["$value"],
            "type": cur_type,
            "description": node.get("$description", ""),
            "deprecated": "$deprecated" in node,
        }
        return tokens
    for k, v in node.items():
        if k.startswith("$"):
            continue
        tokens.update(_flatten_dtcg(v, prefix + (k,), cur_type))
    return tokens


def _resolve_alias(name: str, tokens: dict[str, dict[str, Any]], trail: list[str] | None = None) -> tuple[Any, str | None]:
    trail = trail or []
    if name in trail:
        return None, f"Circular alias chain: {' -> '.join(trail + [name])}"
    if name not in tokens:
        return None, f"Unresolved alias target: {name}"
    val = tokens[name]["value"]
    if isinstance(val, str):
        m = ALIAS_RE.match(val.strip())
        if m:
            return _resolve_alias(m.group(1), tokens, trail + [name])
    return val, None


def _extract_color_spec(val: Any) -> str | None:
    if isinstance(val, str):
        return val
    if isinstance(val, dict):
        if "hex" in val and isinstance(val["hex"], str):
            return val["hex"]
        if val.get("colorSpace") == "oklch" and isinstance(val.get("components"), list) and len(val["components"]) == 3:
            L, C, H = val["components"]
            return f"oklch({L} {C} {H})"
    return None


def audit_tokens_file(path: Path) -> dict[str, Any]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    tokens = _flatten_dtcg(raw)
    findings: list[Finding] = []
    fstr = str(path)

    if not tokens:
        findings.append(Finding(
            "DTCG-EMPTY-01", "P0", "tokens", fstr, 1,
            "No DTCG tokens containing `$value` were found.",
            "", "Author tokens with W3C DTCG 2025.10 `$value` and `$type` properties.",
        ))

    top_groups = {k.split(".")[0] for k in tokens}
    has_three_tier = {"primitive", "semantic"}.issubset(top_groups)
    if not has_three_tier:
        findings.append(Finding(
            "DTCG-TIER-01", "P1", "tokens", fstr, 1,
            f"Missing 3-tier Primitive/Semantic separation (top-level groups: {sorted(top_groups)}).",
            str(sorted(top_groups)),
            "Separate raw `primitive.*` options from `semantic.*` intent tokens and optional `component.*` overrides.",
        ))

    resolved_colors: dict[str, str] = {}
    for name, meta in tokens.items():
        val = meta["value"]
        ttype = meta["type"]
        if not ttype:
            findings.append(Finding(
                "DTCG-TYPE-01", "P1", "tokens", fstr, 1,
                f"Token `{name}` has no `$type` (neither local nor inherited from parent group).",
                name, "Declare `$type` on the token or its parent group.",
            ))

        is_alias = isinstance(val, str) and bool(ALIAS_RE.match(val.strip()))
        if is_alias:
            resolved, err = _resolve_alias(name, tokens)
            if err:
                findings.append(Finding(
                    "DTCG-ALIAS-01", "P0", "tokens", fstr, 1,
                    f"Broken alias in `{name}`: {err}",
                    str(val), "Fix alias path or eliminate circular reference.",
                ))
                continue
        else:
            resolved = val

        # Check semantic & component layering discipline
        if name.startswith("semantic.") and ttype == "color" and not is_alias:
            findings.append(Finding(
                "DTCG-TIER-02", "P2", "tokens", fstr, 1,
                f"Semantic color token `{name}` hardcodes a raw value instead of aliasing a primitive token.",
                str(val)[:60], "Alias to `{primitive.color.*}` so theme remapping stays clean.",
            ))
        if name.startswith("component.") and ttype == "color":
            if not is_alias or not str(val).startswith("{semantic."):
                findings.append(Finding(
                    "DTCG-TIER-03", "P1", "tokens", fstr, 1,
                    f"Component color token `{name}` bypasses semantic layer (`{val}`).",
                    str(val)[:60], "Reference `{semantic.color.*}` instead of raw values or primitives.",
                ))

        # Check color space hygiene
        if ttype == "color":
            spec = _extract_color_spec(resolved)
            if spec:
                try:
                    parse_color(spec)
                    resolved_colors[name] = spec
                except ValueError as exc:
                    findings.append(Finding(
                        "DTCG-COLOR-01", "P0", "tokens", fstr, 1,
                        f"Invalid color value in `{name}`: {exc}",
                        spec, "Use valid DTCG 2025.10 color object (`oklch`/`srgb`) or #RRGGBB.",
                    ))
            if isinstance(resolved, str) and resolved.lower().startswith("hsl"):
                findings.append(Finding(
                    "DTCG-COLOR-02", "P2", "tokens", fstr, 1,
                    f"Token `{name}` uses perceptually non-uniform HSL.",
                    resolved, "Prefer OKLCH (`colorSpace: 'oklch'`) for predictable contrast ladders.",
                ))

        # Check spacing 4px grid harmony
        if ttype == "dimension" and ("space" in name or "spacing" in name) and isinstance(resolved, dict):
            num = resolved.get("value")
            unit = resolved.get("unit")
            if unit == "px" and isinstance(num, (int, float)) and num != 0 and num % 4 != 0:
                findings.append(Finding(
                    "DTCG-SPACE-01", "P2", "tokens", fstr, 1,
                    f"Spacing token `{name}` ({num}px) is off the 4px spatial grid.",
                    f"{num}px", "Snap spacing primitives to multiples of 4px (or 2px micro-step).",
                ))

    # Automatic semantic contrast sanity checks
    contrast_checks: list[dict[str, Any]] = []
    canvas_key = next((k for k in resolved_colors if k.endswith("surface-canvas") or k.endswith("surface.canvas")), None)
    if canvas_key:
        for k, fg_spec in resolved_colors.items():
            if any(tag in k for tag in ("ink-primary", "ink.primary", "ink-muted", "ink.muted", "accent-primary", "accent.primary")):
                res = evaluate_contrast(fg_spec, resolved_colors[canvas_key])
                contrast_checks.append({"pair": f"{k} on {canvas_key}", **res})
                if not res["wcag_2_2"]["pass_aa"]:
                    findings.append(Finding(
                        "DTCG-CONTRAST-01", "P0", "accessibility", fstr, 1,
                        f"Semantic contrast failure: `{k}` on `{canvas_key}` is {res['wcag_2_2']['ratio']}:1 (< 4.5:1 WCAG AA).",
                        f"{res['foreground']['hex']} on {res['background']['hex']}",
                        "Adjust OKLCH lightness L until WCAG >= 4.5:1 and APCA |Lc| >= 60-75.",
                    ))

    counts = {sev: sum(1 for f in findings if f.severity == sev) for sev in ("P0", "P1", "P2", "P3")}
    verdict = "FAIL" if counts["P0"] > 0 else ("WARN" if counts["P1"] > 0 else "PASS")
    return {
        "file": fstr,
        "token_count": len(tokens),
        "verdict": verdict,
        "severity_counts": counts,
        "semantic_contrast_checks": contrast_checks,
        "findings": [asdict(f) for f in findings],
    }


# ---------------------------------------------------------------------------
# Subcommand 4: audit-brief (DESIGN.md Completeness & Anti-Slop Commitment)
# ---------------------------------------------------------------------------

REQUIRED_BRIEF_TOPICS: list[tuple[str, re.Pattern[str]]] = [
    ("Domain & Viewing Context", re.compile(r"(?:domain|discipline|viewing context|audience|도메인|대상)", re.I)),
    ("Visual Thesis", re.compile(r"(?:visual thesis|material\s*&\s*tone|aesthetic|시각적\s*테제|디자인\s*방향)", re.I)),
    ("Anti-Slop Banlist", re.compile(r"(?:anti-slop|banlist|prohibition|금지\s*목록|안티\s*슬롭)", re.I)),
    ("Color Palette & Contrast", re.compile(r"(?:color|oklch|wcag|apca|팔레트|명암비)", re.I)),
    ("Typography & Script", re.compile(r"(?:typography|font|type scale|타이포그래피|서체)", re.I)),
    ("Layout Geometry & Spacing", re.compile(r"(?:layout|grid|spacing|measure|그리드|레이아웃)", re.I)),
    ("Accessibility & Motion", re.compile(r"(?:accessibility|focus-visible|reduced-motion|접근성|모션)", re.I)),
    ("Voice & Microcopy", re.compile(r"(?:voice|microcopy|anti-slop-editor|카피|문구)", re.I)),
]

GENERIC_THESIS_ADJECTIVES_RE = re.compile(
    r"\b(?:sleek and modern|clean and modern|stunning|cutting-edge|world-class|next-gen|seamless experience)\b",
    re.I,
)
UNFILLED_PLACEHOLDER_RE = re.compile(r"`<[^>]{4,120}>`")


def audit_brief_file(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="replace")
    findings: list[Finding] = []
    fstr = str(path)

    missing_topics: list[str] = []
    for label, pat in REQUIRED_BRIEF_TOPICS:
        if not pat.search(text):
            missing_topics.append(label)
            findings.append(Finding(
                "BRIEF-SECTION-01", "P1", "brief", fstr, 1,
                f"Missing required DESIGN.md contract topic: {label}.",
                label, f"Add a concrete `{label}` section before generating artifacts.",
            ))

    placeholders = UNFILLED_PLACEHOLDER_RE.findall(text)
    if placeholders:
        findings.append(Finding(
            "BRIEF-PLACEHOLDER-01", "P1", "brief", fstr, 1,
            f"Found {len(placeholders)} unfilled template placeholders.",
            placeholders[0][:80],
            "Replace every `<...>` template placeholder with concrete project decisions.",
        ))

    m_adj = GENERIC_THESIS_ADJECTIVES_RE.search(text)
    if m_adj:
        findings.append(Finding(
            "BRIEF-VAGUE-01", "P2", "brief", fstr, _line_of(text, m_adj.start()),
            f"Generic filler adjective phrase in design brief: `{m_adj.group(0)}`.",
            m_adj.group(0),
            "Replace vague adjectives with falsifiable material, grid, typography, and contrast commitments.",
        ))

    counts = {sev: sum(1 for f in findings if f.severity == sev) for sev in ("P0", "P1", "P2", "P3")}
    verdict = "FAIL" if counts["P0"] > 0 or len(missing_topics) >= 3 else ("WARN" if counts["P1"] > 0 else "PASS")
    return {
        "file": fstr,
        "verdict": verdict,
        "severity_counts": counts,
        "missing_topics": missing_topics,
        "unfilled_placeholders": len(placeholders),
        "findings": [asdict(f) for f in findings],
    }


# ---------------------------------------------------------------------------
# Output Formatting & CLI
# ---------------------------------------------------------------------------


def format_markdown(result: dict[str, Any], command: str) -> str:
    lines: list[str] = [f"## Design Auditor Report (`{command}`)"]
    if command == "check-contrast":
        fg = result["foreground"]
        bg = result["background"]
        w = result["wcag_2_2"]
        a = result["apca_w3"]
        lines.extend([
            f"- **Pair:** `{fg['hex']}` (`oklch{tuple(fg['oklch'])}`) on `{bg['hex']}` (`oklch{tuple(bg['oklch'])}`)",
            f"- **WCAG 2.2:** `{w['ratio']}:1` — AA ({w['required_aa']}:1): **{'PASS' if w['pass_aa'] else 'FAIL'}** | AAA: **{'PASS' if w['pass_aaa'] else 'FAIL'}** | UI Non-Text (3:1): **{'PASS' if w['pass_ui_non_text'] else 'FAIL'}**",
            f"- **APCA W3:** `Lc {a['lc']}` ({a['polarity']}) — Target `|Lc| >= {a['recommended_min_abs_lc']}`: **{'PASS' if a['pass_recommended'] else 'FAIL'}**",
        ])
        for warn in result.get("warnings", []):
            lines.append(f"- **Warning:** {warn}")
        return "\n".join(lines)

    lines.append(f"- **Verdict:** **{result['verdict']}** | Counts: `{result['severity_counts']}`")
    if "files_scanned" in result:
        lines.append(f"- **Files scanned:** `{result['files_scanned']}` | Slop signal families: `{result['slop_signal_families']}`")
    if "token_count" in result:
        lines.append(f"- **Tokens checked:** `{result['token_count']}`")

    findings = result.get("findings", [])
    if not findings:
        lines.append("\nNo issues detected.")
        return "\n".join(lines)

    lines.append("\n| Severity | Rule | Location | Diagnosis | Fix |")
    lines.append("|---|---|---|---|---|")
    for f in findings:
        loc = f"{Path(f['file']).name}:L{f['line']}"
        lines.append(f"| `{f['severity']}` | `{f['rule_id']}` | `{loc}` | {f['message']} | {f['fix']} |")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Deterministic Design System & Anti-AI-Slop Auditor")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_code = sub.add_parser("audit-code", help="Audit frontend/UI code for AI slop, token bypass & a11y")
    p_code.add_argument("path", type=Path)
    p_code.add_argument("--format", choices=["markdown", "json"], default="markdown")

    p_tok = sub.add_parser("audit-tokens", help="Validate W3C DTCG 2025.10 design tokens JSON")
    p_tok.add_argument("path", type=Path)
    p_tok.add_argument("--format", choices=["markdown", "json"], default="markdown")

    p_con = sub.add_parser("check-contrast", help="Compute WCAG 2.2, APCA W3 Lc & OKLCH")
    p_con.add_argument("fg", help="Foreground color (#RRGGBB, rgb(), or oklch())")
    p_con.add_argument("bg", help="Background color (#RRGGBB, rgb(), or oklch())")
    p_con.add_argument("--size", type=float, default=16.0, help="Font size in px")
    p_con.add_argument("--weight", type=int, default=400, help="Font weight (100..900)")
    p_con.add_argument("--format", choices=["markdown", "json"], default="markdown")

    p_brief = sub.add_parser("audit-brief", help="Audit DESIGN.md contract completeness")
    p_brief.add_argument("path", type=Path)
    p_brief.add_argument("--format", choices=["markdown", "json"], default="markdown")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "audit-code":
        res = audit_code_path(args.path)
        exit_code = 1 if res["verdict"] == "FAIL" else 0
    elif args.cmd == "audit-tokens":
        res = audit_tokens_file(args.path)
        exit_code = 1 if res["verdict"] == "FAIL" else 0
    elif args.cmd == "check-contrast":
        res = evaluate_contrast(args.fg, args.bg, size_px=args.size, weight=args.weight)
        exit_code = 0 if (res["wcag_2_2"]["pass_aa"] and res["apca_w3"]["pass_recommended"]) else 1
    elif args.cmd == "audit-brief":
        res = audit_brief_file(args.path)
        exit_code = 1 if res["verdict"] == "FAIL" else 0
    else:
        return 2

    if args.format == "json":
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(res, args.cmd))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
