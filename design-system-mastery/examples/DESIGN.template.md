# DESIGN.md — Project Design System Contract

> Complete this pre-commit contract **before** writing markup, CSS, tokens, slides, charts, or
> visual assets. Validate with `design_auditor.py audit-brief DESIGN.md`.

## 1. Domain & Viewing Context
- **Primary Discipline(s):** `<Web Editorial | SaaS App | Native Desktop/IDE | CLI/TUI | Spatial/XR | Game HUD | DataViz | Brand/Print/Packaging | Slide Deck | Diagram | Email>`
- **Audience & Task:** `<Who uses this artifact, under what pressure, and what job must succeed?>`
- **Physical / Device Context:** `<Desktop 1440px, Mobile 390px, 80-col terminal, A4 CMYK print, 2m XR focal plane, 1.5m shelf distance>`
- **Locale & Script(s):** `<e.g., ko-KR + en-US (KLREQ keep-all) | ja-JP (JLREQ) | ar-SA (RTL ALREQ)>`

## 2. Visual Thesis (Specific & Testable — No Generic Adjectives)
- **Material & Tone:** `<e.g., Warm archival newsprint paper with ink hairline rules and vermilion data markers — avoid "modern/clean/sleek">`
- **Reference Lineage:** `<e.g., Swiss 12-column editorial grid + GOV.UK form clarity + Carbon tabular density>`
- **Signature Restraint:** `<What single memorable structural or typographic choice makes this unmistakably ours?>`

## 3. Anti-Slop Banlist (Explicit Prohibitions)
- No indigo/violet-to-cyan gradients or floating ambient neon blobs.
- No centered-hero + 3 identical `rounded-2xl shadow-lg` feature cards.
- No unmodified `Inter`-only typography or gradient-clipped display headlines.
- No emoji used as functional UI icons (`🚀`, `✨`, `⚡`).
- No hardcoded raw colors outside W3C DTCG semantic tokens.
- No hollow AI marketing copy (all visible text verified via `anti-slop-editor`).

## 4. Color Palette & Contrast Targets (OKLCH / DTCG `2025.10`)
- **Canvas (`color.surface.canvas`):** `<e.g., #FAF8F5 / oklch(0.98 0.006 85)>`
- **Raised Surface (`color.surface.raised`):** `<e.g., #F2EFE9 / oklch(0.95 0.008 85)>`
- **Primary Ink (`color.ink.primary`):** `<e.g., #1C1917 / oklch(0.22 0.008 60)>` — WCAG >= 4.5:1, APCA `|Lc|` >= 75
- **Muted Ink (`color.ink.muted`):** `<e.g., #57534E / oklch(0.45 0.008 60)>` — WCAG >= 4.5:1, APCA `|Lc|` >= 60
- **Accent (`color.accent.primary`):** `<e.g., #B83A1D / oklch(0.52 0.16 32)>` — WCAG >= 4.5:1 on canvas
- **Dark Mode / Print CMYK Spec:** `<Specify tinted dark surface L=0.15–0.19 or CMYK + 3mm bleed>`

## 5. Typography & Script Hierarchy
- **Display Face:** `<e.g., Source Serif 4 / Noto Serif KR>` — tight tracking (`-0.025em`), `text-wrap: balance`
- **Body / UI Face:** `<e.g., IBM Plex Sans / Pretendard>` — line-height `1.55` (Latin) / `1.65` (CJK), `word-break: keep-all`
- **Monospace / Data Face:** `<e.g., IBM Plex Mono>` — `font-variant-numeric: tabular-nums` on all numeric data
- **Type Scale Ratio:** `<e.g., 1.250 Major Third, fluid clamp() headings, 16px body base>`

## 6. Layout Geometry & Spatial Rhythm
- **Grid System:** `<e.g., 12-col asymmetric 4/8 split, 4px/8px spacing tokens, max body measure 66ch>`
- **Elevation Strategy:** `<Hairline 1px borders + surface steps; zero gratuitous drop shadows>`
- **Density Mode:** `<Editorial generous | Balanced product | High-density IDE/table>`

## 7. Accessibility, Interaction & Motion Constraints
- **Keyboard & Focus:** Mandatory `:focus-visible` `2px` outline with `>= 3:1` contrast; full Tab/Arrow/Esc navigation.
- **Touch / Pointer Targets:** Minimum `44×44px` (`48×48dp` mobile) with `>= 8px` spacing.
- **Motion Physics:** Calibrated spatial/effects springs (`120–260ms`); compositor-only properties (`transform`, `opacity`); mandatory `prefers-reduced-motion: reduce` override.

## 8. Voice & Microcopy Rules
- **Tone:** `<Direct, concrete, active verb-noun controls; zero filler superlatives>`
- **State Copy:** Explicit templates for empty states, inline validation errors, loading indicators, and recovery actions.
