# Global Open-Source Design Systems, W3C DTCG 2025.10 Tokens & Multilingual Engineering

Technical foundations for building platform-neutral, perceptually accurate, CVD-safe, multilingual,
open-source, and AI-ready design systems.

---

## 1. W3C DTCG `2025.10` Specification & Three-Tier Token Architecture

The W3C Design Tokens Community Group (DTCG) published its stable `2025.10` **Final Community Group
Report** on 28 October 2025 (note: a Community Group Report, not a W3C Recommendation) across three
interoperable modules:

1. **Format Module (`designtokens.org/tr/2025.10/format/`):**
   - Reserves `$`-prefixed keys exclusively for specification metadata: `$value`, `$type`,
     `$description`, `$extensions`, `$deprecated`, `$extends`, and `$root`.
   - **`$root` Group Tokens:** Allows a group itself to carry a default token value alongside child
     tokens (e.g., `color.accent.$root` plus `color.accent.hover`).
   - **Token Types:** Primitive types (`color`, `dimension`, `fontFamily`, `fontWeight`, `duration`,
     `cubicBezier`, `number`) and composite types (`strokeStyle`, `border`, `transition`, `shadow`,
     `gradient`, `typography`).
   - **References & Inheritance:** Curly-brace dot-path aliases (`"{primitive.color.ink-900}"`) and
     JSON Pointer `$ref` / `$extends` group extension with strict circular-reference prevention.
2. **Color Module (`designtokens.org/tr/2025.10/color/`):**
   - Represents colors as structured JSON objects with:
     - `colorSpace` (required): `"srgb"`, `"srgb-linear"`, `"hsl"`, `"hwb"`, `"lab"`, `"lch"`,
       `"oklab"`, `"oklch"`, `"display-p3"`, `"a98-rgb"`, `"prophoto-rgb"`, `"rec2020"`, `"xyz-d65"`,
       or `"xyz-d50"`.
     - `components` (required): 3-element array of numeric channel values or the `"none"` keyword.
     - `alpha` (optional): number in `[0, 1]` (defaults to `1`).
     - `hex` (optional): 6-digit `#RRGGBB` sRGB fallback string.
3. **Resolver Module (`designtokens.org/tr/2025.10/resolver/`):**
   - Governs multi-context theming (light/dark, brand, density, high-contrast) without duplicating
     token trees via top-level `sets`, `modifiers` (mapping `contexts` and optional `default`), and
     ordered `resolutionOrder`.
   - See runnable examples: [../examples/design-tokens.dtcg.json](../examples/design-tokens.dtcg.json)
     and [../examples/tokens.resolver.json](../examples/tokens.resolver.json).

### 1.1 Three-Tier Token Separation (Nathan Curtis + Empirical Design Systems Practice)

Empirical studies of design systems (Lamine & Cheng, 2022 *EMSE*; Palomino et al., 2025 *IJHCI*)
confirm that sustainable developer experience depends on separating stable raw primitives from
semantic intent:

1. **Tier 1: Primitive (Reference) Tokens.** Context-free options (`primitive.color.paper-50`,
   `primitive.space.4`). Never referenced directly inside UI components.
2. **Tier 2: Semantic (System) Tokens.** Design intent independent of specific widgets
   (`semantic.color.surface-canvas`, `semantic.color.ink-primary`, `semantic.color.border-subtle`,
   `semantic.color.status-danger`). Light/dark/high-contrast/brand swaps remap Tier 2 aliases only.
3. **Tier 3: Component Tokens (Optional, Selective).** Scoped overrides when a component diverges
   from global semantic defaults (`component.button.primary-bg` → `{semantic.color.accent-primary}`).

---

## 2. Color Science, Gamut Mapping, Contrast & CVD Engineering

### 2.1 Perceptual Color Spaces & CSS Color 4 Gamut Mapping

- **Why HSL fails:** Equal HSL `L=50%` produces wildly inconsistent luminance across hues (`#FFFF00`
  vs. `#0000FF`), breaking contrast predictability.
- **OKLab / OKLCH (Ottosson, 2020–2025; W3C CSS Color 4):** Coordinates `L` (perceptual lightness
  `0–1`), `C` (chroma `>= 0`), `H` (hue angle `0–360deg`). Holding `L` constant yields predictable
  readability across hues; `color-mix(in oklch, ...)` and `light-dark()` eliminate muddy sRGB
  midpoints and duplicate theme media queries.
- **Hue-Preserving Gamut Mapping (CSS Color 4 §14):** When converting wide-gamut `oklch()` or
  `display-p3` colors into sRGB, reduce OKLCH Chroma (`C`) via binary search while holding `L` and
  `H` fixed until the color enters the sRGB gamut—avoiding abrupt channel clipping and hue shifts.
- **Material HCT (Apache-2.0 `material-color-utilities`):** Pairs CAM16 hue/chroma with CIE `L*`
  tone (`0–100`) so tone deltas approximate WCAG contrast (`ΔTone >= 40` ≈ 3:1, `ΔTone >= 50` ≈ 4.5:1).

### 2.2 Normative WCAG 2.2 vs. Informative/Advisory APCA

**Critical Standards Boundary:** **WCAG 2.2** (W3C Recommendation, 5 October 2023) is the sole
normative, legally referenced accessibility contrast standard (sRGB linearization threshold
`0.04045`, relative luminance `(L1 + 0.05) / (L2 + 0.05)`). By contrast, **WCAG 3.0** remains a
W3C Working Draft (10 September 2026) whose exploratory contrast method is undecided; **APCA** is
non-normative and carries separate creator licensing/trademark terms. Always pass WCAG 2.2 as the
mandatory P0 gate and use APCA `Lc` strictly as an **advisory perceptual diagnostic** (especially
for dark-mode legibility):

| Use Case | Normative WCAG 2.2 Gate | Advisory APCA `|Lc|` Reference | Notes |
|---|---|---|---|
| Body text (`14–16px`, weight `400`) | `>= 4.5:1` (AA) / `>= 7.0:1` (AAA) | `>= 75` (fluent reading) | Avoid pure `#000`/`#FFF` OLED halation. |
| Large / UI headings (`>= 24px` or `>= 18.66px` bold) | `>= 3.0:1` (AA) / `>= 4.5:1` (AAA) | `>= 60` (content) / `>= 45` (large display) | Dark themes often require slightly higher `L` delta than WCAG 2 predicts. |
| Non-text UI borders, focus rings, icons, chart series | `>= 3.0:1` (SC 1.4.11) | `>= 45` (spot/UI) | Focus ring must clear `>= 3:1` against adjacent surface (SC 2.4.13). |
| Disabled states / decorative rules | Exempt under WCAG 2.2 | `>= 30` if label remains informative | Never hide actionable state cues below legible luminance. |

### 2.3 Color Vision Deficiency (CVD) Simulation & Scientific Palettes

- **Machado, Oliveira, & Fernandes (2009, *IEEE TVCG*):** Physiologically derived 3×3 linear-RGB
  simulation matrices model severity-1.0 Protanopia, Deuteranopia, and Tritanopia accurately without
  external dependencies.
- **Crameri, Shephard, & Heron (2020, *Nature Communications*):** Sequential palettes MUST preserve
  monotonic perceptual lightness (`OKLab L`) across steps; categorical palettes MUST maintain clear
  pairwise perceptual distance (`ΔE_OK`) across normal vision AND all three dichromacy simulations.
  Verify every palette with `scripts/design_auditor.py check-palette`.

---

## 3. Multilingual Typography & Cross-Script Engineering

| Script / Standard | Core Typography Rules | Required CSS / Layout Practice | Open-Source (SIL OFL / System) Font Stacks |
|---|---|---|---|
| **Latin (EN, DE, FR, ES, IT)** | Body measure `45–75ch`; angular x-height `0.2°–2.0°` (Legge & Bigelow, 2011); display tracking `-0.02em` to `-0.04em`; body line-height `1.45–1.6`. | `font-optical-sizing: auto; text-wrap: balance;` (headings); `text-wrap: pretty;` (paragraphs); `font-variant-numeric: tabular-nums;` (data). | Source Serif 4, Newsreader, IBM Plex Sans/Mono, Instrument Sans, Atkinson Hyperlegible. |
| **Korean (`KLREQ`, KRDS)** | Dense square Hangul syllables; breaking mid-word ruins scan speed; line-height `1.55–1.7`; measure `28–42` chars. | Mandatory `word-break: keep-all; overflow-wrap: break-word;`. Tighten display tracking (`-0.02em` to `-0.03em`); avoid narrow condensed weights `< 14px`. | Pretendard / Pretendard GOV, Wanted Sans, IBM Plex Sans KR, Noto Serif KR, MaruBuri. |
| **Japanese (`JLREQ`, DADS)** | Mixed Kanji/Kana optical weight balance; strict *kinsoku shori* (no orphaned closing brackets/periods at line start); *yakumono* kerning; *Ma* negative space. | `line-break: strict; overflow-wrap: anywhere; font-feature-settings: "palt" 1;` (headings only; keep body grid uniform). Line-height `1.65–1.8`. | BIZ UDPGothic, Noto Sans JP, IBM Plex Sans JP, Shippori Mincho. |
| **Chinese (`CLREQ`)** | Uniform square em-box grid; Hanzi-to-Latin spacing; distinguish Simplified (`zh-Hans`) vs. Traditional (`zh-Hant`) regional glyph bone structure. | Always set exact `lang="zh-Hans"` or `lang="zh-Hant"` (never bare `lang="zh"`); line-height `1.6–1.75`; avoid italicizing Hanzi (use weight or tonal contrast). | Source Han Sans / Noto Sans SC/TC, IBM Plex Sans SC, LXGW WenKai. |
| **Arabic / Hebrew RTL (`ALREQ`)** | Connected cursive baseline with diacritics (*tashkeel*); Arabic appears ~5–10% smaller at equal `px`; reading flows top-right to bottom-left. | Use CSS Logical Properties (`margin-inline-start`, `padding-inline-end`, `border-inline-start`); mirror directional icons (never clocks/media/checkmarks); **never apply positive `letter-spacing` to cursive Arabic**. | IBM Plex Sans Arabic, Noto Kufi/Naskh Arabic, Vazirmatn, Rubik / Heebo. |

---

## 4. Authoritative Open-Source & Public Design System Benchmarks

All benchmarks below provide open-source repositories or open public-sector specifications (licenses
verified against upstream repositories):

| Origin | System | Verified Open License / Status | Primary Architectural Lesson |
|---|---|---|---|
| **US Government** | **USWDS** (`designsystem.digital.gov`) | Public Domain / CC0 | Federal Section 508 / WCAG 2.2 rigor, modular tokens, resilient civic patterns. |
| **UK Government** | **GOV.UK Design System** | MIT | Evidence-tested service design, plain language, progressive enhancement, zero clutter. |
| **France Government** | **DSFR** (`GouvernementFR/dsfr`) | `etalab-2.0` (Open License 2.0) | Standardized national identity tokens across hundreds of public services. |
| **Korea (Public)** | **KRDS** (`krds.go.kr`) | Public Open Standard | Korean digital government UX patterns, Pretendard GOV, `48px` inclusive touch ergonomics. |
| **Japan (Public)** | **Digital Agency DADS** (`design.digital.go.jp/dads/`) | Open Public Standard / MIT | Civic Japanese accessibility, JLREQ-native typography, clear state specifications. |
| **IBM** | **Carbon Design System** | `Apache-2.0` | Mathematical **2x Grid**, high-density enterprise tables, disciplined DataViz anatomy, IBM Plex. |
| **GitHub** | **Primer Primitives** | `MIT` | Multi-theme semantic color/dark-mode token scaling across massive developer products. |
| **Shopify** | **Polaris** | Open Source (`Shopify/polaris`) | Merchant-grade commerce patterns, transparent component guidelines, cross-surface parity. |
| **Google** | **Material 3 / `material-color-utilities`** | `Apache-2.0` | Open HCT perceptual color library, Dynamic Color math, spatial vs. effects spring physics. |
| **Microsoft** | **Fluent UI / Fluent 2** | `MIT` | Cross-platform token unification across web, desktop, iOS, and Android productivity density. |
| **GNOME** | **GNOME HIG / Libadwaita** | Open Community Spec (`CC BY-SA` / `LGPL`) | Native desktop ergonomics, adaptive split views, keyboard-first Linux HIG discipline. |
| **Headless / CSS Infra** | **Radix Primitives** (`MIT`), **Open Props** (`MIT`), **Style Dictionary** (`Apache-2.0`) | `MIT` / `Apache-2.0` | Unstyled WAI-ARIA APG behavioral primitives, native CSS custom property scales, DTCG token build pipelines. |
| **Korea (Industry)** | **Daangn SEED Design** (`seed-design.io`) | Open Source | Pioneer of AI-ready design systems shipping `llms.txt`, Docs MCP, and Agent Skills alongside code SSOT. |
| **Japan (Industry)** | **SmartHR Design System** (`smarthr.design`) | Open Source | Rigorous B2B SaaS component documentation, UX writing rules, and accessibility checklists. |
| **China (Enterprise)** | **Ant Design X** (`ant-design/x`) | `MIT` | RICH paradigm (Role, Intention, Conversation, Hybrid UI) for generative & conversational interfaces. |

---

## 5. AI-Ready Open Design System Distribution

When shipping a design system for teams using coding agents, distribute four open, machine-readable
artifacts alongside human docs:

1. **`DESIGN.md` (Pre-Commit Aesthetic & Anti-Slop Contract):** Domain thesis, named tokens, script
   rules, layout geometry, and explicit banlist ([examples/DESIGN.template.md](../examples/DESIGN.template.md)).
2. **`tokens.dtcg.json` + `tokens.resolver.json` (W3C DTCG `2025.10`):** Canonical machine-validated
   tokens and multi-context resolver compiled via Style Dictionary or `design_auditor.py --export-css`.
3. **`llms.txt` (`llmstxt.org` v2.1):** Compact Markdown index mapping valid components, props,
   token aliases, and dos/don'ts ([examples/llms.template.txt](../examples/llms.template.txt)) so
   agents never hallucinate nonexistent imports.
4. **Agent Skill (`agentskills.io` `SKILL.md`) + Deterministic CI Gate:** Package domain conventions
   for progressive disclosure and enforce `design_auditor.py` in CI so raw hexes, WebAIM Top-6
   omissions, CVD collisions, and AI slop fail deterministically before merge.
