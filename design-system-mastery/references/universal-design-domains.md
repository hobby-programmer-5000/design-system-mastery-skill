# Universal 12-Domain Design System Playbook

Design systems govern far more than SaaS dashboards. Every medium imposes physical, ergonomic,
cognitive, accessibility, and production constraints. Identify the active domain(s) below and
enforce their craft rules before drawing a single component.

---

## Domain 1: Web Design (Editorial, Marketing, Commerce, Creative, Public)

- **Differentiate by genre (never apply one SaaS template to all five):**
  - **Editorial / Publishing:** Generous reading margins, narrow body measure (`60–72ch` Latin;
    `30–40` CJK characters), serif/grotesque contrast, clear byline/dateline/caption hierarchy,
    pull-quotes anchored to column grids, print-inspired vertical rhythm.
  - **Marketing / Brand Storytelling:** Product evidence above the fold (real UI, physical photo,
    or live widget rather than abstract blobs), asymmetric pacing, crisp single-focus CTA, honest
    technical proof.
  - **E-Commerce:** Neutral non-competing product photography canvas, `tabular-nums` pricing and
    stock states, persistent cart feedback, **zero dark patterns** (Gray et al., 2018; 2024 CHI
    unified dark patterns ontology: ban confirmshaming, nagging, obstruction/roach-motel, sneaking,
    forced action, and deceptive urgency).
  - **Creative / Interactive / WebGL:** Reserve shaders/motion for narrative signature moments;
    preserve fallback semantics, contrast overlays, and `prefers-reduced-motion` parity.
  - **Public / Government Web:** Universal access first (USWDS, GOV.UK, France DSFR, Korea KRDS,
    Japan DADS): progressive enhancement, plain language, clear multi-step form indicators,
    printable summaries, zero decorative friction.
- **Technical & Accessibility Web Hygiene (WebAIM Million 2026 + WCAG 2.2):**
  - Close all six categories driving **96%** of automated WCAG 2 errors: WCAG 2.2 AA/AAA contrast,
    meaningful `<img>` `alt` (or `alt=""` if decorative), explicit `<label for>` / `aria-label` on
    every form control, non-empty accessible names on `<a>` and `<button>`, and `<html lang="...">`.
  - Semantic landmarks (`header`, `nav`, `main`, `aside`, `footer`), skip-to-main link, single
    `<h1>` with non-skipped heading hierarchy, never lock pinch-zoom (`user-scalable=no` banned),
    never set positive `tabindex > 0`, fluid `clamp()` typography, intrinsic CSS Grid / Subgrid /
    Container Queries, and stable skeleton dimensions preventing CLS.

---

## Domain 2: Product UI/UX & Cross-Platform Applications (Web Apps, Mobile)

- **Ergonomics, Vision & Cognitive Laws:**
  - **Fitts's Law (Fitts, 1954) & WCAG 2.2 SC 2.5.8 / 2.5.5:** Minimum interactive target
    `24×24 CSS px` (WCAG 2.2 AA SC 2.5.8 legal floor) and **`44×44pt` / `48×48dp`** comfortable
    touch target (WCAG AAA SC 2.5.5, Apple HIG, Material 3, KRDS) with `>= 8px` target separation;
    place frequent mobile actions in the natural bottom thumb zone.
  - **Focus Visibility (WCAG 2.2 SC 2.4.11 & 2.4.13):** Sticky headers/banners must never fully
    obscure a focused control (`scroll-margin-top` required; SC 2.4.11 AA). Focus indicators should
    provide at least a `2px` perimeter at `>= 3:1` contrast (SC 2.4.13 AAA best practice).
  - **WAI-ARIA Authoring Practices Guide (APG):** Implement exact APG keyboard and ARIA contracts
    for composite widgets (roving `tabindex` in tabs/menus/toolbars, `Esc` + focus return in
    dialogs, combobox `aria-expanded`/`aria-activedescendant`, live regions for async status).
  - **Hick-Hyman Law (Hick, 1952) & Cognitive Load (Sweller, 1988):** Limit top-level navigation
    (`<= 5` mobile tabs, `<= 7` desktop sections); use progressive disclosure.
  - **Usability & UX Evaluation (Nielsen, 1994; Laugwitz et al., 2008 UEQ):** Visible system status,
    undoable destructive actions, inline validation adjacent to inputs, balanced pragmatic and
    hedonic quality.
  - **Reading Science (Legge & Bigelow, 2011; Wallace et al., 2022):** Maintain fluent angular
    x-height (`0.2°–2.0°` visual angle; roughly `16px+` body at typical desktop distance) and allow
    text zoom (`200%` without horizontal scrolling) and user font/density preferences because no
    single typeface maximizes reading speed for every person.
  - **Aesthetic-Usability Effect (Kurosu & Kashimura, 1995; Tractinsky et al., 2000):** Visual
    order builds perceived trust, **never** excuse broken usability or deceptive UX.
- **State Completeness Matrix:** Every interactive component MUST specify `default`, `hover`,
  `active/pressed`, `focus-visible`, `disabled`, `loading`, `selected`, `error`, `empty`, and
  `overflow` (long strings, 0 items, 10,000 items, CJK/German 2× expansion).

---

## Domain 3: Native Desktop Programs, Pro Tools & IDEs

Web-landing-page spacing (`p-8`, 24px body fonts, sprawling marketing cards) ruins desktop tools.

- **Platform Fidelity:** Respect native OS architecture: Linux GNOME HIG / Libadwaita (open CC
  BY-SA; header bars, adaptive split views), Windows Fluent 2 (MIT; command bars, Mica/Acrylic),
  macOS HIG (menu bar, vibrancy sidebars, `Cmd` shortcuts).
- **High-Density Ergonomics (JetBrains Int UI & VS Code UX Guidelines):**
  - Compact 4px base grid, 12–13px UI chrome typography, 13–14px monospace editor/data font.
  - Progressive disclosure of tool windows; keep primary canvas (code, timeline, canvas, ledger)
    at `>= 70%` of viewport area.
  - **Keyboard-first workflow:** Command Palette (`Cmd/Ctrl+K` or `Shift+Shift`), discoverable
    shortcut hints, full arrow/tab traversal, deterministic focus restoration after modals.
  - **Zero Surprise State:** Persist window bounds, panel splits, scroll positions, and dirty-file
    indicators cleanly.

---

## Domain 4: Command-Line (CLI) & Terminal UI (TUI) Design

Software without a browser still requires a rigorous design system (`clig.dev` + `no-color.org`):

- **Stream Discipline:** Primary machine-readable output goes exclusively to `stdout`; prompts,
  progress indicators, warnings, and errors go strictly to `stderr` so pipelines (`cmd | jq`) never
  break.
- **Color & Accessibility:** Honor `NO_COLOR` (non-empty disables color regardless of value),
  `TERM=dumb`, `--no-color`, and non-TTY detection (`isatty()`). Never encode state by color alone;
  pair color with clear prefixes (`[PASS]`, `[WARN]`, `[FAIL]`, `+`/`-`). Stick to the base 16
  ANSI palette so user terminal themes remain legible.
- **Hierarchy & Affordance:** Scannable `-h`/`--help` structured as Synopsis → Common Examples →
  Options → Exit Codes. Every error states: (1) what failed, (2) why, and (3) the exact next
  command to recover.
- **TUI Layout Discipline:** Prefer clean Unicode box-drawing (`─ │ ┌ ┐ └ ┘`) or minimal aligned
  whitespace tables over heavy ASCII noise; support arrow/`vim` navigation, `?` help overlay,
  `q`/`Esc` exit, and clean `80-column` degradation.

---

## Domain 5: Spatial / XR, Wearable & Safety-Critical HMI (Automotive, Medical, Industrial)

- **Spatial Computing / XR (Kramida, 2016 *IEEE TVCG*; visionOS HIG):**
  - Mitigate **Vergence-Accommodation Conflict (VAC)** (Kramida, 2016) by anchoring interactive
    reading panels near the optical comfort focal zone (~1.5–2.0m) rather than extreme close z-depths.
  - Design for eye-gaze + pinch ergonomics: generous hit targets (`>= 60pt` angular equivalent),
    subtle gaze hover feedback, curved/angled panels facing the viewer, adaptive materials matching
    ambient lighting.
- **Wearables (Watch):** Glanceable single-purpose screens readable in `< 2` seconds; high-contrast
  dark canvas; 1–2 primary actions max; rotary/crown navigation support.
- **Safety-Critical HMI (ISO 9241-110 / 9241-112, Automotive, Medical, Aviation):**
  - Glance time `< 2s` for operational controls; zero ambiguous icon-only critical alerts; automatic
    day/night polarity switching; redundant coding (shape + position + text + color + audio/haptic);
    explicit confirmation or physical detent for hazardous/irreversible actions.

---

## Domain 6: Game UI, HUD & Diegetic Interface Design

- **Diegesis Taxonomy (Fagerholt & Lorentzon, 2009):** Intentionally select per HUD element:
  - *Diegetic* (in-world physical readout) for immersion.
  - *Non-diegetic* (screen-space overlay) when reaction speed and clarity override lore.
  - *Spatial* (anchored in 3D world space) and *Meta* (screen-edge damage vignette).
- **Sightline & Noise Budget:** Keep the central 40% gameplay viewport unobstructed; anchor
  persistent HUD to screen perimeter with TV overscan safe margins (`>= 5%`).
- **Input & Accessibility (Game Accessibility Guidelines):** Design simultaneously for gamepad
  (explicit spatial focus ring, shoulder-button tabs, no hover-only tooltips), keyboard/mouse, and
  touch. Provide scalable subtitles/UI (`100–150%`), high-contrast text backplates, and CVD-safe
  enemy/ally coding (shape + icon + pattern, never red-vs-green alone).

---

## Domain 7: Data Visualization & Information Design

- **Perceptual Encoding Order (Cleveland & McGill, 1984; Heer & Bostock, 2010 *CHI '10*):**
  1. Position along a common aligned scale (most accurate: bar, dot, line charts)
  2. Position on unaligned scales (small multiples)
  3. Length, direction, angle (avoid pie/donut unless `<= 3` simple part-to-whole shares)
  4. Area / Volume / Color saturation (lowest precision; reserve for broad heatmaps/choropleths)
- **Validation & Chart Selection (Munzner, 2009 *IEEE TVCG*; FT Visual Vocabulary):** Validate at
  all four nested levels (domain problem → data/task abstraction → visual encoding/interaction →
  algorithm). Pick chart forms strictly by relationship (*Deviation*, *Correlation*, *Ranking*,
  *Distribution*, *Change over Time*, *Magnitude*, *Part-to-Whole*, *Spatial*, *Flow*).
- **Scientific Color & CVD Integrity (Crameri et al., 2020 *Nature Comms*; Machado et al., 2009):**
  - Ban rainbow/jet colormaps; use perceptually uniform, lightness-monotonic sequential ramps
    (`Viridis`, `Cividis`, `Batlow`, single-hue OKLCH ladders) and neutral-midpoint diverging ramps.
  - Limit categorical series to `<= 6–8` CVD-verified hues (Okabe-Ito or OKLCH verified via
    `design_auditor.py check-palette`) and group tail categories as "Other".
- **Visual Integrity (Tufte; IBM Carbon DataViz):** Maximize data-ink ratio, strip 3D bevels and
  heavy gridlines, start bar chart baselines at zero, label series directly, and pair every chart
  with an informative takeaway title, explicit units, time window, and source.

---

## Domain 8: Brand Identity, Graphic & Flexible Visual Systems

- **System Over Static Logo (HfG Ulm / Otl Aicher; Martin Lorenz *Flexible Visual Systems*):**
  A brand identity is a generative grammar (grid rules, form language, typography, color proportions
  such as 60/30/10, art direction, motion temperament), not a lone mark.
- **Dieter Rams's Functional Discipline (*Weniger, aber besser*):** Honest materials, timeless
  proportions, thoroughness down to edge cases (favicons, receipts, invoices, empty states, OG
  cards, stamps).
- **Logo Construction Standards:** Design first in pure 1-color monochrome (`#000` on `#FFF` and
  inverted) before adding color. Verify legibility at `16×16px` (favicon), monochrome print, and
  environmental scale. Define optical clearspace (`x`-unit grid) and explicit misuse rules.

---

## Domain 9: Print, Editorial Books, Packaging & Environmental Wayfinding

- **Print & Editorial Grids (ISO 216 / DIN 476; Müller-Brockmann; Bringhurst):**
  - Respect $\sqrt{2}:1$ ISO paper proportions (A4, A5, B5) and binding geometry (inner gutter
    accounts for spine curvature; wider outer/bottom margins for grip).
  - Lock a baseline grid so facing pages align across columns; set body text at `9–11pt` with
    `125–145%` leading; prevent widows, orphans, and hyphenation ladders (`> 2` consecutive).
  - Production prepress: `300 DPI` raster assets, CMYK + named spot inks, rich black (`C40 M30 Y30
    K100` for large fills, pure `K100` for small body type to prevent misregistration), and
    `>= 3mm` (`0.125in`) bleed past trim marks.
- **Packaging Design Systems:** Build directly on the manufacturer's vector **dieline** (separate
  non-printing layers for cut, crease/fold, glue flap, safety zone); establish front-of-pack
  hierarchy readable from `1.5–2m` retail shelf distance; use tactile finishes purposefully.
- **Environmental Signage & Wayfinding (Vignelli NYCTA; Otl Aicher Munich '72; ISO 7001; DIN 1450):**
  - Flush-left alignment with directional arrows pinned to their respective edge.
  - Open-counter typefaces compliant with **DIN 1450** legibility rules; universal **ISO 7001**
    pictograms; pedestrian cap-height rule of thumb `~25mm` per `10m` viewing distance.

---

## Domain 10: Presentations, Technical Documentation & Architecture Diagrams

- **Presentations / Slide Decks (Assertion-Evidence Model, Michael Alley):**
  - Replace vague topic titles ("Q3 Architecture") with a 1–2 line **declarative assertion**
    ("Moving to 3-tier DTCG tokens cut theme regressions by 62%").
  - Fill the slide body with **visual evidence** (one focused chart, diagram, screenshot, or photo)
    instead of bullet walls. Minimum `20–24pt` body copy, `>= 30%` open canvas, consistent master grid.
- **Technical Documentation Architecture (Diátaxis, Daniele Procida):**
  - Strictly separate the 4 reader intents: **Tutorials** (learning + doing), **How-to Guides**
    (working + doing), **Reference** (working + knowing), and **Explanation** (learning + knowing).
- **Software & System Diagrams (C4 Model, Simon Brown):**
  - Never mix abstraction levels in one view: separate **Level 1 Context**, **Level 2 Container**,
    **Level 3 Component**, and **Level 4 Code**. Label every arrow with active verb + protocol,
    align nodes on an invisible grid, limit palette to 2–3 semantic roles, and include a legend.

---

## Domain 11: Motion, Sound & Haptic Design Systems

- **Physics-Based Motion (Material 3 Expressive & Platform HIGs):**
  - Use calibrated **spring tokens** split into *spatial springs* (movement/layout morphing) and
    *effects springs* (opacity/color shifts: critically damped, zero overshoot).
  - Animate only GPU-composited properties (`transform`, `opacity`, `clip-path`); keep UI
    micro-transitions fast (`120–280ms` settle); honor `prefers-reduced-motion: reduce` by switching
    spatial motion to crisp cross-fades or instant state changes.
- **Sound & Sonic Systems (Earcons, Brewster et al., 1993 *CHI '93*):**
  - Design short, harmonically coherent audio cues with distinct pitch/rhythm contours; always
    respect OS silent switches and never rely on sound alone for critical feedback.
- **Haptic Systems:** Map intensity/sharpness strictly to physical semantics (light detent tick,
  medium snap impact, distinct double/triple pulse for error vs. success); never spam haptics.

---

## Domain 12: Iconography, Illustration, HTML Email & Microcopy

- **Iconography Systems:** Integer pixel grid (`16px`, `20px`, `24px`) with consistent live area +
  optical trim padding (`20px` live inside `24px` box so circles, squares, and triangles match
  visual mass). Lock one stroke width (`1.5px` or `2px`), cap/join style, and corner radius; mirror
  directional icons for RTL; add `aria-hidden="true"` on decorative inline `<svg>` or `role="img"` +
  `aria-label`/`<title>` on meaningful icons.
- **Illustration & Art Direction:** Avoid plastic generic AI stock art. Lock an explicit art
  direction (3–4 token palette, consistent line weight/texture, authentic real-world scenes or crisp
  technical linework).
- **HTML Email Design Systems (`Can I email` Constraints):**
  - Constrain width (`600–640px`), single-column mobile resilience, table-safe structural fallbacks
    for Outlook/Word engines, system font stacks with webfont fallbacks, inline critical CSS, and
    defensive Dark Mode (`color-scheme: light dark`, solid padded backdrops for transparent logos,
    mid-tone accents surviving forced inversion).
- **UX Writing & Microcopy:** Treat language as a first-class design token (voice, emotional-context
  tone matrix, verb-noun action labels, specific error recovery). Verify all visible UI copy via
  `design_auditor.py audit-copy`.
