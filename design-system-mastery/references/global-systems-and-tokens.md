# Global Design Systems, W3C DTCG 2025.10 Tokens & Multilingual Engineering

Technical foundations for building platform-neutral, perceptually accurate, multilingual, and
AI-ready design systems.

---

## 1. W3C Design Tokens `2025.10` & Three-Tier Token Architecture

The W3C Design Tokens Community Group (DTCG) published its first stable specification (`2025.10`,
October 2025) across three interoperable modules: **Format Module**, **Color Module** (supporting
CSS Color 4 spaces including `oklch` and Display P3), and **Resolver Module** (multi-brand /
multi-theme alias resolution).

### 1.1 Three-Tier Token Separation (Nathan Curtis / EightShapes + DTCG)

Never bind components directly to raw hex or pixel values. Route every design decision through
three strict layers:

1. **Tier 1: Primitive (Reference) Tokens.** Context-free raw options
   (`color.stone.50`, `color.stone.900`, `color.terracotta.600`, `space.4`). Never referenced
   directly inside UI components.
2. **Tier 2: Semantic (System) Tokens.** Design intent independent of specific widgets
   (`color.surface.canvas`, `color.surface.raised`, `color.ink.primary`, `color.ink.muted`,
   `color.border.subtle`, `color.status.danger`). Swapping light/dark/high-contrast themes or
   sub-brands happens strictly by remapping Tier 2 aliases to Tier 1 primitives.
3. **Tier 3: Component Tokens (Optional, Selective).** Scoped overrides only when a component
   must diverge from global semantic rules (`button.primary.bg`, `input.border.focus`).

### 1.2 DTCG `2025.10` JSON Conventions

- Reserve `$`-prefixed keys strictly for specification metadata: `$value`, `$type`, `$description`,
  `$extensions`, `$deprecated`.
- Alias syntax uses curly-brace dot paths: `"{primitive.color.stone.900}"`.
- Declare `$type` at group level when all sibling tokens share a type to reduce verbosity.
- See [../examples/design-tokens.dtcg.json](../examples/design-tokens.dtcg.json) for a runnable
  starter file validated by `design_auditor.py audit-tokens`.

---

## 2. Color Science & Dual Contrast Engineering

### 2.1 Perceptual Color Spaces (`OKLab` / `OKLCH` & `HCT`)

- **Why HSL fails:** Two HSL colors at `L=50%` (e.g., yellow `#FFFF00` vs. blue `#0000FF`) have
  wildly different perceived luminance and contrast ratios.
- **OKLCH (Björn Ottosson, CSS Color 4):** Coordinates `L` (perceptual lightness `0–1`), `C`
  (chroma `0–0.4`), `H` (hue angle `0–360deg`). Holding `L` constant across hues yields consistent
  readability and predictable contrast ladders; dark/light mode ramps become deterministic math.
- **Google Material HCT (Hue, Chroma, Tone):** Combines CAM16 hue/chroma with CIE `L*` tone (`0–100`)
  so tone delta directly guarantees contrast (`ΔTone >= 40` ≈ WCAG 3:1, `ΔTone >= 50` ≈ 4.5:1).

### 2.2 Dual Contrast Gate: WCAG 2.2 + APCA (WCAG 3 Draft)

Use both formulas: WCAG 2.2 for legal/enterprise compliance and APCA (`Lc`) for real optical
readability across dark/light polarity and font weight/size:

| Use Case | WCAG 2.2 Minimum | APCA `|Lc|` Target | Notes |
|---|---|---|---|
| Body text (`14–16px`, weight `400`) | `>= 4.5:1` (AA) / `>= 7.0:1` (AAA) | `>= 75` (fluent reading) | Avoid pure `#000`/`#FFF` halation on OLED dark surfaces. |
| Large / UI headings (`>= 24px` or `18.66px` bold) | `>= 3.0:1` (AA) | `>= 60` (content) / `>= 45` (large headline) | Dark mode often needs slightly higher `Lc` than WCAG 2 predicts. |
| Non-text UI borders, focus rings, icons, chart series | `>= 3.0:1` (SC 1.4.11) | `>= 45` (spot/UI) | Focus ring must remain distinct against both adjacent surface and component fill. |
| Disabled states / decorative dividers | Exempt under WCAG 2.2, keep legible | `>= 30` minimum if users must read label | Never hide critical state text below readable luminance. |

Verify exact numbers with `scripts/design_auditor.py check-contrast`.

---

## 3. Multilingual Typography & Cross-Script Engineering

A global design system must respect native writing-system physics rather than pasting Latin CSS
defaults onto other scripts.

### 3.1 Script-Specific Engineering Matrix

| Script / Standard | Core Typography Rules | Required CSS / Layout Practice | Curated Font Stacks |
|---|---|---|---|
| **Latin (EN, DE, FR, ES, IT)** | Body measure `45–75ch`; display tracking `-0.02em` to `-0.04em`; body line-height `1.45–1.6`; optical sizing; curly quotes. | `font-optical-sizing: auto; text-wrap: balance;` (headings); `text-wrap: pretty;` (paragraphs); `font-variant-numeric: tabular-nums;` (data). | Editorial: Newsreader / Source Serif 4 + IBM Plex Sans / Instrument Sans. Technical: IBM Plex / Geist / Berkeley Mono. |
| **Korean (`KLREQ`, KRDS)** | Hangul syllables have dense rectangular mass; breaking mid-word ruins scan speed. Line-height needs more breathing room (`1.55–1.7`). Measure `28–42` chars. | Mandatory `word-break: keep-all; overflow-wrap: break-word;`. Slightly tighten display tracking (`-0.02em` to `-0.03em`); avoid narrow condensed weights below 14px. | Pretendard / Pretendard GOV (KRDS), Wanted Sans, IBM Plex Sans KR, Noto Serif KR, MaruBuri. |
| **Japanese (`JLREQ`, DADS)** | Mixed Kanji/Hiragana/Katakana optical weight balance; strict *kinsoku shori* (no orphaned closing brackets/periods at line start); *yakumono* punctuation kerning; *Ma* (intentional negative space). | `line-break: strict; overflow-wrap: anywhere; font-feature-settings: "palt" 1;` (headings only; avoid `"palt"` on dense body copy where uniform grid rhythm matters). Line-height `1.65–1.8`. | BIZ UDPGothic / Noto Sans JP (Digital Agency), IBM Plex Sans JP, Hiragino Sans, Shippori Mincho. |
| **Chinese (`CLREQ`)** | Uniform square em-box grid; careful Hanzi-to-Latin spacing; hanging punctuation; distinguish Simplified (`zh-Hans`) vs. Traditional (`zh-Hant`) glyph forms via `lang` attribute. | Always set exact HTML `lang="zh-Hans"` or `lang="zh-Hant"` so CJK unified ideographs render regional bone structure; line-height `1.6–1.75`; avoid italicizing Hanzi (use bold, weight, or tonal shift). | Source Han Sans / Noto Sans SC/TC, PingFang SC/TC, IBM Plex Sans SC, LXGW WenKai. |
| **Arabic / Hebrew RTL (`ALREQ`, Material RTL)** | Connected cursive baseline with stacked diacritics (*tashkeel*) and kashida stretch; Arabic appears ~5–10% optically smaller than Latin at equal `px`; reading gravity flows top-right to bottom-left. | Never use physical `left`/`right` properties; use CSS Logical Properties (`margin-inline-start`, `padding-inline-end`, `border-inline-start`, `inset-inline`). Mirror directional icons (back/forward arrows, progress) but **never** mirror clocks, media playback controls, or checkmarks. Never apply positive `letter-spacing` to cursive Arabic. | IBM Plex Sans Arabic, Noto Kufi/Naskh Arabic, Vazirmatn, Rubik / Heebo (Hebrew). |

---

## 4. Authoritative Global Corporate & Public Design System Benchmarks

Study **why** each benchmark exists rather than cloning its surface aesthetic:

| Region / Origin | System | Primary Lesson for System Architecture |
|---|---|---|
| **Global (Apple)** | **Apple HIG & Liquid Glass** | Multi-layer physical optical materials, Fresnel depth refraction, platform-native ergonomics across macOS/iOS/watchOS/visionOS, spatial VAC comfort (~2m). |
| **Global (Google)** | **Material 3 & M3 Expressive** | HCT perceptual color math, Dynamic Color 2.0, spring-physics motion tokens (spatial vs. effects springs), emotional clarity backed by large-scale UX testing. |
| **Global (Microsoft)** | **Fluent 2** | Cross-platform token unification across enterprise web, Windows native WinUI, iOS, and Android; dense productivity scaling. |
| **Global (IBM)** | **Carbon Design System** | Strict **2x Grid** mathematical scaling, high-density enterprise tables, disciplined chart anatomy, IBM Plex cross-script family. |
| **Global (Craft Tech)** | **Linear & Vercel Geist** | Opinionated craft, keyboard-first speed, zero-fluff visual restraint, 100+ production interface rules (focus states, tabular numbers, stable skeletons). |
| **UK Government** | **GOV.UK Design System** | Universal accessibility & end-to-end service design: plain language, progressive enhancement, zero decorative clutter, assistive-tech verification. |
| **France Government** | **DSFR (`Système de Design de l'État`)** | National identity tokens (Marianne typography, accessible color pairs) standardized across hundreds of public services (`GouvernementFR/dsfr`). |
| **Korea (Public)** | **KRDS (Korea Design System)** | Standardized Korean digital government UX patterns, Pretendard GOV typography, `48px` touch comfort, inclusive older-adult readability (`krds.go.kr`). |
| **Korea (Industry)** | **Daangn SEED Design (v3)** | Pioneer of **AI-Ready Design Systems**: ships `llms.txt`, Docs MCP server, and Agent Skills alongside Figma/code SSOT to eliminate AI component hallucination (`seed-design.io`). |
| **Japan (Public & SaaS)** | **Digital Agency Design System (DADS) & SmartHR** | Japanese civic accessibility (`design.digital.go.jp`), JLREQ-respectful typography, rigorous B2B SaaS component documentation (`smarthr.design`). |
| **China (Enterprise)** | **Ant Design X, Arco Design, TDesign, HarmonyOS** | Ant Design X's **RICH** paradigm (Role, Intention, Conversation, Hybrid UI) for AI interfaces; Arco's DesignLab rhythmic theming; HarmonyOS multi-device `llms.txt` documentation. |
| **Europe (Classic)** | **HfG Ulm, Dieter Rams, Müller-Brockmann, Vignelli** | Structural rationalism, ISO 216 & DIN 1450 legibility, ISO 7001 universal pictograms, NYCTA signage clarity, flexible modular grids. |

---

## 5. AI-Ready Design System Distribution (Preventing Agent Slop at Scale)

When architecting a design system for teams that use coding agents (Antigravity, Claude Code,
Cursor, Codex), ship four machine-readable artifacts alongside human documentation:

1. **`DESIGN.md` (Single-Page Aesthetic & Anti-Slop Contract):** Domain thesis, named tokens,
   typography rules, layout principles, and explicit banlist.
2. **`tokens.dtcg.json` (W3C DTCG `2025.10`):** Canonical machine-validated design tokens compiled
   to CSS variables, Swift/Kotlin constants, or print swatches.
3. **`llms.txt` (Token-Efficient Index):** Flat markdown map of valid component names, props,
   token aliases, and usage dos/don'ts (modeled on Daangn SEED and HarmonyOS docs) so agents never
   hallucinate nonexistent imports.
4. **Deterministic CI / Pre-Commit Gate:** Automated checks (`design_auditor.py`, Stylelint/token
   linters, contrast verification) so raw hex values, skipped headings, missing focus rings, and
   AI slop patterns fail deterministically before merge.
