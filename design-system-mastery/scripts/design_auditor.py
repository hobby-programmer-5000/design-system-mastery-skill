#!/usr/bin/env python3
"""Deterministic Design System, Color/CVD, W3C DTCG 2025.10, A11y & Anti-AI-Slop Auditor.

100% open-source, standalone, zero third-party dependencies (Python 3.10+ stdlib only).

Subcommands:
  audit-code      Scan HTML/CSS/JS/TS/JSX/TSX/Vue/Svelte for WebAIM Top-6 a11y, WCAG 2.2,
                  AI slop, token drift, CJK/RTL craft, and comment-safe hygiene.
  audit-tokens    Validate W3C DTCG 2025.10 JSON tokens (Format, Color, $root, composites,
                  aliases, cycles, 3-tier hygiene, light/dark contrast) + optional --export-css.
  audit-resolver  Validate W3C DTCG 2025.10 Resolver Module manifests (sets/modifiers/order).
  check-contrast  Compute normative WCAG 2.2 ratio, advisory APCA W3 Lc, and CSS Color 4 OKLCH.
  check-palette   Verify palette CVD distinguishability (Machado 2009) & uniformity (Crameri 2020).
  audit-copy      Standalone EN/KO/JA/ZH microcopy anti-slop scan preserving calibrated uncertainty.
  audit-brief     Verify DESIGN.md contract completeness, ban generic adjectives & private paths.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from functools import lru_cache
import json
import math
import os
from pathlib import Path
import re
import sys
from typing import Any

# Ensure UTF-8 stdout on Windows terminals
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CODE_EXTENSIONS = {".html", ".htm", ".css", ".scss", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte"}

DTCG_COLOR_SPACES = {
    "srgb", "srgb-linear", "hsl", "hwb", "lab", "lch", "oklab", "oklch",
    "display-p3", "a98-rgb", "prophoto-rgb", "rec2020", "xyz-d65", "xyz-d50",
}

# ---------------------------------------------------------------------------
# Color Math: CSS Color 4 (sRGB, HSL, OKLab, OKLCH, Display P3) + Gamut Map
#             + Normative WCAG 2.2 + Advisory APCA W3 + Machado 2009 CVD
# ---------------------------------------------------------------------------


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


def _cbrt(x: float) -> float:
    return math.copysign(abs(x) ** (1.0 / 3.0), x)


def _linear_srgb_to_oklab(lr: float, lg: float, lb: float) -> tuple[float, float, float]:
    l_ = 0.4122214708 * lr + 0.5363325363 * lg + 0.0514459929 * lb
    m_ = 0.2119034982 * lr + 0.6806995451 * lg + 0.1073969566 * lb
    s_ = 0.0883024619 * lr + 0.2817188376 * lg + 0.6299787005 * lb
    l_c, m_c, s_c = _cbrt(l_), _cbrt(m_), _cbrt(s_)
    L = 0.2104542553 * l_c + 0.7936177850 * m_c - 0.0040720468 * s_c
    a = 1.9779984951 * l_c - 2.4285922050 * m_c + 0.4505937099 * s_c
    b_ok = 0.0259040371 * l_c + 0.7827717662 * m_c - 0.8086757660 * s_c
    return (L, a, b_ok)


def _oklab_to_linear_srgb(L: float, a: float, b_ok: float) -> tuple[float, float, float]:
    l_c = L + 0.3963377774 * a + 0.2158037573 * b_ok
    m_c = L - 0.1055613458 * a - 0.0638541728 * b_ok
    s_c = L - 0.0894841775 * a - 1.2914855480 * b_ok
    l_, m_, s_ = l_c**3, m_c**3, s_c**3
    lr = +4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_
    lg = -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_
    lb = -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_
    return (lr, lg, lb)


def _in_srgb_gamut(lr: float, lg: float, lb: float, eps: float = 1e-4) -> bool:
    return (-eps <= lr <= 1.0 + eps) and (-eps <= lg <= 1.0 + eps) and (-eps <= lb <= 1.0 + eps)


def srgb_to_oklab(r: float, g: float, b: float) -> tuple[float, float, float]:
    """Convert normalized sRGB (0..1) to OKLab (L, a, b)."""
    return _linear_srgb_to_oklab(_srgb_to_linear(r), _srgb_to_linear(g), _srgb_to_linear(b))


def srgb_to_oklch(r: float, g: float, b: float) -> tuple[float, float, float]:
    """Convert normalized sRGB (0..1) to OKLCH (L 0..1, C >= 0, H 0..360)."""
    L, a, b_ok = srgb_to_oklab(r, g, b)
    C = math.hypot(a, b_ok)
    H = (math.degrees(math.atan2(b_ok, a)) + 360.0) % 360.0 if C > 1e-6 else 0.0
    return (round(L, 4), round(C, 4), round(H, 2))


def map_oklch_to_srgb_gamut(L: float, C: float, H: float) -> tuple[float, float, float, bool]:
    """CSS Color 4 §14 hue-preserving OKLCH chroma-reduction gamut mapping into sRGB."""
    if L <= 0.0:
        return (0.0, 0.0, 0.0, C <= 1e-4)
    if L >= 1.0:
        return (1.0, 1.0, 1.0, C <= 1e-4)
    h_rad = math.radians(H)
    cos_h, sin_h = math.cos(h_rad), math.sin(h_rad)
    lr, lg, lb = _oklab_to_linear_srgb(L, C * cos_h, C * sin_h)
    if _in_srgb_gamut(lr, lg, lb):
        return (_linear_to_srgb(lr), _linear_to_srgb(lg), _linear_to_srgb(lb), True)
    lo, hi = 0.0, C
    for _ in range(28):
        mid = (lo + hi) * 0.5
        mlr, mlg, mlb = _oklab_to_linear_srgb(L, mid * cos_h, mid * sin_h)
        if _in_srgb_gamut(mlr, mlg, mlb, eps=1e-6):
            lo = mid
        else:
            hi = mid
    lr, lg, lb = _oklab_to_linear_srgb(L, lo * cos_h, lo * sin_h)
    return (_linear_to_srgb(lr), _linear_to_srgb(lg), _linear_to_srgb(lb), False)


def oklch_to_srgb(L: float, C: float, H: float) -> tuple[float, float, float, bool]:
    """Convert OKLCH to normalized sRGB (0..1) via CSS Color 4 chroma-reduction gamut map."""
    return map_oklch_to_srgb_gamut(L, C, H)


def oklab_to_srgb(L: float, a: float, b_ok: float) -> tuple[float, float, float, bool]:
    """Convert OKLab to normalized sRGB (0..1) plus in_gamut boolean."""
    C = math.hypot(a, b_ok)
    H = (math.degrees(math.atan2(b_ok, a)) + 360.0) % 360.0 if C > 1e-6 else 0.0
    return map_oklch_to_srgb_gamut(L, C, H)


def display_p3_to_srgb(pr: float, pg: float, pb: float) -> tuple[float, float, float, bool]:
    """Convert Display P3 (0..1) to sRGB via linear Display P3 -> linear sRGB + OKLCH gamut map."""
    lr_p3, lg_p3, lb_p3 = _srgb_to_linear(pr), _srgb_to_linear(pg), _srgb_to_linear(pb)
    # Exact W3C CSS Color 4 Display P3 linear -> sRGB linear (D65) matrix
    lr = +1.2249401763 * lr_p3 - 0.2249401763 * lg_p3 + 0.0000000000 * lb_p3
    lg = -0.0420569547 * lr_p3 + 1.0420569547 * lg_p3 + 0.0000000000 * lb_p3
    lb = -0.0196375546 * lr_p3 - 0.0786360456 * lg_p3 + 1.0982736002 * lb_p3
    if _in_srgb_gamut(lr, lg, lb):
        return (_linear_to_srgb(lr), _linear_to_srgb(lg), _linear_to_srgb(lb), True)
    L, a, b_ok = _linear_srgb_to_oklab(lr, lg, lb)
    C = math.hypot(a, b_ok)
    H = (math.degrees(math.atan2(b_ok, a)) + 360.0) % 360.0 if C > 1e-6 else 0.0
    r, g, b, _ = map_oklch_to_srgb_gamut(L, C, H)
    return (r, g, b, False)


def hsl_to_srgb(h: float, s: float, l_val: float) -> tuple[float, float, float]:
    """Convert HSL (h in deg, s & l in 0..1) to normalized sRGB (0..1)."""
    h = h % 360.0
    c = (1.0 - abs(2.0 * l_val - 1.0)) * s
    x = c * (1.0 - abs((h / 60.0) % 2.0 - 1.0))
    m = l_val - c / 2.0
    if h < 60.0:
        r1, g1, b1 = c, x, 0.0
    elif h < 120.0:
        r1, g1, b1 = x, c, 0.0
    elif h < 180.0:
        r1, g1, b1 = 0.0, c, x
    elif h < 240.0:
        r1, g1, b1 = 0.0, x, c
    elif h < 300.0:
        r1, g1, b1 = x, 0.0, c
    else:
        r1, g1, b1 = c, 0.0, x
    return (r1 + m, g1 + m, b1 + m)


def _parse_hue(val: str, unit: str) -> float:
    x = float(val)
    u = unit.lower()
    if u == "rad":
        return math.degrees(x)
    if u == "turn":
        return x * 360.0
    if u == "grad":
        return x * 0.9
    return x


HEX_PARSE_RE = re.compile(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})")
RGB_PARSE_RE = re.compile(
    r"rgba?\(\s*([0-9.]+%?)\s*[,\s]\s*([0-9.]+%?)\s*[,\s]\s*([0-9.]+%?)(?:\s*[,/]\s*[0-9.]+%?)?\s*\)",
    re.I,
)
HSL_PARSE_RE = re.compile(
    r"hsla?\(\s*(-?[0-9.]+)(deg|rad|turn|grad)?\s*[,\s]\s*([0-9.]+)%\s*[,\s]\s*([0-9.]+)%(?:\s*[,/]\s*[0-9.]+%?)?\s*\)",
    re.I,
)
OKLCH_PARSE_RE = re.compile(
    r"oklch\(\s*([0-9.]+)(%?)\s+([0-9.]+)\s+(-?[0-9.]+|none)(deg|rad|turn|grad)?(?:\s*/\s*[0-9.]+%?)?\s*\)",
    re.I,
)
OKLAB_PARSE_RE = re.compile(
    r"oklab\(\s*([0-9.]+)(%?)\s+(-?[0-9.]+)\s+(-?[0-9.]+)(?:\s*/\s*[0-9.]+%?)?\s*\)",
    re.I,
)
P3_PARSE_RE = re.compile(
    r"color\(\s*display-p3\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)(?:\s*/\s*[0-9.]+%?)?\s*\)",
    re.I,
)


@lru_cache(maxsize=4096)
def parse_color(spec: str) -> tuple[float, float, float, bool]:
    """Parse CSS Color 4 string (#RGB/#RGBA/#RRGGBB/#RRGGBBAA, rgb/rgba, hsl/hsla, oklab, oklch, display-p3)."""
    s = spec.strip()
    if s.startswith("#"):
        m_hex = HEX_PARSE_RE.fullmatch(s)
        if m_hex:
            h = m_hex.group(1)
            if len(h) in (3, 4):
                h = "".join(ch * 2 for ch in h)
            return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, True)

    low_head = s[:6].lower()
    if low_head.startswith("oklch"):
        m_oklch = OKLCH_PARSE_RE.fullmatch(s)
        if m_oklch:
            L = float(m_oklch.group(1))
            if m_oklch.group(2) == "%":
                L /= 100.0
            C = float(m_oklch.group(3))
            H = 0.0 if m_oklch.group(4).lower() == "none" else _parse_hue(m_oklch.group(4), m_oklch.group(5) or "deg")
            return oklch_to_srgb(L, C, H)

    if low_head.startswith("rgb"):
        m_rgb = RGB_PARSE_RE.fullmatch(s)
        if m_rgb:
            out: list[float] = []
            for raw in m_rgb.groups():
                if raw.endswith("%"):
                    v = float(raw[:-1]) / 100.0
                    if v < 0.0 or v > 1.0:
                        raise ValueError(f"RGB percentage out of 0..100% range: {spec}")
                    out.append(v)
                else:
                    v = float(raw)
                    if v < 0.0 or v > 255.0:
                        raise ValueError(f"RGB channel out of 0..255 range: {spec}")
                    out.append(v / 255.0)
            return (out[0], out[1], out[2], True)

    if low_head.startswith("hsl"):
        m_hsl = HSL_PARSE_RE.fullmatch(s)
        if m_hsl:
            h = _parse_hue(m_hsl.group(1), m_hsl.group(2) or "deg")
            sat = float(m_hsl.group(3)) / 100.0
            lig = float(m_hsl.group(4)) / 100.0
            if not (0.0 <= sat <= 1.0 and 0.0 <= lig <= 1.0):
                raise ValueError(f"HSL saturation/lightness out of 0..100% range: {spec}")
            r, g, b = hsl_to_srgb(h, sat, lig)
            return (r, g, b, True)

    if low_head.startswith("oklab"):
        m_oklab = OKLAB_PARSE_RE.fullmatch(s)
        if m_oklab:
            L = float(m_oklab.group(1))
            if m_oklab.group(2) == "%":
                L /= 100.0
            return oklab_to_srgb(L, float(m_oklab.group(3)), float(m_oklab.group(4)))

    if low_head.startswith("color"):
        m_p3 = P3_PARSE_RE.fullmatch(s)
        if m_p3:
            vals = [float(v) for v in m_p3.groups()]
            if any(v < 0.0 or v > 1.0 for v in vals):
                raise ValueError(f"Display P3 channel out of 0..1 range: {spec}")
            return display_p3_to_srgb(vals[0], vals[1], vals[2])

    raise ValueError(
        f"Unsupported color syntax: {spec!r}. Use #RRGGBB, rgb(), hsl(), oklab(), oklch(), or color(display-p3 ...)."
    )


def rgb_to_hex(r: float, g: float, b: float) -> str:
    return "#{:02X}{:02X}{:02X}".format(
        int(round(max(0.0, min(1.0, r)) * 255)),
        int(round(max(0.0, min(1.0, g)) * 255)),
        int(round(max(0.0, min(1.0, b)) * 255)),
    )


def wcag_contrast_ratio(fg: tuple[float, float, float], bg: tuple[float, float, float]) -> float:
    """Exact WCAG 2.2 relative luminance contrast ratio (sRGB threshold 0.04045)."""
    def rel_lum(rgb: tuple[float, float, float]) -> float:
        r, g, b = (_srgb_to_linear(c) for c in rgb)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    l1, l2 = rel_lum(fg), rel_lum(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def apca_contrast_lc(fg: tuple[float, float, float], bg: tuple[float, float, float]) -> float:
    """Informative/advisory APCA W3 0.0.98G-4g Lightness Contrast (Lc). Positive = dark on light.

    Non-normative diagnostic only (WCAG 3.0 Working Draft has not finalized a contrast method).
    """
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
        warnings.append("Foreground color exceeded sRGB gamut; mapped via CSS Color 4 OKLCH chroma reduction.")
    if not bg_in_gamut:
        warnings.append("Background color exceeded sRGB gamut; mapped via CSS Color 4 OKLCH chroma reduction.")
    if {fg_hex, bg_hex} == {"#000000", "#FFFFFF"}:
        warnings.append("Pure #000000/#FFFFFF pair can cause OLED halation; prefer tinted off-black/off-white.")
    if ratio >= wcag_aa_req and abs_lc < apca_req:
        warnings.append(
            f"Passes normative WCAG 2.2 AA ({ratio:.2f}:1) but advisory APCA |Lc|={abs_lc:.1f} < {apca_req:.0f}."
        )

    return {
        "foreground": {"input": fg_spec, "hex": fg_hex, "oklch": srgb_to_oklch(*fg_rgb), "in_srgb_gamut": fg_in_gamut},
        "background": {"input": bg_spec, "hex": bg_hex, "oklch": srgb_to_oklch(*bg_rgb), "in_srgb_gamut": bg_in_gamut},
        "typography_context": {"size_px": size_px, "weight": weight, "wcag_large_text": is_large},
        "wcag_2_2": {
            "normative_status": "W3C Recommendation (normative)",
            "ratio": round(ratio, 2),
            "pass_aa": ratio >= wcag_aa_req,
            "pass_aaa": ratio >= wcag_aaa_req,
            "pass_ui_non_text": ratio >= 3.0,
            "required_aa": wcag_aa_req,
        },
        "apca_w3": {
            "normative_status": "Advisory / non-normative (WCAG 3.0 Working Draft exploratory)",
            "lc": round(lc, 1),
            "abs_lc": round(abs_lc, 1),
            "polarity": "dark-on-light" if lc >= 0 else "light-on-dark",
            "recommended_min_abs_lc": apca_req,
            "pass_recommended": abs_lc >= apca_req,
        },
        "warnings": warnings,
    }


# Machado, Oliveira, & Fernandes (2009) IEEE TVCG 15(6):1291-1298 severity=1.0 linear RGB matrices
MACHADO_CVD_MATRICES: dict[str, tuple[tuple[float, float, float], ...]] = {
    "protanopia": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "deuteranopia": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
    "tritanopia": (
        (1.255528, -0.076749, -0.178779),
        (-0.078411, 0.930809, 0.147602),
        (0.004733, 0.691367, 0.303900),
    ),
}


def simulate_cvd_srgb(rgb: tuple[float, float, float], deficiency: str) -> tuple[float, float, float]:
    """Simulate full dichromacy (protanopia/deuteranopia/tritanopia) per Machado et al. (2009)."""
    if deficiency not in MACHADO_CVD_MATRICES:
        raise ValueError(f"Unknown CVD mode: {deficiency}")
    lr, lg, lb = _srgb_to_linear(rgb[0]), _srgb_to_linear(rgb[1]), _srgb_to_linear(rgb[2])
    m = MACHADO_CVD_MATRICES[deficiency]
    sr = m[0][0] * lr + m[0][1] * lg + m[0][2] * lb
    sg = m[1][0] * lr + m[1][1] * lg + m[1][2] * lb
    sb = m[2][0] * lr + m[2][1] * lg + m[2][2] * lb
    return (_linear_to_srgb(sr), _linear_to_srgb(sg), _linear_to_srgb(sb))


def oklab_delta_e(rgb1: tuple[float, float, float], rgb2: tuple[float, float, float]) -> float:
    """Euclidean perceptual distance in OKLab (Crameri et al. 2020 perceptual uniformity metric)."""
    l1, a1, b1 = srgb_to_oklab(*rgb1)
    l2, a2, b2 = srgb_to_oklab(*rgb2)
    return math.sqrt((l1 - l2) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2)


def evaluate_palette(colors: list[str], mode: str = "categorical") -> dict[str, Any]:
    """Audit a categorical or sequential color palette for CVD safety & perceptual uniformity."""
    if len(colors) < 2:
        raise ValueError("check-palette requires at least 2 colors.")

    parsed: list[tuple[str, tuple[float, float, float], str, tuple[float, float, float]]] = []
    for c in colors:
        r, g, b, _ = parse_color(c)
        rgb = (r, g, b)
        parsed.append((c, rgb, rgb_to_hex(*rgb), srgb_to_oklch(*rgb)))

    modes = ("normal", "protanopia", "deuteranopia", "tritanopia")
    vision_reports: dict[str, dict[str, Any]] = {}
    issues: list[str] = []
    worst_fail = False
    worst_warn = False

    for vmode in modes:
        sim_rgbs = [p[1] if vmode == "normal" else simulate_cvd_srgb(p[1], vmode) for p in parsed]
        min_de = float("inf")
        weakest_pair: tuple[str, str] = ("", "")
        pairs_to_check = (
            [(i, i + 1) for i in range(len(sim_rgbs) - 1)]
            if mode == "sequential"
            else [(i, j) for i in range(len(sim_rgbs)) for j in range(i + 1, len(sim_rgbs))]
        )
        for i, j in pairs_to_check:
            de = oklab_delta_e(sim_rgbs[i], sim_rgbs[j])
            if de < min_de:
                min_de = de
                weakest_pair = (parsed[i][2], parsed[j][2])
        min_de_round = round(min_de, 4)
        vision_reports[vmode] = {
            "min_oklab_delta_e": min_de_round,
            "weakest_pair": list(weakest_pair),
        }
        fail_thr = 0.05
        warn_thr = 0.08 if vmode == "normal" else 0.075
        if mode == "sequential":
            fail_thr = 0.03
            warn_thr = 0.05
        if min_de < fail_thr:
            worst_fail = True
            issues.append(
                f"{vmode}: color collision {weakest_pair[0]} vs {weakest_pair[1]} (OKLab ΔE={min_de_round} < {fail_thr})."
            )
        elif min_de < warn_thr:
            worst_warn = True
            issues.append(
                f"{vmode}: tight separation {weakest_pair[0]} vs {weakest_pair[1]} (OKLab ΔE={min_de_round} < {warn_thr})."
            )

    lightness_series = [p[3][0] for p in parsed]
    monotonic_lightness: bool | None = None
    if mode == "sequential":
        diffs = [lightness_series[i + 1] - lightness_series[i] for i in range(len(lightness_series) - 1)]
        monotonic_lightness = all(d > 0 for d in diffs) or all(d < 0 for d in diffs)
        if not monotonic_lightness:
            worst_fail = True
            issues.append(
                f"Sequential palette violates Crameri et al. (2020) lightness monotonicity: OKLCH L={lightness_series}."
            )

    verdict = "FAIL" if worst_fail else ("WARN" if worst_warn else "PASS")
    return {
        "mode": mode,
        "verdict": verdict,
        "colors": [{"input": p[0], "hex": p[2], "oklch": list(p[3])} for p in parsed],
        "monotonic_lightness": monotonic_lightness,
        "vision_checks": vision_reports,
        "issues": issues,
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


class AuditorInputError(Exception):
    """Malformed or missing audit input. Maps to exit code 2 with a structured message."""

    def __init__(self, code: str, message: str, *, input_value: str | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.input = input_value


def _read_json_input(path: Path) -> Any:
    """Read a UTF-8 (BOM-tolerant) JSON file, raising AuditorInputError instead of a traceback."""
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise AuditorInputError("INPUT-PATH-01", f"Input file not found: {path}", input_value=str(path)) from None
    except IsADirectoryError:
        raise AuditorInputError("INPUT-PATH-02", f"Expected a file but got a directory: {path}", input_value=str(path)) from None
    except PermissionError:
        raise AuditorInputError("INPUT-PATH-03", f"Permission denied: {path}", input_value=str(path)) from None
    except UnicodeDecodeError as exc:
        raise AuditorInputError(
            "INPUT-ENCODING-01",
            f"Input is not valid UTF-8: {path} ({exc.reason} at byte {exc.start})",
            input_value=str(path),
        ) from None
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise AuditorInputError(
            "INPUT-JSON-01",
            f"Invalid JSON in {path}: {exc.msg} (line {exc.lineno}, column {exc.colno})",
            input_value=str(path),
        ) from None


def _read_text_input(path: Path) -> str:
    """Read a UTF-8 text file, raising AuditorInputError instead of a traceback."""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        raise AuditorInputError("INPUT-PATH-01", f"Input file not found: {path}", input_value=str(path)) from None
    except IsADirectoryError:
        raise AuditorInputError("INPUT-PATH-02", f"Expected a file but got a directory: {path}", input_value=str(path)) from None
    except PermissionError:
        raise AuditorInputError("INPUT-PATH-03", f"Permission denied: {path}", input_value=str(path)) from None


# ---------------------------------------------------------------------------
# Subcommand 1: audit-code (WebAIM Top-6, WCAG 2.2, Anti-Slop, CJK/RTL)
# ---------------------------------------------------------------------------

INDIGO_CYAN_GRADIENT_RE = re.compile(
    r"(?:from-(?:indigo|violet|purple)-\d{2,3}[^\"'\n]{0,80}(?:to|via)-(?:purple|violet|indigo|cyan|blue|fuchsia|pink)-\d{2,3})"
    r"|(?:linear-gradient\([^)]{0,160}(?:#(?:6366f1|7c3aed|8b5cf6|a855f7|4f46e5)[^)]{0,80}#(?:06b6d4|3b82f6|ec4899|8b5cf6|a855f7)))",
    re.I,
)
GLASSMORPHISM_RE = re.compile(r"backdrop-blur(?:-[a-z0-9\[\]]+)?|backdrop-filter\s*:\s*blur\(", re.I)
AMBIENT_BLOB_RE = re.compile(r"blur-(?:2xl|3xl|\[[4-9]\dpx\]|\[1\d\dpx\])", re.I)
CARD_BLOAT_RE = re.compile(
    r"rounded-(?:2xl|3xl)[^\"'\n]{0,120}shadow-(?:lg|xl|2xl)|shadow-(?:lg|xl|2xl)[^\"'\n]{0,120}rounded-(?:2xl|3xl)",
    re.I,
)
OFFGRID_TW_RE = re.compile(r"\b(?:p|px|py|pt|pb|pl|pr|m|mx|my|mt|mb|ml|mr|gap)-(?:7|9|11|13|15|\[\d*(?:1|3|5|7|9)px\])\b", re.ASCII)
INTER_DEFAULT_RE = re.compile(
    r"font-family\s*:\s*['\"]?(?:Inter|Roboto|Space Grotesk)['\"]?\s*(?:,\s*(?:system-ui|-apple-system|sans-serif))+\s*;",
    re.I | re.ASCII,
)
GRADIENT_TEXT_RE = re.compile(
    r"(?:bg-clip-text[^\"'\n]{0,80}text-transparent|text-transparent[^\"'\n]{0,80}bg-clip-text|-webkit-background-clip\s*:\s*text)",
    re.I | re.ASCII,
)
UI_EMOJI_CHARS = "🚀✨⚡🔥💡🎯🌟💎🎉🙌🧠🤖"
UI_EMOJI_RE = re.compile(r"[🚀✨⚡🔥💡🎯🌟💎🎉🙌🧠🤖]")
HEX_COLOR_RE = re.compile(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?\b", re.ASCII)
CSS_VAR_RE = re.compile(r"var\(--[a-zA-Z0-9_-]+\)|--[a-zA-Z0-9_-]+\s*:", re.ASCII)
OUTLINE_NONE_RE = re.compile(r"outline\s*:\s*(?:none|0)\b|outline-none\b", re.I | re.ASCII)
FOCUS_VISIBLE_RE = re.compile(r":focus-visible|focus-visible:", re.I | re.ASCII)
IMG_TAG_RE = re.compile(r"<img\b([^>]*)/?>", re.I | re.ASCII)
HEADING_TAG_RE = re.compile(r"<h([1-6])\b", re.I | re.ASCII)
ANIMATION_RE = re.compile(r"@keyframes\b|\banimation(?:-name)?\s*:|\btransition\s*:|\banimate-(?:bounce|pulse|ping|spin)\b", re.I | re.ASCII)
REDUCED_MOTION_RE = re.compile(r"prefers-reduced-motion|motion-reduce:", re.I | re.ASCII)
LAYOUT_THRASH_RE = re.compile(r"transition\s*:\s*all\b|transition-all\b", re.I | re.ASCII)
HANGUL_RE = re.compile(r"[가-힣]{4,}")
KEEP_ALL_RE = re.compile(r"word-break\s*:\s*keep-all|break-keep", re.I | re.ASCII)
RTL_SCRIPT_RE = re.compile(r"[\u0600-\u06FF\u0590-\u05FF]{3,}")
ARABIC_SCRIPT_RE = re.compile(r"[\u0600-\u06FF]{3,}")
PHYSICAL_DIR_CSS_RE = re.compile(r"\b(?:margin|padding|border)-(?:left|right)\s*:", re.I | re.ASCII)
ARABIC_LETTER_SPACING_RE = re.compile(r"letter-spacing\s*:\s*(?:0?\.0*[1-9]\d*|[1-9]\d*(?:\.\d+)?)\s*(?:px|em|rem)", re.I | re.ASCII)
BARE_ZH_LANG_RE = re.compile(r"<html\b[^>]*\blang\s*=\s*['\"]zh['\"]", re.I | re.ASCII)
NUMERIC_UI_RE = re.compile(r"(?:<table\b|price|metric|kpi|counter|stat-value|\$\d)", re.I | re.ASCII)
TABULAR_NUMS_RE = re.compile(r"tabular-nums", re.I | re.ASCII)

# WebAIM Million 2026 Top-6 & WCAG 2.2 structural patterns
HTML_TAG_RE = re.compile(r"<html\b([^>]*)>", re.I | re.ASCII)
LANG_ATTR_RE = re.compile(r"\blang\s*=\s*['\"][^'\"]+['\"]", re.I | re.ASCII)
FORM_CONTROL_RE = re.compile(r"<(input|select|textarea)\b([^>]*)/?>", re.I | re.ASCII)
LABEL_FOR_RE = re.compile(r"<label\b[^>]*\bfor\s*=\s*['\"]([^'\"]+)['\"]", re.I | re.ASCII)
WRAPPED_LABEL_RE = re.compile(r"<label\b[^>]*>.*?</label>", re.I | re.S | re.ASCII)
ANCHOR_BLOCK_RE = re.compile(r"<a\b([^>]*)>(.*?)</a>", re.I | re.S | re.ASCII)
BUTTON_BLOCK_RE = re.compile(r"<button\b([^>]*)>(.*?)</button>", re.I | re.S | re.ASCII)
POSITIVE_TABINDEX_RE = re.compile(r"\btabindex\s*=\s*['\"]?\s*([1-9]\d*)\s*['\"]?", re.I | re.ASCII)
ZOOM_LOCK_RE = re.compile(
    r"<meta\b(?=[^>]*\bname\s*=\s*['\"]viewport['\"])[^>]*(?:user-scalable\s*=\s*(?:no|0)|maximum-scale\s*=\s*1(?:\.0)?\b)",
    re.I | re.ASCII,
)
INLINE_SVG_RE = re.compile(r"<svg\b([^>]*)>(.*?)</svg>", re.I | re.S | re.ASCII)

COPY_SLOP_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("EN AI slogan", re.compile(r"\b(?:supercharge your|unlock seamless|elevate your workflow|next-gen(?:eration)? platform|game-changing solution|seamlessly empower|all-in-one powerhouse|revolutionize your)\b", re.I | re.ASCII)),
    ("KO AI slogan", re.compile(r"(?:혁신적인\s*올인원|차세대\s*AI\s*솔루션|완벽한\s*시너지|워크플로우를\s*혁신|비즈니스를\s*한\s*단계\s*끌어올)")),
    ("JA AI slogan", re.compile(r"(?:次世代のシームレス|ワークフローを劇的に変革|オールインワンソリューション)")),
    ("ZH AI slogan", re.compile(r"(?:赋能行业|一站式智能解决方案|全面提升工作效率|重塑未来体验)")),
]
EN_SLOP_ANCHORS = ("supercharge", "seamless", "elevate", "next-gen", "game-changing", "powerhouse", "revolutionize")
KO_SLOP_ANCHORS = ("혁신적인", "차세대", "시너지", "워크플로우를", "비즈니스를")
JA_SLOP_ANCHORS = ("次世代", "ワークフロー", "オールインワン")
ZH_SLOP_ANCHORS = ("赋能", "一站式", "全面提升", "重塑未来")


HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)
NON_NL_RE = re.compile(r"[^\n]")
ARIA_NAME_ATTR_RE = re.compile(r"\b(?:aria-label|aria-labelledby|title)\s*=\s*['\"][^'\"]+['\"]", re.I)
TAG_STRIP_RE = re.compile(r"<[^>]+>")
IMG_ALT_NONEMPTY_RE = re.compile(r"<img\b[^>]*\balt\s*=\s*['\"][^'\"]+['\"]", re.I)
IMG_ALT_ANY_RE = re.compile(r"\balt\s*=", re.I)
SVG_NAME_RE = re.compile(r"<svg\b[^>]*\baria-label\s*=\s*['\"][^'\"]+['\"]|<title>[^<]+</title>", re.I)
SVG_HIDDEN_RE = re.compile(r"\baria-hidden\s*=\s*['\"]true['\"]", re.I)
SVG_TITLE_RE = re.compile(r"<title>[^<]+</title>", re.I)
SVG_ARIA_RE = re.compile(r"\b(?:aria-label|aria-labelledby)\s*=\s*['\"][^'\"]+['\"]", re.I)
INPUT_TYPE_RE = re.compile(r"\btype\s*=\s*['\"]?([a-zA-Z0-9_-]+)", re.I)
ID_ATTR_RE = re.compile(r"\bid\s*=\s*['\"]([^'\"]+)['\"]", re.I)
FENCE_CODE_RE = re.compile(r"```.*?```", re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")


def _blank_match(m: re.Match[str]) -> str:
    s = m.group(0)
    if "\n" not in s:
        return " " * len(s)
    return NON_NL_RE.sub(" ", s)


def _strip_comments_preserve_lines(text: str, ext: str) -> str:
    """Replace HTML/CSS comments with spaces while keeping newlines intact for accurate line numbers."""
    out = HTML_COMMENT_RE.sub(_blank_match, text) if "<!--" in text else text
    if "/*" in out and ext in {".css", ".scss", ".html", ".htm", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte"}:
        out = CSS_COMMENT_RE.sub(_blank_match, out)
    return out


def _line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def _has_accessible_name(attrs: str, inner: str) -> bool:
    if "<" not in inner:
        if inner.strip():
            return True
    else:
        if TAG_STRIP_RE.sub(" ", inner).strip():
            return True
        if IMG_ALT_NONEMPTY_RE.search(inner) or SVG_NAME_RE.search(inner):
            return True
    low_attrs = attrs.lower()
    if ("aria-" in low_attrs or "title" in low_attrs) and ARIA_NAME_ATTR_RE.search(attrs):
        return True
    return False


def audit_code_file(path: Path) -> list[Finding]:
    raw_text = path.read_text(encoding="utf-8", errors="replace")
    ext = path.suffix.lower()
    text = _strip_comments_preserve_lines(raw_text, ext)
    low = text.lower()
    is_ascii = text.isascii()
    findings: list[Finding] = []
    fstr = str(path)

    # 1. Color & Surface Slop
    if "from-" in low or "linear-gradient(" in low:
        m = INDIGO_CYAN_GRADIENT_RE.search(text)
        if m:
            findings.append(Finding(
                "SLOP-COLOR-01", "P1", "color_surface", fstr, _line_of(text, m.start()),
                "Indigo/purple-to-cyan/blue gradient cliché detected (primary LLM SaaS slop signature).",
                m.group(0)[:100],
                "Replace with domain-grounded OKLCH surface/accent tokens from DESIGN.md.",
            ))

    if "backdrop-" in low:
        glass_matches = list(GLASSMORPHISM_RE.finditer(text))
        if len(glass_matches) >= 3:
            findings.append(Finding(
                "SLOP-COLOR-02", "P2", "color_surface", fstr, _line_of(text, glass_matches[0].start()),
                f"Heavy glassmorphism overuse ({len(glass_matches)} backdrop-blur instances).",
                glass_matches[0].group(0),
                "Use stepped solid surfaces and 1px hairline borders; reserve blur for intentional overlays.",
            ))

    if "#" in text:
        hex_matches = HEX_COLOR_RE.findall(text)
        hexes = {h.lower() for h in hex_matches}
        has_pure_black = "#000" in hexes or "#000000" in hexes
        has_pure_white = "#fff" in hexes or "#ffffff" in hexes
        if has_pure_black and has_pure_white:
            findings.append(Finding(
                "SLOP-COLOR-03", "P2", "color_surface", fstr, 1,
                "Both pure #000000 and #FFFFFF found; risks harsh OLED halation.",
                "#000000 + #FFFFFF",
                "Shift to tinted dark ink (OKLCH L=0.15-0.22) and warm/cool paper white (L=0.96-0.98).",
            ))

        raw_hex_count = len(hex_matches)
        if raw_hex_count >= 8 and ("--" not in text or not CSS_VAR_RE.search(text)):
            findings.append(Finding(
                "SLOP-COLOR-04", "P2", "tokens", fstr, 1,
                f"{raw_hex_count} hardcoded hex colors with zero CSS custom property token references.",
                f"{raw_hex_count} raw hex literals",
                "Promote colors into W3C DTCG 2025.10 semantic tokens mapped to CSS custom properties.",
            ))

    # 2. Layout & Card Slop
    if "rounded-" in low and "shadow-" in low:
        card_matches = list(CARD_BLOAT_RE.finditer(text))
        if len(card_matches) >= 3:
            findings.append(Finding(
                "SLOP-LAYOUT-01", "P1", "layout", fstr, _line_of(text, card_matches[0].start()),
                f"Repeated rounded-2xl/3xl + shadow-lg/xl/2xl card-bloat pattern ({len(card_matches)} instances).",
                card_matches[0].group(0)[:100],
                "Remove boxitis; establish hierarchy via grid rhythm, whitespace, typography, and subtle 1px borders.",
            ))

    if "blur-" in low:
        blob_matches = list(AMBIENT_BLOB_RE.finditer(text))
        if len(blob_matches) >= 2:
            findings.append(Finding(
                "SLOP-LAYOUT-03", "P2", "layout", fstr, _line_of(text, blob_matches[0].start()),
                f"Ambient blurred gradient orbs detected ({len(blob_matches)} heavy blur-2xl/3xl blocks).",
                blob_matches[0].group(0),
                "Replace decorative glow blobs with real product visuals, diagrams, or disciplined negative space.",
            ))

    if "-" in text:
        offgrid_matches = list(OFFGRID_TW_RE.finditer(text))
        if len(offgrid_matches) >= 2:
            findings.append(Finding(
                "SLOP-LAYOUT-02", "P2", "layout", fstr, _line_of(text, offgrid_matches[0].start()),
                f"Off-grid spacing utilities detected ({', '.join(m.group(0) for m in offgrid_matches[:4])}).",
                offgrid_matches[0].group(0),
                "Snap spacing to a 4px/8px (or 2x Grid) token scale.",
            ))

    # 3. Typography, Iconography & Multilingual Craft
    if "font-family" in low:
        m_font = INTER_DEFAULT_RE.search(text)
        if m_font:
            findings.append(Finding(
                "SLOP-TYPE-01", "P1", "typography", fstr, _line_of(text, m_font.start()),
                "Generic Inter/Roboto/Space Grotesk solo font-family default detected.",
                m_font.group(0),
                "Pair a domain-appropriate display face with a curated script-aware body font stack.",
            ))

    if "bg-clip-text" in low or "background-clip" in low:
        m_gtext = GRADIENT_TEXT_RE.search(text)
        if m_gtext:
            findings.append(Finding(
                "SLOP-TYPE-02", "P1", "typography", fstr, _line_of(text, m_gtext.start()),
                "Gradient-clipped headline text detected (high-frequency AI landing page tell).",
                m_gtext.group(0)[:100],
                "Use crisp solid ink with intentional scale, weight contrast, and tight display tracking.",
            ))

    if not is_ascii and ext in {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"} and any(ch in text for ch in UI_EMOJI_CHARS):
        emoji_matches = list(UI_EMOJI_RE.finditer(text))
        if len(emoji_matches) >= 2:
            findings.append(Finding(
                "SLOP-ICON-01", "P1", "iconography", fstr, _line_of(text, emoji_matches[0].start()),
                f"Decorative emoji used as UI icons ({len(emoji_matches)} occurrences).",
                "".join(sorted({m.group(0) for m in emoji_matches})),
                "Replace with a cohesive single-stroke SVG icon system (Lucide, Phosphor, Tabler, Carbon, Material Symbols).",
            ))

    if ext in {".css", ".scss", ".html", ".tsx", ".jsx"} and "tabular-nums" not in low:
        if ("<table" in low or "price" in low or "metric" in low or "kpi" in low or "counter" in low or "stat-value" in low or "$" in text) and NUMERIC_UI_RE.search(text):
            findings.append(Finding(
                "SLOP-TYPE-03", "P3", "typography", fstr, 1,
                "Tabular/numeric UI indicators found without `tabular-nums` alignment.",
                "Missing font-variant-numeric: tabular-nums",
                "Apply `tabular-nums` to KPIs, prices, timestamps, and table numeric columns.",
            ))

    if not is_ascii and ext in {".html", ".htm", ".css", ".scss", ".tsx", ".jsx"} and "keep-all" not in low and "break-keep" not in low and HANGUL_RE.search(text):
        findings.append(Finding(
            "SLOP-CJK-01", "P1", "multilingual", fstr, 1,
            "Korean Hangul UI content detected without `word-break: keep-all` / `break-keep` (KLREQ).",
            "Missing keep-all rule",
            "Add `word-break: keep-all; overflow-wrap: break-word;` on Korean prose containers.",
        ))

    if "lang" in low and "zh" in low:
        m_zh = BARE_ZH_LANG_RE.search(text)
        if m_zh:
            findings.append(Finding(
                "SLOP-CJK-02", "P2", "multilingual", fstr, _line_of(text, m_zh.start()),
                "Bare `lang=\"zh\"` omits Simplified/Traditional region tag (CLREQ).",
                m_zh.group(0)[:80],
                "Specify `lang=\"zh-Hans\"` or `lang=\"zh-Hant\"` so Hanzi glyphs render regionally.",
            ))

    if not is_ascii and RTL_SCRIPT_RE.search(text):
        m_dir = PHYSICAL_DIR_CSS_RE.search(text)
        if m_dir:
            findings.append(Finding(
                "SLOP-RTL-01", "P2", "multilingual", fstr, _line_of(text, m_dir.start()),
                "RTL script present alongside physical left/right CSS properties (ALREQ).",
                m_dir.group(0),
                "Migrate to CSS Logical Properties (`margin-inline-start`, `padding-inline-end`).",
            ))
        if "letter-spacing" in low and ARABIC_SCRIPT_RE.search(text):
            m_als = ARABIC_LETTER_SPACING_RE.search(text)
            if m_als:
                findings.append(Finding(
                    "SLOP-RTL-02", "P1", "multilingual", fstr, _line_of(text, m_als.start()),
                    "Positive `letter-spacing` breaks cursive Arabic ligatures (ALREQ).",
                    m_als.group(0),
                    "Remove positive `letter-spacing` on Arabic text (`letter-spacing: 0`).",
                ))

    # 4. Accessibility (WebAIM Million 2026 Top-6 + WCAG 2.2) & Motion Hygiene
    if "outline" in low:
        m_out = OUTLINE_NONE_RE.search(text)
        if m_out and not FOCUS_VISIBLE_RE.search(text):
            findings.append(Finding(
                "A11Y-FOCUS-01", "P0", "accessibility", fstr, _line_of(text, m_out.start()),
                "Focus outline removed (`outline: none` / `outline-none`) with no `:focus-visible` replacement.",
                m_out.group(0),
                "Always provide a high-contrast `>= 3:1` `:focus-visible` ring (WCAG 2.2 SC 2.4.13).",
            ))

    if ext in {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"}:
        # WebAIM Top-6 #6: Missing document language
        if "<html" in low:
            m_html = HTML_TAG_RE.search(text)
            if m_html and not LANG_ATTR_RE.search(m_html.group(1)):
                findings.append(Finding(
                    "A11Y-LANG-01", "P1", "accessibility", fstr, _line_of(text, m_html.start()),
                    "`<html>` element missing `lang` attribute (WebAIM Million Top-6 / WCAG SC 3.1.1).",
                    m_html.group(0)[:60],
                    "Set `<html lang=\"en\">` (or target BCP-47 locale such as `ko`, `ja`, `zh-Hans`).",
                ))

        # WebAIM Top-6 #2: Missing image alt
        if "<img" in low:
            for m_img in IMG_TAG_RE.finditer(text):
                if not IMG_ALT_ANY_RE.search(m_img.group(1)):
                    findings.append(Finding(
                        "A11Y-IMG-01", "P0", "accessibility", fstr, _line_of(text, m_img.start()),
                        "`<img>` tag missing `alt` attribute (WebAIM Million Top-6).",
                        m_img.group(0)[:80],
                        "Provide descriptive `alt` text, or `alt=\"\"` for purely decorative images.",
                    ))
                    break

        # WebAIM Top-6 #3: Missing form input labels
        if "<input" in low or "<select" in low or "<textarea" in low:
            label_fors = {m_lf.group(1) for m_lf in LABEL_FOR_RE.finditer(text)} if "<label" in low else set()
            wrapped_spans: list[tuple[int, int]] | None = None
            for m_fc in FORM_CONTROL_RE.finditer(text):
                tag, attrs = m_fc.group(1).lower(), m_fc.group(2)
                if tag == "input":
                    tm = INPUT_TYPE_RE.search(attrs)
                    if tm and tm.group(1).lower() in {"hidden", "submit", "button", "reset", "image"}:
                        continue
                id_m = ID_ATTR_RE.search(attrs)
                if id_m and id_m.group(1) in label_fors:
                    continue
                if ARIA_NAME_ATTR_RE.search(attrs):
                    continue
                if wrapped_spans is None:
                    wrapped_spans = [(m_wl.start(), m_wl.end()) for m_wl in WRAPPED_LABEL_RE.finditer(text)] if "<label" in low else []
                pos = m_fc.start()
                if not any(s <= pos <= e for s, e in wrapped_spans):
                    findings.append(Finding(
                        "A11Y-LABEL-01", "P0", "accessibility", fstr, _line_of(text, pos),
                        f"`<{tag}>` form control missing associated `<label>` or `aria-label` (WebAIM Million Top-6).",
                        m_fc.group(0)[:80],
                        "Associate an explicit `<label for=\"...\">`, wrap in `<label>`, or add `aria-label`.",
                    ))
                    break

        # WebAIM Top-6 #4: Empty links
        if "<a" in low:
            for m_a in ANCHOR_BLOCK_RE.finditer(text):
                if not _has_accessible_name(m_a.group(1), m_a.group(2)):
                    findings.append(Finding(
                        "A11Y-LINK-01", "P0", "accessibility", fstr, _line_of(text, m_a.start()),
                        "Empty `<a>` link with no accessible text or `aria-label` (WebAIM Million Top-6).",
                        m_a.group(0)[:80],
                        "Add descriptive link text or `aria-label` explaining the destination.",
                    ))
                    break

        # WebAIM Top-6 #5: Empty buttons
        if "<button" in low:
            for m_btn in BUTTON_BLOCK_RE.finditer(text):
                if not _has_accessible_name(m_btn.group(1), m_btn.group(2)):
                    findings.append(Finding(
                        "A11Y-BTN-01", "P0", "accessibility", fstr, _line_of(text, m_btn.start()),
                        "Empty `<button>` with no accessible text or `aria-label` (WebAIM Million Top-6).",
                        m_btn.group(0)[:80],
                        "Provide visible button text or a clear `aria-label` on icon-only buttons.",
                    ))
                    break

        # Headings hierarchy
        if "<h" in low:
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

        # Positive tabindex & zoom lock & SVG accessibility
        if "tabindex" in low:
            m_ti = POSITIVE_TABINDEX_RE.search(text)
            if m_ti:
                findings.append(Finding(
                    "A11Y-TABINDEX-01", "P1", "accessibility", fstr, _line_of(text, m_ti.start()),
                    f"Positive `tabindex=\"{m_ti.group(1)}\"` disrupts natural DOM focus order (WAI-ARIA APG).",
                    m_ti.group(0),
                    "Use DOM order with `tabindex=\"0\"` or roving `tabindex=\"-1\"` instead.",
                ))

        if "viewport" in low:
            m_zl = ZOOM_LOCK_RE.search(text)
            if m_zl:
                findings.append(Finding(
                    "A11Y-ZOOM-01", "P0", "accessibility", fstr, _line_of(text, m_zl.start()),
                    "Viewport meta disables user pinch-zoom (`user-scalable=no` or `maximum-scale=1`, WCAG SC 1.4.4).",
                    m_zl.group(0)[:100],
                    "Allow 200%+ zoom (`content=\"width=device-width, initial-scale=1\"`).",
                ))

        if "<svg" in low:
            for m_svg in INLINE_SVG_RE.finditer(text):
                s_attrs, s_inner = m_svg.group(1), m_svg.group(2)
                if SVG_HIDDEN_RE.search(s_attrs):
                    continue
                if SVG_ARIA_RE.search(s_attrs) or SVG_TITLE_RE.search(s_inner):
                    continue
                findings.append(Finding(
                    "A11Y-SVG-01", "P2", "accessibility", fstr, _line_of(text, m_svg.start()),
                    "Inline `<svg>` lacks both `aria-hidden=\"true\"` and an accessible name (`aria-label`/`<title>`).",
                    m_svg.group(0)[:80],
                    "Mark decorative icons `aria-hidden=\"true\"`, or give informative graphics `role=\"img\"` + `<title>`/`aria-label`.",
                ))
                break

    if ext in {".css", ".scss", ".html"} and ("transition" in low or "animation" in low or "keyframes" in low or "animate-" in low):
        if not REDUCED_MOTION_RE.search(text):
            m_anim = ANIMATION_RE.search(text)
            if m_anim:
                findings.append(Finding(
                    "MOTION-REDUCE-01", "P1", "motion", fstr, _line_of(text, m_anim.start()),
                    "Animations/transitions defined with no `prefers-reduced-motion` guard.",
                    m_anim.group(0),
                    "Add `@media (prefers-reduced-motion: reduce)` or `motion-reduce:` fallbacks.",
                ))

    if "transition" in low:
        m_thrash = LAYOUT_THRASH_RE.search(text)
        if m_thrash:
            findings.append(Finding(
                "MOTION-LAYOUT-01", "P2", "motion", fstr, _line_of(text, m_thrash.start()),
                "`transition: all` / `transition-all` animates layout properties unnecessarily.",
                m_thrash.group(0),
                "Explicitly transition compositor properties (`transform`, `opacity`) and `color`/`border-color`.",
            ))

    # 5. Built-in Standalone UI Microcopy Slop (anchored fast-path)
    copy_checks = [
        (COPY_SLOP_PATTERNS[0], any(a in low for a in EN_SLOP_ANCHORS)),
        (COPY_SLOP_PATTERNS[1], not is_ascii and any(a in text for a in KO_SLOP_ANCHORS)),
        (COPY_SLOP_PATTERNS[2], not is_ascii and any(a in text for a in JA_SLOP_ANCHORS)),
        (COPY_SLOP_PATTERNS[3], not is_ascii and any(a in text for a in ZH_SLOP_ANCHORS)),
    ]
    for (label, pat), maybe_hit in copy_checks:
        if not maybe_hit:
            continue
        m_copy = pat.search(text)
        if m_copy:
            findings.append(Finding(
                "SLOP-COPY-01", "P1", "copy", fstr, _line_of(text, m_copy.start()),
                f"Hollow AI marketing copy detected ({label}).",
                m_copy.group(0),
                "Run `design_auditor.py audit-copy` and replace slogans with concrete user outcomes.",
            ))
            break

    return findings


def audit_code_path(target: Path) -> dict[str, Any]:
    if not target.exists():
        raise AuditorInputError("INPUT-PATH-01", f"Target path not found: {target}", input_value=str(target))
    files = [target] if target.is_file() else sorted(
        p for p in target.rglob("*")
        if p.is_file() and p.suffix.lower() in CODE_EXTENSIONS and "node_modules" not in p.parts
    )
    all_findings: list[Finding] = []
    if len(files) >= 8:
        workers = min(8, os.cpu_count() or 4)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for file_findings in pool.map(audit_code_file, files):
                all_findings.extend(file_findings)
    else:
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
# Subcommand 2: audit-tokens (W3C DTCG 2025.10 Format, Color & CSS Export)
# ---------------------------------------------------------------------------

ALIAS_RE = re.compile(r"^\{([a-zA-Z0-9_.$-]+)\}$")
HEX6_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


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
            "deprecated": node.get("$deprecated", False),
        }
        return tokens
    # W3C DTCG 2025.10 §6.2: $root reserved token inside groups
    if "$root" in node and isinstance(node["$root"], dict) and "$value" in node["$root"]:
        root_node = node["$root"]
        r_type = root_node.get("$type", cur_type)
        tokens[".".join(prefix + ("$root",))] = {
            "value": root_node["$value"],
            "type": r_type,
            "description": root_node.get("$description", ""),
            "deprecated": root_node.get("$deprecated", False),
        }
    for k, v in node.items():
        if k.startswith("$"):
            continue
        tokens.update(_flatten_dtcg(v, prefix + (k,), cur_type))
    return tokens


def _lookup_token_key(name: str, tokens: dict[str, dict[str, Any]]) -> str | None:
    if name in tokens:
        return name
    if f"{name}.$root" in tokens:
        return f"{name}.$root"
    return None


def _resolve_alias(
    name: str,
    tokens: dict[str, dict[str, Any]],
    trail: list[str] | None = None,
    memo: dict[str, tuple[Any, str | None]] | None = None,
) -> tuple[Any, str | None]:
    if memo is not None and name in memo:
        return memo[name]
    trail = trail or []
    key = _lookup_token_key(name, tokens)
    if key is None:
        return None, f"Unresolved alias target: {name}"
    if memo is not None and key in memo:
        return memo[key]
    if key in trail:
        return None, f"Circular alias chain: {' -> '.join(trail + [key])}"
    val = tokens[key]["value"]
    if isinstance(val, str):
        m = ALIAS_RE.match(val.strip())
        if m:
            res = _resolve_alias(m.group(1), tokens, trail + [key], memo)
            if memo is not None and res[1] is None:
                memo[key] = res
            return res
    res = (val, None)
    if memo is not None:
        memo[key] = res
    return res


def _extract_color_spec(val: Any) -> str | None:
    if isinstance(val, str):
        return val
    if isinstance(val, dict):
        cs = val.get("colorSpace")
        comps = val.get("components")
        if cs == "oklch" and isinstance(comps, list) and len(comps) == 3:
            c0 = 0.0 if comps[0] == "none" else comps[0]
            c1 = 0.0 if comps[1] == "none" else comps[1]
            c2 = "none" if comps[2] == "none" else comps[2]
            return f"oklch({c0} {c1} {c2})"
        if cs == "oklab" and isinstance(comps, list) and len(comps) == 3:
            vals = [0.0 if c == "none" else c for c in comps]
            return f"oklab({vals[0]} {vals[1]} {vals[2]})"
        if cs == "display-p3" and isinstance(comps, list) and len(comps) == 3:
            vals = [0.0 if c == "none" else c for c in comps]
            return f"color(display-p3 {vals[0]} {vals[1]} {vals[2]})"
        if cs == "srgb" and isinstance(comps, list) and len(comps) == 3:
            vals = [0.0 if c == "none" else float(c) * 255.0 for c in comps]
            return f"rgb({vals[0]:.2f}, {vals[1]:.2f}, {vals[2]:.2f})"
        if "hex" in val and isinstance(val["hex"], str):
            return val["hex"]
    return None


def _is_num(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _validate_composite(name: str, ttype: str, val: Any, fstr: str) -> list[Finding]:
    out: list[Finding] = []
    if ttype == "cubicBezier":
        if not (isinstance(val, list) and len(val) == 4 and all(_is_num(v) for v in val)):
            out.append(Finding(
                "DTCG-COMP-01", "P0", "tokens", fstr, 1,
                f"`{name}` cubicBezier token must be a 4-number array [x1, y1, x2, y2].",
                str(val)[:60], "Provide 4 numeric control points with x1, x2 in [0, 1].",
            ))
        elif not (0.0 <= val[0] <= 1.0 and 0.0 <= val[2] <= 1.0):
            out.append(Finding(
                "DTCG-COMP-01", "P0", "tokens", fstr, 1,
                f"`{name}` cubicBezier x-coordinates must lie in [0, 1].",
                str(val), "Keep x1 and x2 within [0, 1].",
            ))
    elif ttype == "duration":
        if not (isinstance(val, dict) and _is_num(val.get("value")) and val.get("unit") in {"ms", "s"}):
            out.append(Finding(
                "DTCG-COMP-01", "P0", "tokens", fstr, 1,
                f"`{name}` duration token requires `{{\"value\": number, \"unit\": \"ms\"|\"s\"}}`.",
                str(val)[:60], "Follow DTCG 2025.10 duration object syntax.",
            ))
    elif ttype == "typography":
        req = {"fontFamily", "fontSize", "fontWeight", "letterSpacing", "lineHeight"}
        if not isinstance(val, dict) or not req.issubset(val.keys()):
            missing = sorted(req - set(val.keys())) if isinstance(val, dict) else sorted(req)
            out.append(Finding(
                "DTCG-COMP-01", "P1", "tokens", fstr, 1,
                f"`{name}` typography composite token missing fields: {missing}.",
                str(missing), "Include fontFamily, fontSize, fontWeight, letterSpacing, lineHeight.",
            ))
    elif ttype == "border":
        req = {"color", "width", "style"}
        if not isinstance(val, dict) or not req.issubset(val.keys()):
            out.append(Finding(
                "DTCG-COMP-01", "P1", "tokens", fstr, 1,
                f"`{name}` border composite token requires color, width, and style.",
                str(val)[:60], "Provide color, width (dimension), and style.",
            ))
    elif ttype == "transition":
        req = {"duration", "delay", "timingFunction"}
        if not isinstance(val, dict) or not req.issubset(val.keys()):
            out.append(Finding(
                "DTCG-COMP-01", "P1", "tokens", fstr, 1,
                f"`{name}` transition composite token requires duration, delay, timingFunction.",
                str(val)[:60], "Provide duration, delay, and timingFunction.",
            ))
    elif ttype == "shadow":
        items = val if isinstance(val, list) else [val]
        req = {"color", "offsetX", "offsetY", "blur", "spread"}
        if not items or not all(isinstance(it, dict) and req.issubset(it.keys()) for it in items):
            out.append(Finding(
                "DTCG-COMP-01", "P1", "tokens", fstr, 1,
                f"`{name}` shadow composite token requires color, offsetX, offsetY, blur, spread.",
                str(val)[:60], "Follow DTCG 2025.10 shadow composite schema.",
            ))
    elif ttype == "gradient":
        valid_stops = (
            isinstance(val, list)
            and len(val) >= 2
            and all(
                isinstance(st, dict)
                and "color" in st
                and _is_num(st.get("position"))
                and 0.0 <= float(st["position"]) <= 1.0
                for st in val
            )
        )
        if not valid_stops:
            out.append(Finding(
                "DTCG-COMP-01", "P1", "tokens", fstr, 1,
                f"`{name}` gradient composite token requires >= 2 stops with `color` and numeric `position` in [0, 1].",
                str(val)[:60], "Follow DTCG 2025.10 gradient stop array syntax.",
            ))
    return out


def _dtcg_to_css_var(name: str) -> str:
    clean = name.replace(".$root", "").replace(".", "-")
    return f"--{re.sub(r'[^a-zA-Z0-9_-]+', '-', clean)}"


def _format_css_value(ttype: str | None, val: Any) -> str | None:
    if ttype == "color":
        return _extract_color_spec(val)
    if ttype == "dimension" and isinstance(val, dict) and "value" in val and "unit" in val:
        return f"{val['value']}{val['unit']}"
    if ttype == "duration" and isinstance(val, dict) and "value" in val and "unit" in val:
        return f"{val['value']}{val['unit']}"
    if ttype == "fontFamily":
        if isinstance(val, list):
            return ", ".join(f'"{f}"' if " " in f else f for f in val)
        if isinstance(val, str):
            return val
    if ttype == "cubicBezier" and isinstance(val, list) and len(val) == 4:
        return f"cubic-bezier({val[0]}, {val[1]}, {val[2]}, {val[3]})"
    if isinstance(val, (int, float, str)):
        return str(val)
    return None


def export_tokens_css(tokens: dict[str, dict[str, Any]]) -> str:
    """Compile resolved W3C DTCG 2025.10 tokens into CSS custom properties with light/dark support."""
    light_lines: list[str] = []
    dark_lines: list[str] = []
    for name in sorted(tokens):
        resolved, err = _resolve_alias(name, tokens)
        if err:
            continue
        css_val = _format_css_value(tokens[name]["type"], resolved)
        if not css_val:
            continue
        if name.startswith("semantic.dark."):
            mapped = "semantic.color." + name[len("semantic.dark.") :]
            dark_lines.append(f"  {_dtcg_to_css_var(mapped)}: {css_val};")
        else:
            light_lines.append(f"  {_dtcg_to_css_var(name)}: {css_val};")
    blocks = ["/* Generated from W3C DTCG 2025.10 tokens */", ":root {"] + light_lines + ["}"]
    if dark_lines:
        blocks.extend(["", "@media (prefers-color-scheme: dark) {", "  :root {"] + [f"  {ln}" for ln in dark_lines] + ["  }", "}"])
    return "\n".join(blocks) + "\n"


def audit_tokens_file(path: Path, export_css_path: Path | None = None) -> dict[str, Any]:
    raw = _read_json_input(path)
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
    if not {"primitive", "semantic"}.issubset(top_groups):
        findings.append(Finding(
            "DTCG-TIER-01", "P1", "tokens", fstr, 1,
            f"Missing 3-tier Primitive/Semantic separation (top-level groups: {sorted(top_groups)}).",
            str(sorted(top_groups)),
            "Separate raw `primitive.*` options from `semantic.*` intent tokens and optional `component.*` overrides.",
        ))

    resolved_colors: dict[str, str] = {}
    alias_memo: dict[str, tuple[Any, str | None]] = {}
    deprecated_count = 0
    for name, meta in tokens.items():
        val = meta["value"]
        ttype = meta["type"]
        if meta.get("deprecated"):
            deprecated_count += 1
        if not ttype:
            findings.append(Finding(
                "DTCG-TYPE-01", "P1", "tokens", fstr, 1,
                f"Token `{name}` has no `$type` (neither local nor inherited from parent group).",
                name, "Declare `$type` on the token or its parent group.",
            ))

        is_alias = isinstance(val, str) and bool(ALIAS_RE.match(val.strip()))
        if is_alias:
            resolved, err = _resolve_alias(name, tokens, memo=alias_memo)
            if err:
                findings.append(Finding(
                    "DTCG-ALIAS-01", "P0", "tokens", fstr, 1,
                    f"Broken alias in `{name}`: {err}",
                    str(val), "Fix alias path or eliminate circular reference.",
                ))
                continue
        else:
            resolved = val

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

        # W3C DTCG 2025.10 Color Module object validation
        if ttype == "color":
            if isinstance(resolved, dict):
                cs = resolved.get("colorSpace")
                comps = resolved.get("components")
                if cs not in DTCG_COLOR_SPACES:
                    findings.append(Finding(
                        "DTCG-COLOR-03", "P0", "tokens", fstr, 1,
                        f"Token `{name}` uses unsupported DTCG 2025.10 colorSpace: {cs!r}.",
                        str(cs), "Use a CSS Color 4 colorSpace such as 'oklch', 'oklab', 'display-p3', or 'srgb'.",
                    ))
                if not (isinstance(comps, list) and len(comps) == 3 and all(_is_num(c) or c == "none" for c in comps)):
                    findings.append(Finding(
                        "DTCG-COLOR-04", "P0", "tokens", fstr, 1,
                        f"Token `{name}` color object requires 3-element `components` array (number or 'none').",
                        str(comps)[:60], "Provide [c1, c2, c3] matching the declared colorSpace.",
                    ))
                alpha = resolved.get("alpha")
                if alpha is not None and not (_is_num(alpha) and 0.0 <= float(alpha) <= 1.0):
                    findings.append(Finding(
                        "DTCG-COLOR-05", "P0", "tokens", fstr, 1,
                        f"Token `{name}` alpha must be a number in [0, 1], got {alpha!r}.",
                        str(alpha), "Set alpha between 0 and 1.",
                    ))
                hx = resolved.get("hex")
                if hx is not None and (not isinstance(hx, str) or not HEX6_RE.match(hx)):
                    findings.append(Finding(
                        "DTCG-COLOR-06", "P1", "tokens", fstr, 1,
                        f"Token `{name}` hex fallback `{hx}` must be 6-digit #RRGGBB per DTCG 2025.10 Color Module.",
                        str(hx), "Format hex fallback as 6-digit '#RRGGBB'.",
                    ))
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
            if (isinstance(resolved, str) and resolved.lower().startswith("hsl")) or (
                isinstance(resolved, dict) and resolved.get("colorSpace") == "hsl"
            ):
                findings.append(Finding(
                    "DTCG-COLOR-02", "P2", "tokens", fstr, 1,
                    f"Token `{name}` uses perceptually non-uniform HSL.",
                    str(resolved)[:60], "Prefer OKLCH (`colorSpace: 'oklch'`) for predictable contrast ladders.",
                ))

        # Composite & duration validation
        if ttype in {"cubicBezier", "duration", "typography", "border", "transition", "shadow", "gradient"}:
            findings.extend(_validate_composite(name, ttype, resolved, fstr))

        # Spacing 4px grid harmony
        if ttype == "dimension" and ("space" in name or "spacing" in name) and isinstance(resolved, dict):
            num = resolved.get("value")
            unit = resolved.get("unit")
            if unit == "px" and _is_num(num) and num != 0 and num % 4 != 0:
                findings.append(Finding(
                    "DTCG-SPACE-01", "P2", "tokens", fstr, 1,
                    f"Spacing token `{name}` ({num}px) is off the 4px spatial grid.",
                    f"{num}px", "Snap spacing primitives to multiples of 4px (or 2px micro-step).",
                ))

    # Automatic semantic contrast sanity checks across both light and dark themes
    contrast_checks: list[dict[str, Any]] = []
    canvas_keys = [
        k for k in resolved_colors
        if k.endswith("surface-canvas") or k.endswith("surface.canvas")
    ]
    for canvas_key in canvas_keys:
        prefix = canvas_key.rsplit(".", 1)[0] + "."
        for k, fg_spec in resolved_colors.items():
            if not k.startswith(prefix):
                continue
            if any(tag in k for tag in ("ink-primary", "ink.primary", "ink-muted", "ink.muted", "accent-primary", "accent.primary")):
                res = evaluate_contrast(fg_spec, resolved_colors[canvas_key])
                contrast_checks.append({"pair": f"{k} on {canvas_key}", **res})
                if not res["wcag_2_2"]["pass_aa"]:
                    findings.append(Finding(
                        "DTCG-CONTRAST-01", "P0", "accessibility", fstr, 1,
                        f"Semantic contrast failure: `{k}` on `{canvas_key}` is {res['wcag_2_2']['ratio']}:1 (< 4.5:1 WCAG AA).",
                        f"{res['foreground']['hex']} on {res['background']['hex']}",
                        "Adjust OKLCH lightness L until normative WCAG 2.2 >= 4.5:1.",
                    ))

    css_exported: str | None = None
    if export_css_path is not None:
        css_text = export_tokens_css(tokens)
        export_css_path.write_text(css_text, encoding="utf-8")
        css_exported = str(export_css_path)

    counts = {sev: sum(1 for f in findings if f.severity == sev) for sev in ("P0", "P1", "P2", "P3")}
    verdict = "FAIL" if counts["P0"] > 0 else ("WARN" if counts["P1"] > 0 else "PASS")
    return {
        "file": fstr,
        "token_count": len(tokens),
        "deprecated_count": deprecated_count,
        "verdict": verdict,
        "severity_counts": counts,
        "semantic_contrast_checks": contrast_checks,
        "css_exported": css_exported,
        "findings": [asdict(f) for f in findings],
    }


# ---------------------------------------------------------------------------
# Subcommand 3: audit-resolver (W3C DTCG 2025.10 Resolver Module Validator)
# ---------------------------------------------------------------------------


def audit_resolver_file(path: Path) -> dict[str, Any]:
    raw = _read_json_input(path)
    findings: list[Finding] = []
    fstr = str(path)
    base_dir = path.parent

    if not isinstance(raw, dict):
        findings.append(Finding(
            "RES-SCHEMA-01", "P0", "tokens", fstr, 1,
            "Resolver manifest must be a JSON object.", "", "Provide a valid DTCG 2025.10 resolver document.",
        ))
        return {"file": fstr, "verdict": "FAIL", "severity_counts": {"P0": 1, "P1": 0, "P2": 0, "P3": 0}, "findings": [asdict(f) for f in findings]}

    sets = raw.get("sets", {})
    modifiers = raw.get("modifiers", {})
    order = raw.get("resolutionOrder")

    if raw.get("version") != "2025.10":
        findings.append(Finding(
            "RES-VER-01", "P1", "tokens", fstr, 1,
            f"Resolver `version` is {raw.get('version')!r}; expected '2025.10'.",
            str(raw.get("version")), "Set `\"version\": \"2025.10\"` per DTCG Resolver Module.",
        ))

    if not isinstance(order, list) or not order:
        findings.append(Finding(
            "RES-ORDER-01", "P0", "tokens", fstr, 1,
            "Resolver missing required non-empty `resolutionOrder` array.",
            "", "Define ordered references to sets and modifiers in `resolutionOrder`.",
        ))
        order = []

    def _check_ref_file(ref_str: str, ctx_label: str) -> None:
        if ref_str.startswith("#/"):
            return
        file_part = ref_str.split("#", 1)[0]
        if file_part:
            target = (base_dir / file_part).resolve()
            if not target.exists():
                findings.append(Finding(
                    "RES-REF-01", "P0", "tokens", fstr, 1,
                    f"Resolver `{ctx_label}` references missing file `{file_part}`.",
                    ref_str, "Fix the relative `$ref` path so it points to an existing token JSON file.",
                ))

    if isinstance(sets, dict):
        for sname, sdef in sets.items():
            sources = sdef.get("sources") if isinstance(sdef, dict) else None
            if not isinstance(sources, list) or not sources:
                findings.append(Finding(
                    "RES-SET-01", "P0", "tokens", fstr, 1,
                    f"Resolver set `{sname}` missing non-empty `sources` array.",
                    sname, "Add at least one `$ref` or inline token object in `sources`.",
                ))
                continue
            for src in sources:
                if isinstance(src, dict) and isinstance(src.get("$ref"), str):
                    _check_ref_file(src["$ref"], f"sets.{sname}")

    if isinstance(modifiers, dict):
        for mname, mdef in modifiers.items():
            contexts = mdef.get("contexts") if isinstance(mdef, dict) else None
            if not isinstance(contexts, dict) or not contexts:
                findings.append(Finding(
                    "RES-MOD-01", "P0", "tokens", fstr, 1,
                    f"Resolver modifier `{mname}` missing non-empty `contexts` map.",
                    mname, "Declare named contexts (e.g., light/dark) in `contexts`.",
                ))
                continue
            default_ctx = mdef.get("default")
            if default_ctx is not None and default_ctx not in contexts:
                findings.append(Finding(
                    "RES-MOD-02", "P0", "tokens", fstr, 1,
                    f"Resolver modifier `{mname}` default `{default_ctx}` is not a key in `contexts`.",
                    str(default_ctx), f"Use one of {sorted(contexts.keys())} as `default`.",
                ))
            for cname, srcs in contexts.items():
                if isinstance(srcs, list):
                    for src in srcs:
                        if isinstance(src, dict) and isinstance(src.get("$ref"), str):
                            _check_ref_file(src["$ref"], f"modifiers.{mname}.{cname}")

    for idx, entry in enumerate(order):
        if isinstance(entry, dict) and isinstance(entry.get("$ref"), str):
            ref = entry["$ref"]
            if ref.startswith("#/sets/"):
                key = ref[len("#/sets/") :]
                if not isinstance(sets, dict) or key not in sets:
                    findings.append(Finding(
                        "RES-ORDER-02", "P0", "tokens", fstr, 1,
                        f"`resolutionOrder[{idx}]` references undefined set `{key}`.",
                        ref, "Define the set under top-level `sets`.",
                    ))
            elif ref.startswith("#/modifiers/"):
                key = ref[len("#/modifiers/") :]
                if not isinstance(modifiers, dict) or key not in modifiers:
                    findings.append(Finding(
                        "RES-ORDER-02", "P0", "tokens", fstr, 1,
                        f"`resolutionOrder[{idx}]` references undefined modifier `{key}`.",
                        ref, "Define the modifier under top-level `modifiers`.",
                    ))

    counts = {sev: sum(1 for f in findings if f.severity == sev) for sev in ("P0", "P1", "P2", "P3")}
    verdict = "FAIL" if counts["P0"] > 0 else ("WARN" if counts["P1"] > 0 else "PASS")
    return {
        "file": fstr,
        "sets_count": len(sets) if isinstance(sets, dict) else 0,
        "modifiers_count": len(modifiers) if isinstance(modifiers, dict) else 0,
        "resolution_steps": len(order),
        "verdict": verdict,
        "severity_counts": counts,
        "findings": [asdict(f) for f in findings],
    }


# ---------------------------------------------------------------------------
# Subcommand 6: audit-copy (Standalone Multilingual EN/KO/JA/ZH Microcopy Gate)
# ---------------------------------------------------------------------------

COPY_EXTRA_PATTERNS: list[tuple[str, str, re.Pattern[str]]] = [
    ("COPY-SLOP-01", "P1", re.compile(r"\b(?:supercharge your|unlock seamless|elevate your workflow|next-gen(?:eration)? platform|game-changing solution|seamlessly empower|all-in-one powerhouse|revolutionize your|delve into|rich tapestry|ever-evolving landscape|stands as a testament)\b", re.I)),
    ("COPY-SLOP-02", "P1", re.compile(r"(?:혁신적인\s*올인원|차세대\s*AI\s*솔루션|완벽한\s*시너지|워크플로우를\s*혁신|비즈니스를\s*한\s*단계\s*끌어올)")),
    ("COPY-SLOP-03", "P1", re.compile(r"(?:次世代のシームレス|ワークフローを劇的に変革|オールインワンソリューション)")),
    ("COPY-SLOP-04", "P1", re.compile(r"(?:赋能行业|一站式智能解决方案|全面提升工作效率|重塑未来体验)")),
    ("COPY-WEASEL-01", "P2", re.compile(r"\b(?:many experts say|studies show|industry leaders agree|may potentially|could possibly)\b", re.I)),
]

CALIBRATED_UNCERTAINTY_RE = re.compile(
    r"(?:\b\d+(?:\.\d+)?%?\s*(?:–|-|to)\s*\d+(?:\.\d+)?%?|\(\d{4}\)|\bCI\b|\bnot yet\b|\bexploratory\b|\bworking draft\b|\bdepending on\b)",
    re.I,
)


def _strip_markdown_code(text: str) -> str:
    out = FENCE_CODE_RE.sub(_blank_match, text) if "```" in text else text
    return INLINE_CODE_RE.sub(_blank_match, out) if "`" in out else out


def audit_copy_file(path: Path) -> dict[str, Any]:
    raw = _read_text_input(path)
    clean = _strip_markdown_code(raw)
    findings: list[Finding] = []
    fstr = str(path)

    for rule_id, sev, pat in COPY_EXTRA_PATTERNS:
        for m in pat.finditer(clean):
            findings.append(Finding(
                rule_id, sev, "copy", fstr, _line_of(clean, m.start()),
                f"Microcopy AI-slop / weasel phrase detected: `{m.group(0)}`.",
                m.group(0),
                "Replace with plain active verbs, concrete user outcomes, or cited data.",
            ))

    calibrated_hits = len(CALIBRATED_UNCERTAINTY_RE.findall(clean))
    counts = {sev: sum(1 for f in findings if f.severity == sev) for sev in ("P0", "P1", "P2", "P3")}
    verdict = "FAIL" if counts["P0"] > 0 or counts["P1"] >= 2 else ("WARN" if counts["P1"] > 0 or counts["P2"] >= 2 else "PASS")
    return {
        "file": fstr,
        "verdict": verdict,
        "severity_counts": counts,
        "calibrated_uncertainty_preserved": calibrated_hits,
        "findings": [asdict(f) for f in findings],
    }


# ---------------------------------------------------------------------------
# Subcommand 7: audit-brief (DESIGN.md Completeness & Open-Source Hygiene)
# ---------------------------------------------------------------------------

REQUIRED_BRIEF_TOPICS: list[tuple[str, re.Pattern[str]]] = [
    ("Domain & Viewing Context", re.compile(r"(?:domain|discipline|viewing context|audience|도메인|대상)", re.I)),
    ("Visual Thesis", re.compile(r"(?:visual thesis|material\s*&\s*tone|aesthetic|시각적\s*테제|디자인\s*방향)", re.I)),
    ("Anti-Slop Banlist", re.compile(r"(?:anti-slop|banlist|prohibition|금지\s*목록|안티\s*슬롭)", re.I)),
    ("Color Palette & Contrast", re.compile(r"(?:color|oklch|wcag|apca|팔레트|명암비)", re.I)),
    ("Typography & Script", re.compile(r"(?:typography|font|type scale|타이포그래피|서체)", re.I)),
    ("Layout Geometry & Spacing", re.compile(r"(?:layout|grid|spacing|measure|그리드|레이아웃)", re.I)),
    ("Accessibility & Motion", re.compile(r"(?:accessibility|focus-visible|reduced-motion|접근성|모션)", re.I)),
    ("Voice & Microcopy", re.compile(r"(?:voice|microcopy|audit-copy|tone|카피|문구)", re.I)),
]

GENERIC_THESIS_ADJECTIVES_RE = re.compile(
    r"\b(?:sleek and modern|clean and modern|stunning|cutting-edge|world-class|next-gen|seamless experience)\b",
    re.I,
)
UNFILLED_PLACEHOLDER_RE = re.compile(r"`<[^>]{4,120}>`")
PRIVATE_HOST_PATH_RE = re.compile(r"(?:[A-Za-z]:\\Users\\|/Users/[a-zA-Z0-9._-]+/|/home/[a-zA-Z0-9._-]+/)")


def audit_brief_file(path: Path) -> dict[str, Any]:
    text = _read_text_input(path)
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

    m_pii = PRIVATE_HOST_PATH_RE.search(text)
    if m_pii:
        findings.append(Finding(
            "BRIEF-PII-01", "P1", "hygiene", fstr, _line_of(text, m_pii.start()),
            f"Host-specific private local path leaked in design brief: `{m_pii.group(0)}`.",
            m_pii.group(0),
            "Use portable relative paths so the design brief stays open-source safe.",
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
            f"- **WCAG 2.2 (Normative):** `{w['ratio']}:1` — AA ({w['required_aa']}:1): **{'PASS' if w['pass_aa'] else 'FAIL'}** | AAA: **{'PASS' if w['pass_aaa'] else 'FAIL'}** | UI Non-Text (3:1): **{'PASS' if w['pass_ui_non_text'] else 'FAIL'}**",
            f"- **APCA W3 (Advisory):** `Lc {a['lc']}` ({a['polarity']}) — Reference `|Lc| >= {a['recommended_min_abs_lc']}`: **{'PASS' if a['pass_recommended'] else 'ADVISORY_LOW'}**",
        ])
        for warn in result.get("warnings", []):
            lines.append(f"- **Warning:** {warn}")
        return "\n".join(lines)

    if command == "check-palette":
        lines.append(f"- **Verdict:** **{result['verdict']}** | Mode: `{result['mode']}`")
        if result["monotonic_lightness"] is not None:
            lines.append(f"- **Monotonic OKLCH Lightness:** `{result['monotonic_lightness']}`")
        for vm, vr in result["vision_checks"].items():
            lines.append(f"- **{vm}:** min OKLab ΔE = `{vr['min_oklab_delta_e']}` (weakest pair `{vr['weakest_pair']}`)")
        for issue in result["issues"]:
            lines.append(f"- **Issue:** {issue}")
        return "\n".join(lines)

    lines.append(f"- **Verdict:** **{result['verdict']}** | Counts: `{result['severity_counts']}`")
    if "files_scanned" in result:
        lines.append(f"- **Files scanned:** `{result['files_scanned']}` | Slop signal families: `{result['slop_signal_families']}`")
    if "token_count" in result:
        lines.append(f"- **Tokens checked:** `{result['token_count']}`")
    if "resolution_steps" in result:
        lines.append(f"- **Sets:** `{result['sets_count']}` | Modifiers: `{result['modifiers_count']}` | Steps: `{result['resolution_steps']}`")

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
    p = argparse.ArgumentParser(description="Deterministic Open-Source Design System & Anti-AI-Slop Auditor")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_code = sub.add_parser("audit-code", help="Audit frontend/UI code for WebAIM Top-6 a11y, AI slop, tokens & CJK/RTL")
    p_code.add_argument("path", type=Path)
    p_code.add_argument("--format", choices=["markdown", "json"], default="markdown")

    p_tok = sub.add_parser("audit-tokens", help="Validate W3C DTCG 2025.10 design tokens JSON")
    p_tok.add_argument("path", type=Path)
    p_tok.add_argument("--export-css", type=Path, default=None, help="Optional path to write compiled CSS variables")
    p_tok.add_argument("--format", choices=["markdown", "json"], default="markdown")

    p_res = sub.add_parser("audit-resolver", help="Validate W3C DTCG 2025.10 Resolver manifest JSON")
    p_res.add_argument("path", type=Path)
    p_res.add_argument("--format", choices=["markdown", "json"], default="markdown")

    p_con = sub.add_parser("check-contrast", help="Compute normative WCAG 2.2, advisory APCA W3 Lc & OKLCH")
    p_con.add_argument("fg", help="Foreground color (#RRGGBB, rgb(), hsl(), oklab(), oklch(), color(display-p3 ...))")
    p_con.add_argument("bg", help="Background color")
    p_con.add_argument("--size", type=float, default=16.0, help="Font size in px")
    p_con.add_argument("--weight", type=int, default=400, help="Font weight (100..900)")
    p_con.add_argument("--strict-apca", action="store_true", help="Also fail exit code if advisory APCA |Lc| is below target")
    p_con.add_argument("--format", choices=["markdown", "json"], default="markdown")

    p_pal = sub.add_parser("check-palette", help="Verify palette CVD safety (Machado 2009) & uniformity (Crameri 2020)")
    p_pal.add_argument("colors", nargs="+", help="Two or more colors in CSS Color 4 syntax")
    p_pal.add_argument("--mode", choices=["categorical", "sequential"], default="categorical")
    p_pal.add_argument("--format", choices=["markdown", "json"], default="markdown")

    p_copy = sub.add_parser("audit-copy", help="Standalone EN/KO/JA/ZH UI microcopy anti-slop scanner")
    p_copy.add_argument("path", type=Path)
    p_copy.add_argument("--format", choices=["markdown", "json"], default="markdown")

    p_brief = sub.add_parser("audit-brief", help="Audit DESIGN.md contract completeness and open-source hygiene")
    p_brief.add_argument("path", type=Path)
    p_brief.add_argument("--format", choices=["markdown", "json"], default="markdown")
    return p


def _emit_input_error(err: AuditorInputError, fmt: str) -> None:
    """Report an input error without a traceback (exit code 2 contract)."""
    if fmt == "json":
        print(json.dumps(
            {"error": {"code": err.code, "message": str(err), "input": err.input}},
            ensure_ascii=False,
            indent=2,
        ))
    else:
        print(f"ERROR [{err.code}]: {err}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.cmd == "audit-code":
            res = audit_code_path(args.path)
            exit_code = 1 if res["verdict"] == "FAIL" else 0
        elif args.cmd == "audit-tokens":
            res = audit_tokens_file(args.path, export_css_path=args.export_css)
            exit_code = 1 if res["verdict"] == "FAIL" else 0
        elif args.cmd == "audit-resolver":
            res = audit_resolver_file(args.path)
            exit_code = 1 if res["verdict"] == "FAIL" else 0
        elif args.cmd == "check-contrast":
            try:
                res = evaluate_contrast(args.fg, args.bg, size_px=args.size, weight=args.weight)
            except ValueError as exc:
                raise AuditorInputError("INPUT-VALUE-01", str(exc)) from None
            ok = res["wcag_2_2"]["pass_aa"] and (not args.strict_apca or res["apca_w3"]["pass_recommended"])
            exit_code = 0 if ok else 1
        elif args.cmd == "check-palette":
            try:
                res = evaluate_palette(args.colors, mode=args.mode)
            except ValueError as exc:
                raise AuditorInputError("INPUT-VALUE-01", str(exc)) from None
            exit_code = 1 if res["verdict"] == "FAIL" else 0
        elif args.cmd == "audit-copy":
            res = audit_copy_file(args.path)
            exit_code = 1 if res["verdict"] == "FAIL" else 0
        elif args.cmd == "audit-brief":
            res = audit_brief_file(args.path)
            exit_code = 1 if res["verdict"] == "FAIL" else 0
        else:
            return 2
    except AuditorInputError as exc:
        _emit_input_error(exc, getattr(args, "format", "markdown"))
        return 2
    except (FileNotFoundError, IsADirectoryError, NotADirectoryError, PermissionError) as exc:
        _emit_input_error(
            AuditorInputError("INPUT-PATH-01", str(exc), input_value=getattr(exc, "filename", None)),
            getattr(args, "format", "markdown"),
        )
        return 2
    except UnicodeDecodeError as exc:
        _emit_input_error(
            AuditorInputError("INPUT-ENCODING-01", f"Input is not valid UTF-8: {exc.reason} at byte {exc.start}"),
            getattr(args, "format", "markdown"),
        )
        return 2

    if args.format == "json":
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(res, args.cmd))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
