# Universal 12-Domain Design System Playbook

Design systems govern far more than SaaS dashboards. Every medium imposes physical, ergonomic,
cognitive, and production constraints. Identify the active domain(s) below and enforce their
non-negotiable craft rules before drawing a single component.

---

## Domain 1: Web Design (Editorial, Marketing, Commerce, Creative, Public)

- **Differentiate by genre (never apply one SaaS template to all five):**
  - **Editorial / Publishing:** Generous reading margins, narrow body measure (`60–72ch` Latin;
    `30–40` CJK characters), serif/grotesque contrast, clear byline/dateline/caption hierarchy,
    pull-quotes anchored to column grids, print-inspired vertical rhythm.
  - **Marketing / Brand Storytelling:** Product evidence above the fold (real UI, physical photo,
    or live interactive widget rather than abstract blobs), asymmetric pacing, crisp single-focus CTA,
    honest social/technical proof.
  - **E-Commerce:** Visual priority on product photography (neutral non-competing canvas), clear
    price/variant/stock legibility (`tabular-nums`), persistent cart feedback, zero dark patterns
    (confirmshaming, hidden fees, deceptive urgency; Gray et al., 2018).
  - **Creative / Interactive / WebGL:** Reserve motion/shaders for narrative signature moments;
    maintain fallback semantics, readable contrast overlays, and `prefers-reduced-motion` parity.
  - **Public / Government Web:** Brutal clarity and universal access first (GOV.UK, France DSFR,
    Korea KRDS, Japan DADS): progressive enhancement, plain language, clear form step indicators,
    printable summaries, zero decorative friction.
- **Technical Web Hygiene:** Semantic landmarks (`header`, `nav`, `main`, `aside`, `footer`),
  single `<h1>` per page with no skipped heading levels, responsive fluid type (`clamp()`),
  intrinsic layout (`CSS Grid` + `Subgrid` + Container Queries), stable skeleton dimensions to
  prevent Cumulative Layout Shift (CLS).

---

## Domain 2: Product UI/UX & Cross-Platform Applications (Web Apps, Mobile)

- **Ergonomics & Cognitive Laws:**
  - **Fitts's Law (Fitts, 1954):** Minimum touch target `44×44pt` (Apple HIG) / `48×48dp`
    (Material 3 / KRDS) with `>= 8px` target separation; anchor frequent mobile actions inside the
    natural thumb zone (bottom tab bar / bottom sheets).
  - **Hick-Hyman Law (Hick, 1952):** Limit top-level navigation choices (`<= 5` mobile tabs, `<= 7`
    desktop sections); use progressive disclosure instead of dumping every setting on screen.
  - **Cognitive Load (Sweller, 1988) & Nielsen's 10 Heuristics (Nielsen, 1994):** Visible system
    status, undoable destructive actions, inline validation near inputs (never mystery toasts),
    consistent mental models, helpful empty/loading/error states.
  - **Aesthetic-Usability Effect (Kurosu & Kashimura, 1995; Tractinsky et al., 2000):** Visual
    order builds perceived trust, **but** polish must never disguise broken usability or dark
    patterns.
- **State Completeness Matrix:** Every interactive component specification MUST define all states:
  `default`, `hover`, `active/pressed`, `focus-visible`, `disabled`, `loading`, `selected`,
  `error`, `empty`, and `overflow` (long names, 0 items, 10,000 items, CJK/German 2× string length).

---

## Domain 3: Native Desktop Programs, Pro Tools & IDEs

Web-landing-page spacing (`p-8`, 24px body fonts, sprawling marketing cards) ruins real desktop
software.

- **Platform Fidelity:** Respect native OS architecture: macOS HIG (menu bar, translucent sidebar
  vibrancy, native sheet dialogs, `Cmd` shortcuts), Windows Fluent 2 (command bars, Mica/Acrylic
  surfaces, `Ctrl` shortcuts), Linux GNOME HIG / Libadwaita (header bars, adaptive split views).
- **High-Density Ergonomics (JetBrains Int UI & VS Code UX Guidelines):**
  - Compact 4px base grid, 12–13px UI chrome typography, 13–14px monospace editor/data font.
  - Progressive disclosure of tool windows; keep primary canvas (code, timeline, canvas, ledger)
    at `>= 70%` of viewport area.
  - **Keyboard-first workflow:** Command Palette (`Cmd/Ctrl+K` or `Shift+Shift`), discoverable
    shortcut hints in menus/tooltips, full arrow/tab traversal, deterministic focus restoration
    after closing modals.
  - **Zero Surprise State:** Persist window bounds, panel splits, scroll positions, and unsaved
    dirty indicators cleanly.

---

## Domain 4: Command-Line (CLI) & Terminal UI (TUI) Design

Software without a browser still has a design system (`clig.dev` + UNIX ergonomics):

- **Stream Discipline:** Primary structured output goes exclusively to `stdout`; prompts, progress
  spinners, warnings, and errors go strictly to `stderr` so pipes (`cmd | jq`) never break.
- **Color & Accessibility:** Respect the `NO_COLOR` environment variable (`no-color.org`),
  `TERM=dumb`, and non-TTY piped detection (`isatty()`). Never encode meaning by color alone; pair
  color with prefixes (`[PASS]`, `[WARN]`, `[FAIL]`, `+`/`-`). Stick to the base 16 ANSI palette
  so user terminal themes remain legible.
- **Hierarchy & Affordance:** Scannable help output (`-h`, `--help`) with Synopsis → Common
  Examples → Options → Exit Codes. Errors must state: (1) what failed, (2) why, and (3) the exact
  next command to recover.
- **TUI Layout Discipline:** Prefer clean Unicode box-drawing (`─ │ ┌ ┐ └ ┘`) or minimal aligned
  whitespace tables over heavy ASCII noise; support `vim`/arrow keys, `?` help overlay, `q`/`Esc`
  exit, and narrow (`80-column`) terminal degradation.

---

## Domain 5: Spatial / XR, Wearable & Safety-Critical HMI (Automotive, Medical, Industrial)

- **Spatial Computing / XR (Apple visionOS HIG, Meta Horizon OS):**
  - Mitigate **Vergence-Accommodation Conflict (VAC)** by anchoring interactive reading panels near
    the optical comfort zone (~1.5–2.0m) rather than extreme close-up z-depths.
  - Design for eye-gaze + pinch ergonomics: generous hit targets (`>= 60pt` angular equivalent),
    subtle hover-highlight feedback on gaze, curved/angled windows facing the user, translucent
    adaptive materials that respect ambient room lighting.
- **Wearables (Watch):** Glanceable single-purpose screens readable in `< 2` seconds; high-contrast
  dark canvas (OLED battery & bezel blend); 1–2 primary actions max; digital crown / rotary support.
- **Safety-Critical HMI (ISO 9241-110 / 9241-112, Automotive, Medical, Aviation):**
  - Glance time `< 2s` for driving/operational controls; zero ambiguous icons without labels for
    critical alerts; high-glare luminance contrast (day/night automatic polarity switching);
    redundant coding (shape + position + text + color + audio/haptic alert); explicit confirmation
    or physical hardware detent for irreversible/hazardous actions.

---

## Domain 6: Game UI, HUD & Diegetic Interface Design

- **Diegesis Taxonomy (Fagerholt & Lorentzon, 2009):** Intentionally choose per HUD element:
  - *Diegetic* (in-world physical readout, e.g., ammo counter on weapon, cockpit gauge) for
    immersion.
  - *Non-diegetic* (screen-space overlay) when reaction speed and absolute clarity override lore.
  - *Spatial* (anchored in 3D world space, e.g., waypoint marker) and *Meta* (screen-edge damage
    vignette).
- **Sightline & Noise Budget:** Keep the central 40% gameplay viewport unobstructed; push persistent
  HUD to screen perimeter with safe-zone overscan margins (`>= 5%` for TV displays).
- **Input & Accessibility (Game Accessibility Guidelines):** Design simultaneously for gamepad
  (explicit spatial focus ring, trigger shoulder-tabs, no tiny hover-only tooltips), keyboard/mouse,
  and touch. Provide scalable subtitle/UI size (`100–150%`), high-contrast text backplates, and
  colorblind-safe enemy/ally differentiation (shape + pattern + icon, never red-vs-green alone).

---

## Domain 7: Data Visualization & Information Design

- **Perceptual Encoding Order (Cleveland & McGill, 1984; Munzner, 2009):**
  1. Position along a common aligned scale (most accurate: bar/dot/line charts)
  2. Position on unaligned scales (small multiples)
  3. Length, direction, angle (avoid pie/donut unless `<= 3` simple part-to-whole shares)
  4. Area / Volume / Color saturation (least accurate for exact values; use for broad heatmaps/maps)
- **Intent-Driven Chart Selection (Financial Times Visual Vocabulary):** Pick chart types by data
  relationship (*Deviation*, *Correlation*, *Ranking*, *Distribution*, *Change over Time*,
  *Magnitude*, *Part-to-Whole*, *Spatial*, *Flow*). Never pick a radial gauge or radar chart just
  because it looks "futuristic."
- **Visual Integrity (Tufte; IBM Carbon Data Visualization):**
  - Maximize **Data-Ink Ratio**: strip 3D bevels, heavy dark gridlines, redundant legends (prefer
    direct line/bar labels), and decorative drop shadows.
  - Always start bar chart baselines at zero (truncate y-axes only for line/dot plots with explicit
    visual breaks).
  - Use perceptually uniform colorblind-safe palettes: sequential (`Viridis` / single-hue OKLCH
    lightness ramp), diverging (neutral midpoint), categorical (`<= 6–8` distinct Okabe-Ito/OKLCH
    hues; group tail items as "Other").
  - Pair every chart with an informative takeaway title, explicit units, time window, and source.

---

## Domain 8: Brand Identity, Graphic & Flexible Visual Systems

- **System Over Static Logo (HfG Ulm / Otl Aicher; Martin Lorenz *Flexible Visual Systems*):**
  A brand identity is a generative grammar (grid rules, form language, typography, color proportions
  such as 60/30/10, photographic/illustrative art direction, and motion temperament), not a lone icon.
- **Dieter Rams's Functional Discipline (*Weniger, aber besser*):** Honest materials, timeless
  proportions, thoroughness down to edge cases (favicons, receipts, invoices, loading states, social
  OG cards, stamps).
- **Logo Construction Standards:** Design first in pure 1-color monochrome (`#000` on `#FFF` and
  inverted) before adding color. Verify legibility at `16×16px` (favicon), monochrome print/stamp,
  and billboard scale. Define optical clearspace (`x`-unit grid) and misuse examples.

---

## Domain 9: Print, Editorial Books, Packaging & Environmental Wayfinding

- **Print & Editorial Grids (ISO 216 / DIN 476; Müller-Brockmann; Bringhurst):**
  - Respect $\sqrt{2}:1$ ISO paper proportions (A4, A5, B5) and binding geometry (inner gutter
    margin accounts for spine curvature; wider outer/bottom margins for thumb grip).
  - Lock a baseline grid so facing pages align optically across columns; set body text at `9–11pt`
    with `125–145%` leading; prevent widows, orphans, and hyphenation ladders (`> 2` consecutive).
  - Production prepress: `300 DPI` raster assets, CMYK + named Pantone/spot inks, rich black
    (`C40 M30 Y30 K100` for large fills, pure `K100` for small body type to avoid misregistration),
    and `>= 3mm` (`0.125in`) bleed past trim marks.
- **Packaging Design Systems:** Build directly on the manufacturer's vector **dieline** (separate
  non-printing layers for cut, crease/fold, glue flap, and safety zone); establish front-of-pack
  hierarchy (Brand → Product Name → Variant → Net Weight/Mandatory Regulatory Info) readable from
  `1.5–2m` retail shelf distance; design tactile finishes (matte stock, deboss, foil) purposefully.
- **Environmental Signage & Wayfinding (Vignelli NYCTA; Otl Aicher Munich '72; ISO 7001; DIN 1450):**
  - Flush-left alignment with directional arrows pinned to their respective edge (left arrow on
    left, right arrow on right).
  - High-legibility open-counter typefaces compliant with **DIN 1450** spacing/stroke principles;
    universal **ISO 7001** pictograms; calculate cap-height by viewing distance (rule of thumb:
    `~25mm` cap-height per `10m` viewing distance for pedestrians).

---

## Domain 10: Presentations, Technical Documentation & Architecture Diagrams

- **Presentations / Slide Decks (Assertion-Evidence Model, Michael Alley):**
  - Replace vague topic headers ("Q3 Architecture") with a 1–2 line **declarative assertion**
    stating the exact conclusion ("Moving to 3-tier DTCG tokens cut theme bugs by 62%").
  - Fill the slide body with **visual evidence** (one focused chart, diagram, screenshot, or photo)
    instead of walls of bullets. Minimum `20–24pt` body copy, generous breathing room (`>= 30%`
    open canvas), consistent master grid.
- **Technical Documentation Architecture (Diátaxis, Daniele Procida):**
  - Strictly separate the 4 reader intents so documents never blur together:
    1. **Tutorials** (learning + doing: guided starter walkthrough)
    2. **How-to Guides** (working + doing: goal-specific recipe)
    3. **Reference** (working + knowing: dry, exact API/token/spec lookup)
    4. **Explanation** (learning + knowing: design rationale, tradeoffs, architecture)
- **Software & System Diagrams (C4 Model, Simon Brown):**
  - Never mix abstraction levels in one diagram. Separate **Level 1 Context** (users & systems),
    **Level 2 Container** (apps, APIs, DBs), **Level 3 Component** (modules), and **Level 4 Code**.
  - Label every arrow with an active verb + protocol ("Reads tokens via HTTPS/JSON"), align nodes
    on an invisible grid, limit palette to 2–3 semantic roles, and always include a compact legend.

---

## Domain 11: Motion, Sound & Haptic Design Systems

- **Physics-Based Motion (Material 3 Expressive & Apple HIG):**
  - Replace generic linear/arbitrary CSS easings with calibrated **spring tokens** split into two
    families:
    - *Spatial springs* (movement, resize, layout morphing: smooth natural settle, subtle bounce
      only when playful brand tone warrants it).
    - *Effects springs* (opacity, color shifts: critically damped, zero overshoot).
  - Animate only GPU-composited properties (`transform`, `opacity`, `clip-path`); keep UI
    micro-transitions fast (`120–280ms` equivalent settle); honor `prefers-reduced-motion: reduce`
    by switching spatial slides to crisp cross-fades or instant state changes.
- **Sound & Sonic Systems (Earcons, Brewster et al., 1993):**
  - Design short, non-fatiguing, harmonically coherent audio cues (confirmation, warning, error,
    completion) with distinct pitch/rhythm contours; always respect OS mute/silent switches and
    never rely on sound alone for critical feedback.
- **Haptic Systems:** Map tactile intensity/sharpness strictly to physical semantics (light tick
  for picker detent, medium impact for snap-to-grid, distinct double/triple pulse for error vs.
  success); never spam haptics on trivial scrolls.

---

## Domain 12: Iconography, Illustration, HTML Email & Microcopy

- **Iconography Systems:** Build on an integer pixel grid (`16px`, `20px`, `24px`) with consistent
  live area + optical trim padding (e.g., `20px` live inside `24px` box so circles, squares, and
  triangles share equal visual mass). Lock one stroke width (`1.5px` or `2px`), cap/join style, and
  corner radius across the entire set; support directional mirroring for RTL.
- **Illustration & Art Direction:** Avoid shiny, plastic generic AI stock art. Establish an
  explicit art-direction spec (limited 3–4 token palette, consistent line weight/texture, human
  proportions, authentic real-world scenes or crisp technical linework).
- **HTML Email Design Systems (`Can I email` Constraints):**
  - Constrain container width (`600–640px`), single-column mobile resilience, table-safe structural
    fallbacks for Outlook/Word rendering engines, system font stacks with webfont fallbacks, inline
    critical CSS, and defensive Dark Mode engineering (`color-scheme: light dark`, solid padded
    containers around dark transparent PNG logos, mid-tone accents that survive forced inversion).
- **UX Writing & Microcopy:** Treat language as a first-class design token (voice, tone matrix by
  emotional context, button verb-noun format, specific error recovery). Always scrub copy with
  `anti-slop-editor` before shipping.
