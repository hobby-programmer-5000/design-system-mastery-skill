# DESIGN.md: Multi-Domain Anti-Slop Showcase Contract

## 1. Domain & Viewing Context
- **Primary Disciplines:** 8 live-rendered comparative specimens spanning all 12 disciplines of `design-system-mastery`:
  1. Web Editorial & Print Grid (Domains 1, 9)
  2. Native Desktop IDE & Pro Tool UI (Domains 2, 3)
  3. CLI & TUI Terminal Interface with `NO_COLOR=1` toggle (Domain 4)
  4. Data Visualization & Information Design (Domain 7)
  5. Brand Identity Grid, Packaging Dieline (CMYK/3mm bleed) & NYCTA/Munich '72 Wayfinding Signage (Domains 8, 9)
  6. Assertion-Evidence Presentation Slide & C4 Level 2 Container Diagram (Domain 10)
  7. ISO 9241 Automotive Cluster HMI (Day/Night polarity) & Tactical Diegetic Game HUD (Domains 5, 6)
  8. Multilingual Arabic RTL (`ALREQ`) + Japanese (`JLREQ`) + Material 3 Expressive Motion Spring Comparator + Before/After AI Slop Strip (Domains 11, 12)
- **Audience & Task:** Product designer / engineer qualitatively auditing visual craft, domain fidelity, accessibility, and absence of AI slop across radically different design mediums.
- **Physical / Device Context:** Antigravity standalone artifact side pane (900–1440px desktop, responsive down to 390px mobile), respecting host light/dark shell theme around medium-accurate specimen stages.
- **Locale & Scripts:** Primary `ko-KR` + `en-US` (`word-break: keep-all`), plus authentic `ja-JP` (`line-break: strict`) and `ar-SA` (`dir="rtl"`, CSS logical properties).

## 2. Visual Thesis
- **Material & Tone:** Museum-grade typographic specimen catalog. Outer navigation chrome stays quiet, monochrome, and hairline-ruled so each of the 8 inner domain specimens expresses its own authentic physical or digital material (warm archival newsprint, high-density graphite IDE, raw phosphor terminal, technical vector chart paper, matte kraft packaging dieline, enamel transit sign, high-glare automotive cluster, tactile game HUD).
- **Reference Lineage:** Swiss International Typographic Style (Müller-Brockmann), IBM Carbon 2x Grid, JetBrains Int UI, `clig.dev`, Edward Tufte & Financial Times Visual Vocabulary, Vignelli NYCTA & Otl Aicher Munich '72, Michael Alley Assertion-Evidence, Simon Brown C4 Model, and KRDS/KLREQ/JLREQ/ALREQ.
- **Signature Restraint:** Zero shared SaaS card templates across specimens; every specimen uses distinct density, typography pairing, grid geometry, and interactive domain verification controls.

## 3. Anti-Slop Banlist
- No indigo/violet-to-cyan gradients, neon blur orbs, or gratuitous glassmorphism cards (except inside the explicitly labeled "Before: AI Slop" negative example box).
- No centered-hero + 3 identical `rounded-2xl shadow-lg` feature cards.
- No unmodified `Inter`-only font stack or gradient-clipped display headlines.
- No emoji used as functional UI icons (strictly crisp inline SVG geometry).
- No pure `#000000` on `#FFFFFF` halation pairs on digital UI surfaces.
- No hollow AI marketing slogans; all copy passes `design_auditor.py audit-copy`.

## 4. Color Palette & Contrast Targets (OKLCH / W3C DTCG 2025.10)
- **Editorial Paper & Ink:** Canvas `#FAF7F0` (`oklch(0.976 0.010 85)`), Raised `#F1ECE1`, Primary Ink `#181614` (WCAG >= 16:1, APCA `|Lc|` >= 100), Muted Ink `#59534B` (WCAG >= 7:1, APCA `|Lc|` >= 75), Vermilion Accent `#A8321A` (WCAG >= 6:1).
- **Native IDE Graphite:** Base `#141619`, Panel `#1C1F24`, Border `#2D323A`, Ink `#E6E8EC` (WCAG >= 14:1), Muted `#9BA3B0` (WCAG >= 7:1), Amber `#D99B26`.
- **DataViz Colorblind-Safe Categorical:** Ink Blue `#005F8F`, Vermilion `#B83B19`, Pine Teal `#0D735E`, Ochre `#8C5E00` (all verified >= 4.5:1 against chart paper).
- **Print/Packaging & Wayfinding:** CMYK breakdown badges + `3mm` red bleed indicator + NYCTA signal black `#141413` with Swiss white `#F4F3EF` and transit line identity circles.

## 5. Typography & Script Hierarchy
- **Editorial Display:** `"Noto Serif KR", "Batang", "Georgia", serif` (tight tracking `-0.025em`, `text-wrap: balance`).
- **UI & Korean Body:** `"Pretendard", "IBM Plex Sans KR", "Malgun Gothic", "Apple SD Gothic Neo", sans-serif` (`word-break: keep-all`, line-height `1.62`).
- **IDE, CLI & Numeric Data:** `"JetBrains Mono", "Cascadia Code", "Consolas", ui-monospace, monospace` (mandatory `font-variant-numeric: tabular-nums` on every metric, table, speedometer, and timestamp).
- **Japanese & Arabic Specimens:** `lang="ja"` with `line-break: strict` and Mincho/Gothic pairing; `lang="ar" dir="rtl"` with expanded `1.8` line-height for diacritics and zero positive letter-spacing.

## 6. Layout Geometry & Spatial Rhythm
- **Grid System:** Asymmetric 12-column editorial grid for Specimen 01; 4px compact multi-pane IDE grid (`>= 70%` primary canvas) for Specimen 02; 80-column monospace flow for Specimen 03; Carbon 2x Grid alignment for Specimen 04; 16:9 Assertion-Evidence slide canvas for Specimen 06.
- **Elevation Strategy:** Stepped surface luminance and crisp `1px` structural hairline borders; zero decorative box shadows.
- **Density Modes:** Domain-matched (generous editorial measure `60ch` vs. dense 12px IDE chrome vs. 2-second glanceable automotive cluster).

## 7. Accessibility, Interaction & Motion Constraints
- **Keyboard & Focus:** Full tab-list keyboard support (ArrowLeft/ArrowRight/Home/End) and high-contrast `2px` `:focus-visible` outline (`>= 3:1` contrast) on every interactive tab, toggle, and motion trigger.
- **Touch / Pointer Targets:** All tabs and interactive toggles sized >= 36–44px with clear hit spacing.
- **Motion Physics:** Interactive spring comparator using compositor-only `transform` and `opacity`; mandatory `@media (prefers-reduced-motion: reduce)` override collapsing spatial translations to opacity fades.

## 8. Voice & Microcopy Rules
- **Tone:** Technical curator register in Korean with exact international terminology. Active verbs, real domain numbers, zero marketing fluff.
- **Verification:** All prose, markup, and tokens checked via `design_auditor.py` (`audit-copy`, `audit-code`, `audit-tokens`, `audit-brief`).
