# Cross-Disciplinary Anti-AI-Slop Taxonomy & Remediation Matrix

Empirical mechanisms behind AI design slop, concrete signatures across digital, software, print,
data, brand, and presentation mediums, WebAIM Million 2026 empirical failure priorities, dark
patterns prohibitions, and deterministic fixes grounded in peer-reviewed HCI research.

---

## 1. Why Models Produce Design Slop (Peer-Reviewed Mechanics)

LLM-generated design artifacts exhibit **distributional convergence**: models collapse toward the
highest-probability median of scraped SaaS templates, starter kits, stock pitch decks, and generic
marketing copy. Peer-reviewed literature confirms the mechanism across domains:

- **Individual floor rises, collective variance collapses:** Doshi & Hauser (2024, *Science
  Advances*) showed generative AI lifts baseline individual quality while measurably reducing
  collective diversity across outputs.
- **Ideation homogenization:** Anderson, Shah, & Kreminski (2024, *C&C '24*) measured systematic
  semantic and structural homogenization during LLM-assisted creative ideation.
- **Web vibe-coding convergence & productive friction:** Shin et al. (2026, *arXiv:2603.13036*)
  documented lay creators "vibe-coding" websites converging onto identical grids, palettes, and
  SaaS idioms—recommending **productive friction** (forcing explicit pre-commit decisions such as
  `DESIGN.md`) to preserve intentional variance.
- **Generative UI vs. guideline-aware repair:** Lee et al. (2025, *arXiv:2505.15049*) and Leviathan
  et al. (2026, *arXiv:2604.09577*) showed LLMs can synthesize functional UIs end-to-end, while
  Yuan et al. (2025, *ICSE '25*, `DesignRepair`) demonstrated that dual-stream guideline-aware
  verification is required to repair real aesthetic and structural violations reliably.
- **Real-world accessibility collapse (WebAIM Million 2026):** Across 1,000,000 homepages in 2026,
  just **six automated WCAG 2 failure classes account for 96% of all errors**: low-contrast text
  (**83.9%**, rising from 79.1% in 2025), missing image `alt` (**53.1%**), missing form input
  labels (**51%**), empty links (**46.3%**), empty buttons (**30.6%**), and missing document
  language (**13.5%**). Unguided LLM UI output reproduces all six at scale unless gated.
- **Cultural & typographic flattening:** Default training priors over-index on Western SaaS
  conventions, erasing Korean word-keeping (KLREQ), Japanese *Ma* and *kinsoku* (JLREQ), Chinese
  regional Hanzi forms (CLREQ), Arabic/Hebrew logical layout (ALREQ), and individuated reading
  diversity (Wallace et al., 2022, *ACM TOCHI*).
- **Stateless prompt failure:** Open-source harnesses (`anthropics/skills`, `pbakaus/impeccable`
  Apache-2.0, `vercel-labs/agent-skills`) proved that vague instructions ("make it modern and
  unique") fail in stateless runs; explicit negative constraints, named W3C DTCG tokens, and
  deterministic post-generation linters work.

---

## 2. The Multi-Discipline Anti-Slop Catalog (45+ Tells & Replacements)

Never flag a design from one isolated trait (e.g., a purple brand hue alone). Flag high-risk AI
slop when **2+ independent tell families** cluster without an explicit brand justification.

### 2.1 Color, Surface & Lighting Slop (Web, Apps, Brand)

| Slop Tell | Regional / Community Name | Why It Signals Slop | Concrete Replacement |
|---|---|---|---|
| Indigo/Violet-to-Cyan gradients on `#09090B` / `#0F172A` dark slate | "Purple SaaS slop", "보라-파랑 AI 그라데이션", "紫蓝渐变 AI味", "パープル〜シアン" | Tailwind default palette prior + 2023–2025 AI startup boilerplate. | Anchor palette in subject matter (paper/ink neutrals, mineral tones, industrial monochrome, domain-authentic chromatic accent) defined in `OKLCH`. |
| Pure `#000000` background + pure `#FFFFFF` text or harsh neon glows | Pure-extreme halation slop | Creates optical halation on OLED screens and cheap "cyber" tropes. | Use tinted dark surfaces (`OKLCH L=0.14–0.19`) and warm/cool off-whites (`L=0.96–0.98`); reserve high chroma strictly for small accents. |
| Gratuitous glassmorphism (`backdrop-blur` + translucent white border everywhere) | "과잉 글래스모피즘", "過剰なグラスモーフィズム" | Destroys contrast over busy backgrounds and apes demo shots. | Use solid, stepped surface elevation tokens (`surface.base`, `surface.raised`, `surface.overlay`) and crisp `1px` hairline borders. |
| Ambient floating radial-gradient blobs (`blur-2xl`/`blur-3xl`) behind heroes | "Gradient blob wallpaper" | Visual filler masking a weak typographic hierarchy or missing product visual. | Use real product UI captures, architectural photography, structured diagrams, or disciplined negative space (*Ma* / Swiss grid). |
| Arbitrary unharmonized hex colors hardcoded per component | Token drift / magic-color slop | Breaks dark mode, theming, and contrast guarantees. | Enforce 3-tier W3C DTCG `2025.10` semantic tokens; audit contrast via WCAG 2.2 (normative) + APCA (advisory). |
| Non-uniform rainbow/jet chart palettes or red-vs-green status pairs | Rainbow/CVD slop (Crameri et al., 2020) | Creates false perceptual boundaries and fails for ~8% of male users with CVD. | Use perceptually uniform ramps (`Viridis`, single-hue OKLCH lightness ladder) and CVD-verified categorical palettes (`check-palette`, Okabe-Ito). |

### 2.2 Layout, Structural & Ethical UX Slop (Web, UI, SaaS)

| Slop Tell | Why It Signals Slop | Concrete Replacement |
|---|---|---|
| Centered hero headline (`text-6xl` gradient) + 2-line subtitle + pill CTA + 3 symmetric feature cards (`rounded-2xl shadow-lg`) | Strongest global fingerprint of unguided LLM landing pages. | Choose a deliberate architecture: editorial asymmetric split (40/60), left-anchored Swiss 12-column grid, product-first canvas, sticky index, or dense typographic directory. |
| Card-inside-card nesting ("Boxitis" / div soup) | Compensates for poor spacing rhythm by drawing borders/shadows around every group. | Use whitespace, typographic weight, hairline dividers, and a single subtle surface step; reserve elevated cards for discrete clickable objects. |
| Arbitrary spacing jitter (`p-7`, `mt-13`, `gap-[19px]`) | Signals improvised layout rather than a spatial scale. | Lock to a 4px / 8px (or IBM 2x Grid) token scale (`space.1`..`space.16`) with optical alignment. |
| Uniform Bento grid with fabricated stats ("99.9% uptime", "10x faster") | Cargo-culted without narrative hierarchy or factual grounding. | Vary module scale by information priority; eliminate ungrounded vanity metrics; let primary content own visual weight. |
| Identical left-accent vertical border bars on every callout/card | Classic unguided LLM dashboard cliché. | Differentiate hierarchy via typography, surface tint, or tabular alignment; reserve left-accent bars strictly for blockquotes or severity alerts. |
| Side-by-side 50/50 alternating zigzag feature blocks × 6 | Lazy repetition with zero pacing or reading arc. | Vary section cadence: overview → live demonstration → specification table → editorial proof → action. |
| Deceptive dark patterns (confirmshaming, roach-motel cancel flows, hidden costs, pre-selected consent; Gray et al., 2018, 2024) | Weaponizes visual polish against user agency and violates regulatory standards. | Equal visual prominence for accept/decline actions, transparent pricing/cancellation, explicit opt-in consent. |

### 2.3 Typography, Iconography, Accessibility & Script Slop

| Slop Tell | Why It Signals Slop | Concrete Replacement |
|---|---|---|
| Unmodified `Inter`, `Roboto`, or `Space Grotesk` solo default for every brand | Maximum-likelihood font prior in React/Tailwind corpora; ignores individuated reading science (Wallace et al., 2022). | Pair a purposeful display face with a readable script-matched body stack (open SIL OFL fonts: Newsreader, Source Serif 4, IBM Plex, Pretendard, BIZ UDPGothic, Noto, Atkinson Hyperlegible). |
| Gradient-filled headline text (`bg-clip-text text-transparent`) | Cheap gimmick that degrades contrast across variable backgrounds. | Build hierarchy via scale ratio, weight contrast, tight display tracking (`-0.02em` to `-0.04em`), optical sizing, and crisp solid ink. |
| Emoji used as functional UI icons (`🚀`, `✨`, `⚡`, `🔥`, `💡`) | Cross-OS visual inconsistency and unmistakable AI-checklist look. | Use one cohesive open-source SVG icon family with locked stroke weight and optical grid (Lucide, Phosphor, Tabler, Carbon Icons, Material Symbols). |
| Sparkle (`✨`) icon on every feature button | Overused "AI magic" cliché that obscures actual button intent. | Use verb-accurate functional icons (search, filter, export, compare) and clear labels. |
| Proportional digits in tables, KPIs, prices, and timers | Numbers jitter horizontally and break vertical scan alignment. | Apply `font-variant-numeric: tabular-nums` (and `lining-nums`) on every numeric column, KPI, price, and clock. |
| WebAIM Top-6 structural omissions (missing `alt`, unlabelled `<input>`, empty `<a>`/`<button>`, missing `<html lang>`, removed `:focus-visible`) | Causes 96% of automated web accessibility failures (WebAIM Million 2026). | Enforce all six deterministically via `design_auditor.py audit-code`; add visible `>= 3:1` `:focus-visible` rings (WCAG 2.2 SC 2.4.13) and `>= 24×24px` AA / `44×44px` AAA targets (SC 2.5.8). |
| Broken CJK/RTL typography (`word-break: break-all` on Korean; bare `lang="zh"`; physical `left`/`right` or positive `letter-spacing` on Arabic) | Western CSS defaults pasted onto non-Latin scripts. | Enforce `word-break: keep-all; overflow-wrap: break-word;` (KLREQ), `line-break: strict` (JLREQ), `lang="zh-Hans"`/`zh-Hant` (CLREQ), and CSS Logical Properties + `letter-spacing: 0` on cursive Arabic (ALREQ). |

### 2.4 Non-UI/UX Design Domain Slop (Programs, CLI, Charts, Slides, Print, Brand, Motion)

| Discipline | Characteristic AI Slop | Anti-Slop Engineering Standard |
|---|---|---|
| **Desktop Programs & IDEs** | Web-marketing padding (`p-8`, huge heroes, giant cards) shoved into a desktop utility; ignored shortcuts and window chrome. | Honor native density (4px grid, 12–13px chrome), command palettes, OS conventions (GNOME HIG, Fluent 2, macOS HIG, JetBrains Int UI), and `>= 70%` primary canvas area. |
| **CLI & TUI Tools** | Rainbow ANSI banners, decorative emoji boxes corrupting `stdout`, ignoring `NO_COLOR` / TTY detection. | Follow `clig.dev`: machine data on `stdout`, diagnostics on `stderr`, honor `NO_COLOR` and `TERM=dumb`, support `--json` and actionable recovery commands. |
| **Data Visualization** | 3D pie charts, rainbow/jet colormaps, glowing neon area charts, dual y-axes, heavy gridlines, truncated bar baselines. | Apply Cleveland & McGill / Heer & Bostock perceptual order, Tufte data-ink ratio, Munzner nested validation, FT Visual Vocabulary, Crameri/Okabe-Ito CVD-safe palettes, direct labels. |
| **Presentation Decks** | Topic header ("Overview") + 6 bullet points + clip-art on right; 12pt unreadable tables. | Apply Michael Alley's **Assertion-Evidence** model: declarative takeaway headline + visual proof on a clean grid; minimum `20–24pt` body scale; one claim per slide. |
| **Technical Diagrams** | Unaligned spaghetti arrows, rainbow boxes, mixed abstraction levels. | Apply Simon Brown's **C4 Model** (Context / Container / Component / Code), orthogonal routing, 2–3 semantic colors, verb+protocol edge labels, explicit legend. |
| **Brand & Identity** | Generic gradient swooshes, "tech hexagon brain" logos, static logo slapped on unrelated templates. | Build **Flexible Visual Systems** (Martin Lorenz / HfG Ulm / Otl Aicher): generative grid grammar, proportion logic, typographic voice, monochrome-first mark surviving 16px favicon AND print. |
| **Print, Editorial & Packaging** | Unprintable RGB neon, zero bleed/safe margins, centered-everything flyers, ignored dielines. | ISO 216 / Swiss modular grids (Müller-Brockmann), Bringhurst measure (`45–75ch` Latin / `25–40` CJK), CMYK/spot specs, `>= 3mm` bleed, manufacturer vector dielines. |
| **Game UI & HUD** | Floating mobile-app modals blocking center sightlines, low-contrast translucent text, mouse-only hover assumptions. | Fagerholt & Lorentzon diegesis taxonomy, unobstructed 40% center sightline, gamepad focus traversal, high-contrast backplates, Game Accessibility Guidelines. |
| **Motion & Micro-interactions** | Everything fades up on scroll (`translateY(20px)` on every div), `transition: all`, ignoring `prefers-reduced-motion`. | Purposeful spatial/effects springs, GPU compositor properties (`transform`, `opacity`), fast settle (`120–280ms`), mandatory `prefers-reduced-motion: reduce`. |
| **UI Microcopy & Brand Prose** | "Supercharge your workflow", "Unlock seamless synergy", "혁신적인 올인원 솔루션", "赋能行业", "次世代のシームレス". | Run `design_auditor.py audit-copy`: plain active verbs, concrete user outcomes, calibrated uncertainty (keep ranges/caveats, cut empty superlatives). |

---

## 3. Anti-Slop Refactoring Priority Order (`unslop` Pipeline)

Work **deepest-first**—never polish shadows on a broken grid:

1. **Pass 1 — Information Architecture & Grid:** Strip redundant wrapper cards, establish visual
   hierarchy and reading flow, break symmetric repetition, enforce a strict spacing scale.
2. **Pass 2 — Color System, Contrast & CVD:** Replace generic purple/neon gradients and magic hexes
   with named OKLCH 3-tier DTCG tokens; verify WCAG 2.2 (normative), APCA (advisory), and CVD
   safety (`check-palette`).
3. **Pass 3 — Typography & Script Craft:** Replace Inter-only defaults with domain/script-appropriate
   open stacks; fix measure, line-height, tracking, `tabular-nums`, and KLREQ/JLREQ/CLREQ/ALREQ.
4. **Pass 4 — Components, Icons & Media:** Strip emoji icons and sparkle badges; unify SVG stroke
   geometry; replace plastic stock filler with real content, diagrams, or grounded imagery.
5. **Pass 5 — Accessibility, Interaction & Motion:** Fix WebAIM Top-6 (`alt`, form labels, non-empty
   links/buttons, `<html lang>`), add `:focus-visible` (`>= 3:1`), verify WCAG 2.2 targets
   (`>= 24×24px` AA / `44×44px` AAA), WAI-ARIA APG keyboard support, and `prefers-reduced-motion`.
6. **Pass 6 — Copy & Deterministic Gate:** Run `audit-copy` and `audit-code` via `design_auditor.py`
   and confirm zero `P0`/`P1` findings.
