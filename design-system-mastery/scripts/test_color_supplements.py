#!/usr/bin/env python3
"""Supplements to the existing color-math coverage (E1).

The existing suite already covers WCAG 21:1, low-contrast failure, OKLCH
roundtrip, the 0.04045 boundary, gamut L/H preservation, in-gamut identity,
CVD categorical pass / red-green collision, sequential monotonic lightness,
APCA polarity / size boundaries and parse_color. Only the genuinely missing
checks live here, with independent reference calculations where possible.
"""

from __future__ import annotations

import unittest

import design_auditor as da


def _independent_wcag_ratio(fg_hex: str, bg_hex: str) -> float:
    """WCAG 2.2 formula written out separately from the implementation."""
    def linear(channel: int) -> float:
        c = channel / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    def luminance(h: str) -> float:
        r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
        return 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b)

    l1, l2 = sorted((luminance(fg_hex), luminance(bg_hex)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


class TestColorMathSupplements(unittest.TestCase):
    def test_mid_range_contrast_matches_independent_wcag_formula(self) -> None:
        expected = _independent_wcag_ratio("#777777", "#FFFFFF")
        fg = da.parse_color("#777777")[:3]
        bg = da.parse_color("#FFFFFF")[:3]
        self.assertAlmostEqual(da.wcag_contrast_ratio(fg, bg), expected, places=6)
        # 4.48:1 is just below the 4.5:1 AA threshold for normal text.
        self.assertLess(expected, 4.5)
        self.assertFalse(da.evaluate_contrast("#777777", "#FFFFFF")["wcag_2_2"]["pass_aa"])

    def test_pure_channel_contrast_constants(self) -> None:
        black = (0.0, 0.0, 0.0)
        for hex_color in ("#FF0000", "#00FF00", "#0000FF"):
            with self.subTest(color=hex_color):
                got = da.wcag_contrast_ratio(da.parse_color(hex_color)[:3], black)
                self.assertAlmostEqual(got, _independent_wcag_ratio(hex_color, "#000000"), places=6)
        # Red-on-black follows directly from the WCAG luminance constant 0.2126.
        self.assertAlmostEqual(da.wcag_contrast_ratio(da.parse_color("#FF0000")[:3], black), (0.2126 + 0.05) / 0.05, places=4)

    def test_cvd_achromatic_invariance(self) -> None:
        gray = (0.5, 0.5, 0.5)
        for deficiency in ("protanopia", "deuteranopia", "tritanopia"):
            with self.subTest(cvd=deficiency):
                r, g, b = da.simulate_cvd_srgb(gray, deficiency)
                self.assertAlmostEqual(r, g, places=5)
                self.assertAlmostEqual(g, b, places=5)

    def test_cvd_normal_vision_path_is_identity(self) -> None:
        colors = ["#0072B2", "#E69F00"]
        rep = da.evaluate_palette(colors, mode="categorical")
        c0, c1 = (da.parse_color(c)[:3] for c in colors)
        self.assertEqual(rep["vision_checks"]["normal"]["min_oklab_delta_e"], round(da.oklab_delta_e(c0, c1), 4))

    def test_machado_matrix_rows_conserve_energy(self) -> None:
        for name, matrix in da.MACHADO_CVD_MATRICES.items():
            for row in matrix:
                with self.subTest(cvd=name, row=row):
                    self.assertAlmostEqual(sum(row), 1.0, places=4)


if __name__ == "__main__":
    unittest.main()
