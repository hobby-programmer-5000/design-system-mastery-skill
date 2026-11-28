# Cross-Disciplinary Anti-AI-Slop Taxonomy & Remediation Matrix

Empirical mechanisms behind AI design slop, concrete tell-tale signatures across digital, software,
print, data, brand, and presentation mediums, and deterministic fixes grounded in HCI research and
global design craft.

---

## 1. Why Models Produce Design Slop (Empirical Mechanisms)

LLM-generated design artifacts suffer from **distributional convergence**—models collapse toward
the highest-probability median of scraped web templates, Tailwind starter kits, stock pitch decks,
and generic marketing copy. Peer-reviewed evidence across domains confirms the same structural trap:

- **Individual floor rises, collective variance collapses:** Doshi and Hauser (2024) demonstrated in
  *Science Advances* that generative AI raises baseline individual output quality while sharply
  shrinking collective diversity across outputs.
- **Ideation homogenization:** Anderson et al. (2024) measured systematic semantic and structural
  homogenization when humans ideate with LLMs.
- **Web vibe-coding convergence:** Shin et al. (2026) analyzed lay creators building websites via
  natural-language prompting and documented convergence onto identical grid skeletons, safe palettes,
  and generic SaaS idioms—recommending **productive friction** (forcing deliberate pre-commit
  decisions) to break convergence.
- **Cultural flattening:** Default training priors bias output toward Western Silicon Valley SaaS
  conventions, erasing regional typography rules (Korean Hangul word-keeping, Japanese *Ma* and
  *kinsoku*, Swiss/German modular rationalism, Arabic RTL structural gravity).
- **Stateless prompt failure:** Open-source audits of early design skills (Anthropic's
  `frontend-design`, Paul Bakaus's `impeccable`, Leonxlnx's `taste-skill`, Nutlope's `hallmark`,
  and community `unslop` harnesses) established that vague instructions ("make it modern, unique,
  never repeat yourself") fail in stateless generations. Concrete negative constraints, named
  tokens, explicit domain dialects, and mechanical post-generation linters work.

---

## 2. The Multi-Discipline Anti-Slop Catalog (40+ Tells & Replacements)

Never flag a design from one isolated trait (e.g., a purple brand color alone). Flag high-risk AI
slop when **2+ independent tell families** cluster without explicit brand justification.

### 2.1 Color, Surface & Lighting Slop (Web, Apps, Brand)

| Slop Tell | Regional / Community Name | Why It Signals Slop | Concrete Replacement |
|---|---|---|---|
| Indigo/Violet-to-Cyan gradients on `#09090B` / `#0F172A` dark slate | "Purple SaaS slop", "보라-파랑 AI 그라데이션", "紫蓝渐变 AI味", "パープル〜シアン" | Tailwind default palette prior + 2023–2025 AI startup boilerplate. | Anchor palette in subject matter (paper/ink neutrals, mineral earth tones, industrial monochrome, domain-authentic chromatic accent) defined in `OKLCH`. |
| Pure `#000000` background + pure `#FFFFFF` text or harsh neon glows | Pure-extreme contrast / halation slop | Creates optical halation on OLED screens and cheap "cyber" tropes. | Use tinted dark surfaces (`L=0.14–0.19` in OKLCH) and warm/cool off-whites (`L=0.96–0.98`); reserve high chroma strictly for small interactive accents. |
| Gratuitous glassmorphism (`backdrop-blur` + translucent white border everywhere) | "과잉 글래스모피즘", "過剰なグラスモーフィズム" | Destroys legibility over busy backgrounds and apes demo dribbble shots. | Use solid, stepped surface elevation tokens (`surface.base`, `surface.raised`, `surface.overlay`) and crisp `1px` low-opacity hairline borders. Reserve optical translucency for explicit OS materials (e.g., Apple Liquid Glass on visionOS/iOS 26+ following HIG contrast specs). |
| Ambient floating radial-gradient blobs behind hero sections | "Gradient blob wallpaper" | Visual filler masking a weak typographic hierarchy or missing product visual. | Use real product UI captures, architectural photography, structured diagrams, fine paper/film grain, or disciplined negative space (*Ma* / Swiss grid). |
| Arbitrary unharmonized hex colors hardcoded per component | Token drift / magic-color slop | Breaks dark mode, theming, and contrast consistency. | Enforce 3-tier W3C DTCG `2025.10` semantic tokens; audit contrast via WCAG 2.2 + APCA. |

### 2.2 Layout & Structural Slop (Web, UI, SaaS)

| Slop Tell | Why It Signals Slop | Concrete Replacement |
|---|---|---|
| Centered hero headline (`text-6xl` gradient text) + 2-line subtitle + pill CTA + 3 symmetric feature cards (`rounded-2xl shadow-lg`) | The single strongest fingerprint of unguided LLM landing pages globally. | Choose a deliberate layout architecture: editorial asymmetric split (40/60), left-anchored Swiss 12-column grid, full-bleed product-first canvas, sticky scrollytelling index, or dense typographic directory. |
| Card-inside-card nesting ("Boxitis" / div soup) | Compensates for poor spacing rhythm by drawing borders/shadows around every group. | Use whitespace, typographic weight, hairline dividers, and a single subtle surface step. Restrict elevated cards to discrete clickable objects or scannable records. |
| Arbitrary Tailwind/CSS spacing jitter (`p-7`, `mt-13`, `gap-[19px]`) | Indicates improvised layout rather than a spatial scale. | Lock to a 4px / 8px (or IBM 2x Grid) token scale (`space.1`..`space.16`) with consistent optical alignment. |
| Uniform Bento grid with filler stats ("99.9% uptime", "10x faster") | Cargo-culted from Apple keynotes without real narrative hierarchy. | Vary module scale by information priority; eliminate fake metrics; let primary content own visual weight. |
| Identical left-accent vertical border bars on every callout/card | Classic unguided LLM dashboard cliché. | Differentiate hierarchy through typography, surface tint, or tabular alignment; reserve left-accent bars strictly for quoted text or severity alerts. |
| Side-by-side 50/50 alternating zigzag feature blocks × 6 | Lazy repetition with zero pacing or reading arc. | Vary section cadence: overview → interactive demonstration → specification table → editorial proof → action. |

### 2.3 Typography, Iconography & Asset Slop

| Slop Tell | Why It Signals Slop | Concrete Replacement |
|---|---|---|
| Unmodified `Inter`, `Roboto`, or `Space Grotesk` for every brand regardless of domain | Maximum-likelihood font prior in React/Tailwind codebases. | Pair a purposeful display face with a readable workhorse matched to domain & script (e.g., editorial serif + neo-grotesque; IBM Plex / Pretendard / Wanted Sans / Noto Serif KR / Hiragino / Shippori Mincho / Source Han; monospace for developer tools). |
| Gradient-filled headline text (`bg-clip-text text-transparent`) or random single-word accent highlights | Cheap visual gimmick that ruins contrast and readability. | Build hierarchy through scale ratio, weight contrast, tight display tracking (`-0.02em` to `-0.04em`), optical sizing, and crisp solid ink. |
| Emoji used as functional UI icons (`🚀`, `✨`, `⚡`, `🔥`, `💡`) | Cross-OS visual inconsistency and unmistakable AI-generated checklist look. | Use one cohesive SVG icon family with locked stroke weight and optical grid (e.g., Phosphor, Lucide, Tabler, SF Symbols, Material Symbols, Carbon Icons). |
| Sparkle (`✨`) icon next to every feature button | Overused "AI magic" cliché that obscures what the button actually does. | Use verb-accurate functional icons (search, filter, generate-chart, summarize-doc) and clear labels. |
| Plastic 3D glossy blobs or hyper-smooth AI stock illustrations | Uncanny, generic, brand-destroying visual filler. | Use authentic photography, crisp technical vector diagrams, editorial ink/risograph art, or live interactive product previews. |
| Proportional digits in tables, counters, prices, and timers | Numbers jitter horizontally and fail vertical scan alignment. | Apply `font-variant-numeric: tabular-nums` (and `lining-nums`) on every numeric column, KPI, price, and clock. |
| Broken CJK wrapping (`word-break: break-all` on Korean; orphaned punctuation in Japanese/Chinese) | Western CSS defaults pasted onto East Asian text. | Enforce `word-break: keep-all; overflow-wrap: break-word;` for Korean (KLREQ) and `line-break: strict` / proper *kinsoku* & `hanging-punctuation` for Japanese/Chinese (JLREQ/CLREQ). |

### 2.4 Non-UI/UX Design Domain Slop (Programs, CLI, Charts, Slides, Print, Brand, Motion)

AI slop is **not** limited to websites. Every design discipline has its own convergent slop traps:

| Discipline | Characteristic AI Slop | Anti-Slop Engineering Standard |
|---|---|---|
| **Desktop Programs & IDEs** | Web-marketing padding (`p-8`, huge hero headers, giant cards) shoved into a desktop utility; ignored OS menus, shortcuts, and window chrome. | Honor native density, keyboard-first navigation, command palettes, compact toolbars, OS conventions (macOS HIG, Fluent 2, GNOME HIG, JetBrains Int UI), and stateful split panes. |
| **CLI & TUI Tools** | Rainbow ANSI colors, emoji banners, non-pipeable decorative boxes breaking `stdout`, ignoring `NO_COLOR` / TTY detection. | Follow `clig.dev`: separate machine data (`stdout`) from human diagnostics (`stderr`), honor `NO_COLOR` and `TERM=dumb`, use restrained semantic ANSI (dim/bold/red/yellow), support `--json` and actionable error suggestions. |
| **Data Visualization** | 3D pie charts, rainbow/jet colormaps, glowing neon area charts, dual y-axes, heavy gridlines, zero data-to-ink discipline, unlabeled direct values. | Apply Cleveland & McGill perceptual hierarchy (position > length > angle > area), Tufte's data-ink ratio, Munzner's What-Why-How, FT Visual Vocabulary, perceptually uniform colorblind-safe scales (OKLCH/Viridis/Okabe-Ito), and direct labeling. |
| **Presentation Decks** | Topic header ("Market Overview") + 6 bullet points + stock clip-art on right; cluttered gradients; 12pt unreadable tables. | Apply Michael Alley's **Assertion-Evidence** model: full-sentence takeaway headline + visual proof (chart/diagram/photo) on a clean grid; minimum 18–24pt body scale; one claim per slide. |
| **Technical Diagrams** | Unaligned spaghetti arrows, random rainbow boxes, mixed abstraction levels (AWS icons next to DB columns next to user personas). | Follow Simon Brown's **C4 Model** (Context / Container / Component / Code), orthogonal routing, restrained 2–3 semantic color roles, clear legend, and consistent typographic labels. |
| **Brand & Identity** | Generic geometric gradient swooshes, "tech-blue hexagon brain" logos, static logo slapped on unrelated templates. | Build **Flexible Visual Systems** (Martin Lorenz / HfG Ulm / Otl Aicher): rule-based grid, proportion logic, typographic voice, material rules, and scalable monochrome-first mark that survives 16px favicon AND embossed packaging. |
| **Print, Editorial & Packaging** | RGB neon colors unprintable in CMYK, zero bleed/safe margins, centered-everything flyer layouts, ignored paper grain and folding dielines. | Use ISO 216 / Swiss modular grids (Müller-Brockmann), Bringhurst line measure (45–75 chars Latin / 25–40 chars CJK), CMYK/Pantone color specs, `>= 3mm` bleed, and manufacturer dieline constraints. |
| **Game UI & HUD** | Cluttered floating mobile-app modals blocking center sightlines, low-contrast translucent text over bright gameplay, mouse-only hover assumptions. | Apply Fagerholt & Lorentzon diegesis taxonomy, clear center-screen combat sightlines, controller focus navigation, high-contrast outlines/backplates, and Game Accessibility Guidelines. |
| **Motion & Micro-interactions** | Everything fades up on scroll (`opacity: 0; translateY(20px)` on every div), sluggish linear easing, bouncing buttons on hover, ignoring `prefers-reduced-motion`. | Animate purposefully for spatial continuity and feedback using spring physics (Material 3 Expressive / Apple HIG), GPU compositor properties (`transform`, `opacity`), and mandatory `prefers-reduced-motion` fallbacks. |
| **UI Microcopy & Brand Prose** | "Supercharge your workflow", "Unlock seamless synergy", "혁신적인 차세대 올인원 플랫폼", "赋能未来", "次世代のシームレスな体験". | Delegate all copy to `anti-slop-editor`: plain active verbs, concrete user outcomes, domain-authentic terminology, zero unprompted marketing superlatives. |

---

## 3. Anti-Slop Refactoring Priority Order (`unslop` Pipeline)

When rescuing a slop-heavy design, work **deepest-first**—never polish surface shadows on a broken
grid:

1. **Pass 1 — Information Architecture & Grid:** Remove redundant wrapper cards, establish visual
   hierarchy and reading flow, break monotonous symmetric repetition, enforce a strict spacing scale.
2. **Pass 2 — Color System & Contrast:** Replace generic purple/neon gradients and magic hexes with
   named OKLCH 3-tier tokens; verify WCAG 2.2 + APCA contrast on every text and interactive state.
3. **Pass 3 — Typography & Script Craft:** Replace default Inter-only stacks with intentional domain
   type roles; fix measure (line length), line-height, tracking, `tabular-nums`, and CJK/RTL rules.
4. **Pass 4 — Components, Icons & Media:** Strip emoji icons and decorative sparkle badges; unify
   SVG stroke geometry; replace plastic placeholders with real content, diagrams, or grounded imagery.
5. **Pass 5 — Interaction, Accessibility & Motion:** Add visible `:focus-visible` rings, keyboard
   support, minimum touch/click targets (`44×44px` / `48×48dp`), purposeful spring motion, and
   `prefers-reduced-motion`.
6. **Pass 6 — Copy & Deterministic Gate:** Scrub microcopy via `anti-slop-editor`; run
   `design_auditor.py` and verify zero P0/P1 regressions.
