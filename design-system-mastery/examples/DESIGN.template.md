# DESIGN.md — Project Design System Contract

> Complete this pre-commit contract **before** writing markup, CSS, tokens, slides, charts, or
> visual assets. Validate with `python -X utf8 -B scripts/design_auditor.py audit-brief DESIGN.md`.

## 1. Domain & Viewing Context
- **Primary Discipline(s):** `<Web Editorial | SaaS App | Native Desktop/IDE | CLI/TUI | Spatial/XR | Game HUD | DataViz | Brand/Print/Packaging | Slide Deck | Diagram | Email>`
- **Audience & Task:** `<Who uses this artifact, under what pressure, and what job must succeed?>`
- **Physical / Device Context:** `<Desktop 1440px, Mobile 390px, 80-col terminal, A4 CMYK print, 2m XR focal plane, 1.5m shelf distance>`
- **Locale & Script(s):** `<e.g., ko-KR + en-US (KLREQ keep-all) | ja-JP (JLREQ) | zh-Hans (CLREQ) | ar-SA (RTL ALREQ)>`

## 2. Visual Thesis (Specific & Falsifiable — No Generic Adjectives)
- **Material & Tone:** `<e.g., Warm archival newsprint paper with 1px ink hairline rules and vermilion data markers — avoid "modern/clean/sleek">`
- **Reference Lineage:** `<e.g., Swiss 12-column editorial grid + GOV.UK form clarity + Carbon tabular density>`
- **Signature Restraint:** `<What single memorable structural or typographic choice makes this unmistakably ours?>`

## 3. Anti-Slop & Ethical UX Banlist (Explicit Prohibitions)
- No indigo/violet-to-cyan gradients or floating ambient neon blobs.
- No centered-hero + 3 identical `rounded-2xl shadow-lg` feature cards.
- No unmodified `Inter`-only typography or gradient-clipped display headlines.
- No emoji used as functional UI icons (`🚀`, `✨`, `⚡`).
- No hardcoded raw colors outside W3C DTCG `2025.10` semantic tokens.
- No deceptive dark patterns (confirmshaming, hidden fees, asymmetric opt-out; Gray et al., 2024).
- No hollow AI marketing copy (all visible text verified via `design_auditor.py audit-copy`).

## 4. Color Palette, Normative Contrast & CVD Targets (OKLCH / DTCG `2025.10`)
- **Canvas (`semantic.color.surface-canvas`):** `<e.g., #FAF8F5 / oklch(0.982 0.006 85)>`
- **Raised Surface (`semantic.color.surface-raised`):** `<e.g., #F2EFE9 / oklch(0.952 0.009 84)>`
- **Primary Ink (`semantic.color.ink-primary`):** `<e.g., #1C1917 / oklch(0.215 0.008 58)>` — Normative WCAG 2.2 `>= 4.5:1` AA (`>= 7:1` AAA); Advisory APCA `|Lc| >= 75`
- **Muted Ink (`semantic.color.ink-muted`):** `<e.g., #5C564F / oklch(0.455 0.010 62)>` — Normative WCAG 2.2 `>= 4.5:1` AA; Advisory APCA `|Lc| >= 60`
- **Accent (`semantic.color.accent-primary`):** `<e.g., #B53A1B / oklch(0.515 0.165 31)>` — Normative WCAG 2.2 `>= 4.5:1` on canvas
- **Dark Mode / Print CMYK / CVD Spec:** `<Specify tinted dark surface L=0.14–0.19, or CMYK + 3mm bleed; verify chart palette via check-palette>`

## 5. Typography & Script Hierarchy
- **Display Face:** `<e.g., Source Serif 4 / Noto Serif KR>` — tight tracking (`-0.025em`), `text-wrap: balance`
- **Body / UI Face:** `<e.g., IBM Plex Sans / Pretendard>` — line-height `1.55` (Latin) / `1.65` (CJK), `word-break: keep-all`, fluent x-height (`>= 16px`)
- **Monospace / Data Face:** `<e.g., IBM Plex Mono>` — `font-variant-numeric: tabular-nums` on all numeric data
- **Type Scale Ratio:** `<e.g., 1.250 Major Third, fluid clamp() headings, 16px body base, 200% zoom resilient>`

## 6. Layout Geometry & Spatial Rhythm
- **Grid System:** `<e.g., 12-col asymmetric 4/8 split, 4px/8px spacing tokens, max body measure 66ch>`
- **Elevation Strategy:** `<Hairline 1px borders + surface steps; zero gratuitous drop shadows>`
- **Density Mode:** `<Editorial generous | Balanced product | High-density IDE/table>`

## 7. Accessibility (WCAG 2.2 / WAI-ARIA APG) & Motion Constraints
- **WebAIM Top-6 Zero-Defect Rule:** Contrast, image `alt`, explicit form `<label>`, non-empty `<a>`/`<button>`, `<html lang="...">`.
- **Keyboard & Focus (SC 2.4.11 / 2.4.13):** Mandatory `:focus-visible` `>= 2px` outline at `>= 3:1` contrast; `scroll-margin-top` so sticky headers never obscure focus; zero positive `tabindex`.
- **Touch / Pointer Targets (SC 2.5.8 / 2.5.5):** Legal floor `24×24 CSS px` (AA), target comfort `44×44px` (`48×48dp` mobile) with `>= 8px` spacing.
- **Motion Physics:** Calibrated spatial/effects springs (`120–260ms`); compositor-only properties (`transform`, `opacity`); mandatory `prefers-reduced-motion: reduce` override.

## 8. Voice & Microcopy Rules
- **Tone:** `<Direct, concrete, active verb-noun controls; calibrated uncertainty over filler superlatives>`
- **State Copy:** Explicit templates for empty states, inline validation errors, loading indicators, and recovery actions.
