# Design System Mastery Skill (`v2.0.0`)

<p>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-0f4c75.svg" alt="License: MIT" /></a>
  <img src="https://img.shields.io/badge/Status-Open%20Source-1d6e59.svg" alt="Open Source" />
  <img src="https://img.shields.io/badge/Tokens-W3C%20DTCG%202025.10-181614.svg" alt="W3C DTCG 2025.10" />
  <img src="https://img.shields.io/badge/Python-3.10%2B%20stdlib%20only-3776ab.svg" alt="Python 3.10+ stdlib only" />
  <a href="https://github.com/hobby-programmer-5000/design-system-mastery-skill/actions/workflows/ci.yml"><img src="https://github.com/hobby-programmer-5000/design-system-mastery-skill/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
</p>

<p>
  <img src="https://github.com/hobby-programmer-5000.png?size=48" width="24" height="24" align="absmiddle" alt="hobby-programmer-5000" />
  <a href="https://github.com/hobby-programmer-5000"><code>@hobby-programmer-5000</code></a>
  &nbsp;×&nbsp;
  <img src="https://github.com/antigravity-bot.png?size=48" width="24" height="24" align="absmiddle" alt="antigravity-bot" />
  <a href="https://github.com/antigravity-bot"><code>@antigravity-bot</code></a>
</p>

12개 디자인 분야(웹, 프로덕트 UI/UX, 네이티브 데스크톱/IDE, CLI/TUI, 공간 컴퓨팅/안전 필수 HMI, 게임 HUD, 데이터 시각화, 브랜드/그래픽, 인쇄/패키징/웨이파인딩, 발표 슬라이드/기술 문서/C4 다이어그램, 모션/사운드/햅틱, 아이코노그래피/HTML 이메일/마이크로카피)를 다루는 오픈소스 Agent Skill 패키지와 독립 실행형 Python 감사 CLI 저장소입니다.

외부 스킬이나 서드파티 패키지에 의존하지 않고 Python 3.10+ 표준 라이브러리만으로 동작합니다. LLM 생성 UI가 특정 템플릿(보라-시안 그라데이션, `Inter` 단독 기본값, 3단 카드 반복, 이모지 아이콘, 공허한 마케팅 문구)으로 수렴하는 문제를 사전 설계 계약(`DESIGN.md`), W3C DTCG `2025.10` 3계층 토큰, CSS Color 4 (`OKLCH` / `OKLab` / `Display P3`), 규범 WCAG 2.2 + 자문 APCA 명암비, Machado (2009) 색각이상(CVD) 시뮬레이션, 정적 감사 CLI로 점검합니다.

---

## 주요 구성 및 기능

### 1. 독립 실행형 감사 CLI (`design-system-mastery/scripts/design_auditor.py`)

Python 3.10+ 표준 라이브러리만 사용하며 7개 서브커맨드를 제공합니다.

| 서브커맨드 | 역할 |
|---|---|
| `audit-code` | HTML/CSS/JS/TS/JSX/TSX/Vue/Svelte 정적 감사: HTML/CSS 주석 제외, WebAIM Million 2026 상위 6대 접근성 오류(`alt`, 폼 `<label>`, 빈 `<a>`/`<button>`, `<html lang>`), WCAG 2.2 포커스·확대 잠금·양수 `tabindex`·인라인 `<svg>`, KLREQ/CLREQ/ALREQ 다국어 조판, AI 슬롭 패턴 군집 판정 |
| `audit-tokens` | W3C DTCG `2025.10` Format 및 Color 모듈 검증(`$root`, `$deprecated`, 14종 CSS Color 4 `colorSpace`, `components`, `alpha`, 6자리 `hex`, 복합 토큰 `typography`/`shadow`/`border`/`transition`/`cubicBezier`/`gradient`, 순환 별칭, 라이트/다크 자동 명암비 검사) 및 `--export-css` CSS 변수 컴파일 |
| `audit-resolver` | W3C DTCG `2025.10` Resolver 모듈 매니페스트 검증(`version: "2025.10"`, `sets`, `modifiers`, `contexts`, `default`, `$ref` 파일 존재 여부, `resolutionOrder`) |
| `check-contrast` | CSS Color 4 파서(`#RGB`/`#RGBA`/`#RRGGBB`/`#RRGGBBAA`, `rgb()`, `hsl()`, `oklab()`, `oklch()`, `color(display-p3 ...)`) + CSS Color 4 §14 OKLCH 채도 축소 감마 매핑, 규범 WCAG 2.2 명암비(sRGB 선형화 임계값 `0.04045`)와 자문 APCA W3 `Lc` 계산(`--strict-apca` 선택 적용) |
| `check-palette` | Machado, Oliveira, & Fernandes (2009) 선형 RGB 행렬 기반 제1·2·3색각이상(Protanopia/Deuteranopia/Tritanopia) 시뮬레이션, OKLab ΔE 쌍별 구분도 검사, Crameri et al. (2020) 순차 팔레트 명도 단조성 검사 |
| `audit-copy` | EN/KO/JA/ZH UI 마이크로카피·문서 AI 슬롭 표현 및 근거 없는 권위 표현 탐지(수치 범위·신뢰구간·출처 연도·초안 상태 등 보정된 불확실성 표현은 유지) |
| `audit-brief` | `DESIGN.md` 필수 계약 항목, 미작성 `<...>` 플레이스홀더, 모호한 형용사, 로컬 사용자 경로 유출 여부 검사 |

> **WCAG 2.2와 APCA의 규범 경계:** `check-contrast`와 `audit-tokens`는 법적·기술적 권고안인 **WCAG 2.2**(W3C Recommendation, 2023-10-05)를 규범 P0 기준으로 적용합니다. **WCAG 3.0**은 2026-09-10 기준 W3C Working Draft이며 탐색 단계 대비 산식은 확정되지 않았으므로, APCA `Lc`는 자문(advisory) 진단 지표로 구분해 표시합니다.

### 2. 12개 분야 8종 인터랙티브 시각 표본집 (`showcase/`)

[showcase/index.html](./showcase/index.html)은 각 매체의 물리적·인지적 제약에 맞춰 구성한 8개 표본입니다.

- **01. 웹 에디토리얼 & 인쇄 그리드:** 비대칭 12단 판면, 따뜻한 지면(`#FAF7F0`), `KLREQ` (`word-break: keep-all`), 1px 실선 위계
- **02. 네이티브 데스크톱 IDE · 프로 툴:** 4px 고밀도 다크 그래파이트(`#141619`), 70%+ 주 캔버스, `⌘K` 명령 팔레트, OKLCH/APCA 인스펙터
- **03. CLI & TUI 터미널 인터페이스:** `clig.dev` `stdout`/`stderr` 분리, 복구 명령 안내, `NO_COLOR=1` 무채색 토글
- **04. 데이터 시각화 & 정보 디자인:** Cleveland & McGill 위치 인코딩, Tufte Data-Ink, 색각이상 안전(속빈/채움 원 이중 부호화) 덤벨 차트
- **05. 브랜드 그리드 · 패키징 다이선 · 환경 사이니지:** 단색 우선 `SOLA` 마크 + 16px 검증, 칼선/접지선/3mm 도련(Bleed)·CMYK 전개도, Vignelli NYCTA·DIN 1450·ISO 7001 3개 국어 안내판
- **06. Assertion-Evidence 발표 슬라이드 & C4 다이어그램:** 선언형 결론 헤드라인 + 직교 C4 Level 2 컨테이너 다이어그램
- **07. 안전 필수 차량 HMI 클러스터 & 게임 HUD:** ISO 9241 `<2s` 인지 설계 + 주/야간 극성 토글, 중앙 40% 시야선 및 5% TV 오버스캔 가이드 HUD
- **08. 다국어(아랍어 RTL `ALREQ` · 일본어 `JLREQ`) · 모션 · AI 슬롭 비교:** CSS 논리 속성·방향성 아이콘 미러링, 일본어 금칙/간(間), 스프링 모션 vs `prefers-reduced-motion` 비교기, Before/After 비교

<details>
<summary>8종 시각 표본 렌더링 미리보기 펼치기 (Chrome DevTools 1360px)</summary>

![12개 디자인 분야 8종 시각 표본집 전체 미리보기](./assets/showcase-full-preview.png)

</details>

---

## 저장소 구조

```text
design-system-mastery-skill/
├── LICENSE                                                  # MIT License
├── README.md                                                # 저장소 안내, 검증 요약, 레퍼런스
├── CONTRIBUTORS.md                                          # 기여자 역할 분담
├── .gitignore
├── install.ps1                                              # Windows 전역 스킬 설치 스크립트
├── install.sh                                               # macOS / Linux 전역 스킬 설치 스크립트
├── assets/
│   └── showcase-full-preview.png                            # 8종 표본 Chrome DevTools 렌더링 미리보기
├── design-system-mastery/                                   # Agent Skills 호환 독립 스킬 패키지 (v2.0.0)
│   ├── SKILL.md                                             # 6대 원칙, 7개 오퍼레이션, Progressive Disclosure 라우터
│   ├── references/
│   │   ├── anti-slop-taxonomy.md                            # 45+ 전 분야 AI 슬롭 분류, WebAIM 2026 상위 6대 결함, 6단계 unslop 절차
│   │   ├── universal-design-domains.md                      # 12대 디자인 도메인 규격서 (WCAG 2.2, WAI-ARIA APG, CVD, VAC 등)
│   │   ├── global-systems-and-tokens.md                     # W3C DTCG 2025.10 3대 모듈, CSS Color 4, 다국어 조판, 오픈소스 디자인 시스템
│   │   └── global-references-and-citations.md               # 검증 완료 학술 논문 26편(DOI/arXiv), 국제 표준·오픈소스 시스템 42건
│   ├── scripts/
│   │   ├── design_auditor.py                                # Python 3.10+ stdlib 전용 감사 CLI (7개 서브커맨드)
│   │   ├── test_design_auditor.py                           # 기본 회귀 단위 테스트 (9개)
│   │   ├── test_v2_spec_oracle.py                           # AC-1..AC-14 스펙 오라클 테스트 (11개)
│   │   ├── test_boundary_mutants.py                         # 경계값 및 변이 테스트 (6개)
│   │   ├── test_perf_regression_edges.py                    # 회귀 경계 조건 테스트 (3개)
│   │   ├── test_cleanroom_r1_fixes.py                       # Clean-Room 감사 보강 테스트 (3개)
│   │   ├── test_run2_mutant_hardening.py                    # 확장 변이 보강 테스트 (3개)
│   │   └── test_standalone_independence.py                  # 외부·동반 스킬 비의존성 검증 테스트 (1개)
│   └── examples/
│       ├── DESIGN.template.md                               # 사전 설계 계약서 템플릿
│       ├── design-tokens.dtcg.json                          # W3C DTCG 2025.10 라이트+다크 스타터 토큰 ($root·복합 토큰 포함)
│       ├── tokens.resolver.json                             # W3C DTCG 2025.10 Resolver 매니페스트 예제
│       └── llms.template.txt                                # AI 에이전트용 /llms.txt 인덱스 템플릿
└── showcase/                                                # 12개 분야 8종 인터랙티브 시각 표본집
    ├── DESIGN.md                                            # 표본집 사전 설계 계약서
    ├── tokens.dtcg.json                                     # 42개 DTCG 2025.10 토큰
    └── index.html                                           # 독립 실행형 시각 표본집
```

---

## 설치 및 실행

### 1. 스킬 설치

**Windows (PowerShell):**
```powershell
.\install.ps1
```

**macOS / Linux:**
```bash
chmod +x ./install.sh && ./install.sh
```

[agentskills.io](https://agentskills.io/) 규격을 따르는 다른 에이전트 도구에서는 `design-system-mastery/` 폴더를 해당 도구의 스킬 디렉터리(예: `.agents/skills/design-system-mastery`)에 그대로 복사해 사용할 수 있습니다.

### 2. 감사 CLI 실행 (외부 의존성 없음)

```bash
# 전체 단위 테스트 실행 (61/61)
python -X utf8 -B -m unittest discover -s design-system-mastery/scripts -p "test_*.py" -v

# 코드 감사 (WebAIM Top-6 접근성, WCAG 2.2, AI 슬롭, CJK/RTL)
python -X utf8 -B design-system-mastery/scripts/design_auditor.py audit-code showcase/index.html --format markdown

# W3C DTCG 2025.10 토큰 검증 및 CSS 변수 컴파일
python -X utf8 -B design-system-mastery/scripts/design_auditor.py audit-tokens design-system-mastery/examples/design-tokens.dtcg.json --export-css tokens.css

# W3C DTCG 2025.10 Resolver 매니페스트 검증
python -X utf8 -B design-system-mastery/scripts/design_auditor.py audit-resolver design-system-mastery/examples/tokens.resolver.json

# 규범 WCAG 2.2 명암비 + 자문 APCA W3 Lc + OKLCH 좌표 계산
python -X utf8 -B design-system-mastery/scripts/design_auditor.py check-contrast "#1C1917" "#FAF8F5" --size 16 --weight 400

# 색각이상(Machado 2009) 및 순차 명도 단조성(Crameri 2020) 팔레트 검사
python -X utf8 -B design-system-mastery/scripts/design_auditor.py check-palette "#0072B2" "#E69F00" "#009E73" "#CC79A7" --mode categorical

# EN/KO/JA/ZH 마이크로카피 AI 슬롭 스캔
python -X utf8 -B design-system-mastery/scripts/design_auditor.py audit-copy showcase/DESIGN.md

# DESIGN.md 계약서 완전성 및 로컬 경로 유출 검사
python -X utf8 -B design-system-mastery/scripts/design_auditor.py audit-brief showcase/DESIGN.md
```

---

## 검증 결과 (v2.0.0)

| 검증 항목 | 범위 / 기준 | 관측 결과 |
|---|---|---|
| 단위·스펙·독립성 테스트 | `design-system-mastery/scripts/test_*.py` (11개 모듈) | **61/61 통과** (`exit 0`) |
| 정적 구문·보안 스캔 | `design-system-mastery/` 전체 (Python AST·JSON·비밀정보·위생) | **0 오류 / 0 경고** (`exit 0`) |
| 확장 변이 테스트 | `design_auditor.py` 대상 20개 샘플(`--extended-operators`) | 비등가 변이 **19/19 킬** + 검토된 등가 변이 1건(`id=51`) |
| 성능 A/B 벤치마크 | 200개 HTML 파일(~2.4 MB) + 2,004개 다중 홉 DTCG 토큰, 11회 인터리브 측정 | 중앙값 **1,281.3 ms → 533.5 ms** (**2.40×** 가속, `CI95 [2.23×, 2.77×]`, SHA-256 출력 동일) |
| 표본집 감사 | `showcase/index.html`, `tokens.dtcg.json`, `DESIGN.md` | `audit-code` **0/0/0/0 PASS**, `audit-tokens` **42개 PASS**, `audit-brief` **PASS**, `audit-copy` **PASS** |
| 출처·원문 스냅샷 검증 | 학술 논문 26편(Crossref/arXiv) + 표준·오픈소스 42건 | 68건 1차 출처 SHA-256 스냅샷 확보, 리다이렉트 URL 0건 |

---

## References

전체 26편의 학술 논문 서지·DOI와 42건의 오픈 표준·오픈소스 디자인 시스템 목록은 [design-system-mastery/references/global-references-and-citations.md](./design-system-mastery/references/global-references-and-citations.md)에 정리되어 있습니다.

### 국제 오픈 표준 및 실증 기준
- **W3C DTCG `2025.10` (Final Community Group Report, 2025-10-28):** [Format](https://www.designtokens.org/tr/2025.10/format/) · [Color](https://www.designtokens.org/tr/2025.10/color/) · [Resolver](https://www.designtokens.org/tr/2025.10/resolver/)
- **W3C 접근성 및 색·조판 표준:** [WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [WCAG 3.0 Working Draft](https://www.w3.org/TR/wcag-3.0/) · [CSS Color Module Level 4](https://www.w3.org/TR/css-color-4/) · [WAI-ARIA APG](https://www.w3.org/WAI/ARIA/apg/)
- **W3C 다국어 조판 요구사항:** [KLREQ (한국어)](https://www.w3.org/TR/klreq/) · [JLREQ (일본어)](https://www.w3.org/TR/jlreq/) · [CLREQ (중국어)](https://www.w3.org/TR/clreq/) · [ALREQ (아랍어)](https://www.w3.org/TR/alreq/)
- **실증 접근성·도구 규격:** [WebAIM Million 2026](https://webaim.org/projects/million/) · [Oklab/OKLCH (Björn Ottosson)](https://bottosson.github.io/posts/oklab/) · [Agent Skills](https://agentskills.io/) · [llms.txt](https://llmstxt.org/) · [clig.dev](https://clig.dev/) · [NO_COLOR](https://no-color.org/) · [C4 Model](https://c4model.com/) · [Diátaxis](https://diataxis.fr/) · [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/) · [FT Visual Vocabulary](https://github.com/Financial-Times/chart-doctor/tree/main/visual-vocabulary) · [Can I email](https://www.caniemail.com/)

### 오픈소스·공공 디자인 시스템 및 도구 (라이선스 검증 기준)
- **공공 부문:** [USWDS](https://designsystem.digital.gov/) (Public Domain/CC0) · [GOV.UK Design System](https://design-system.service.gov.uk/) (MIT) · [DSFR](https://github.com/GouvernementFR/dsfr) (`etalab-2.0`) · [KRDS](https://www.krds.go.kr/html/site/index.html) (공공 오픈 표준) · [Japan DADS](https://design.digital.go.jp/dads/) (공공 오픈 표준)
- **엔터프라이즈·헤드리스·토큰 도구:** [IBM Carbon](https://github.com/carbon-design-system/carbon) (`Apache-2.0`) · [GitHub Primer Primitives](https://github.com/primer/primitives) (`MIT`) · [Shopify Polaris](https://github.com/Shopify/polaris) · [Material Color Utilities](https://github.com/material-foundation/material-color-utilities) (`Apache-2.0`) · [Microsoft Fluent UI](https://github.com/microsoft/fluentui) (`MIT`) · [GNOME HIG](https://developer.gnome.org/hig/) · [Radix Primitives](https://github.com/radix-ui/primitives) (`MIT`) · [Open Props](https://open-props.style/) (`MIT`) · [Style Dictionary](https://github.com/amzn/style-dictionary) (`Apache-2.0`) · [Daangn SEED](https://seed-design.io/) · [SmartHR](https://smarthr.design/) · [Ant Design X](https://github.com/ant-design/x) (`MIT`)
- **오픈소스 안티-슬롭·에이전트 스킬 참고:** [anthropics/skills](https://github.com/anthropics/skills) · [pbakaus/impeccable](https://github.com/pbakaus/impeccable) (`Apache-2.0`) · [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills)

### 주요 학술 논문 (26편 중 핵심 DOI)
- **AI 균질화·생성 UI·디자인 시스템 실증:** Doshi & Hauser (2024, *Science Advances*, [DOI](https://doi.org/10.1126/sciadv.adn5290)) · Anderson et al. (2024, *C&C '24*, [DOI](https://doi.org/10.1145/3635636.3656204)) · Shin et al. (2026, [arXiv:2603.13036](https://arxiv.org/abs/2603.13036)) · Lee et al. (2025, [arXiv:2505.15049](https://arxiv.org/abs/2505.15049)) · Leviathan et al. (2026, [arXiv:2604.09577](https://arxiv.org/abs/2604.09577)) · Yuan et al. (2025, *ICSE*, [DOI](https://doi.org/10.1109/ICSE55347.2025.00109)) · Lamine & Cheng (2022, *EMSE*, [DOI](https://doi.org/10.1007/s10664-022-10181-y)) · Palomino et al. (2025, *IJHCI*, [DOI](https://doi.org/10.1080/10447318.2024.2304912))
- **색채 과학·색각이상·시각화:** Crameri, Shephard, & Heron (2020, *Nature Communications*, [DOI](https://doi.org/10.1038/s41467-020-19160-7)) · Machado, Oliveira, & Fernandes (2009, *IEEE TVCG*, [DOI](https://doi.org/10.1109/TVCG.2009.113)) · Cleveland & McGill (1984, *JASA*, [DOI](https://doi.org/10.1080/01621459.1984.10478080)) · Heer & Bostock (2010, *CHI '10*, [DOI](https://doi.org/10.1145/1753326.1753357)) · Munzner (2009, *IEEE TVCG*, [DOI](https://doi.org/10.1109/TVCG.2009.111))
- **가독성·인간공학·윤리 UX:** Legge & Bigelow (2011, *Journal of Vision*, [DOI](https://doi.org/10.1167/11.5.8)) · Wallace et al. (2022, *ACM TOCHI*, [DOI](https://doi.org/10.1145/3502222)) · Gray et al. (2018, *CHI '18*, [DOI](https://doi.org/10.1145/3173574.3174108); 2024, *CHI '24*, [DOI](https://doi.org/10.1145/3613904.3642436)) · Kramida (2016, *IEEE TVCG*, [DOI](https://doi.org/10.1109/TVCG.2015.2473855)) · Fitts (1954, [DOI](https://doi.org/10.1037/h0055392)) · Hick (1952, [DOI](https://doi.org/10.1080/17470215208416600)) · Sweller (1988, [DOI](https://doi.org/10.1207/s15516709cog1202_4)) · Nielsen (1994, [DOI](https://doi.org/10.1145/191666.191729)) · Kurosu & Kashimura (1995, [DOI](https://doi.org/10.1145/223355.223680)) · Tractinsky et al. (2000, [DOI](https://doi.org/10.1016/S0953-5438%2800%2900031-X)) · Laugwitz et al. (2008, [DOI](https://doi.org/10.1007/978-3-540-89350-9_6)) · Brewster et al. (1993, [DOI](https://doi.org/10.1145/169059.169179))

---

## Contributors

상세 역할 분담은 [CONTRIBUTORS.md](./CONTRIBUTORS.md)에 기록되어 있습니다.

| Contributor | Role | Scope |
|---|---|---|
| <img src="https://github.com/hobby-programmer-5000.png?size=48" width="24" height="24" align="absmiddle" alt="hobby-programmer-5000" /> [`@hobby-programmer-5000`](https://github.com/hobby-programmer-5000) | Creator & Maintainer | 12개 디자인 분야 범위와 안티-슬롭 방향 정의, 오픈소스·독립 구조 기준 수립, 시각 표본 검수, 공개 저장소(MIT) 전환 및 유지보수 |
| <img src="https://github.com/antigravity-bot.png?size=48" width="24" height="24" align="absmiddle" alt="antigravity-bot" /> [`@antigravity-bot`](https://github.com/antigravity-bot) | Research, Skill & Tooling Co-Developer (`Google Antigravity`) | 1차 표준·학술 논문 26편 및 오픈소스 시스템 42건 검증, `SKILL.md`·4종 레퍼런스·스타터 템플릿 집필, `design_auditor.py`(7개 서브커맨드) 및 36개 테스트·성능 최적화 구현, 8종 표본집 구현 |

---

## License

MIT License. Copyright (c) 2026 `hobby-programmer-5000`. 전문은 [LICENSE](./LICENSE)에서 확인할 수 있습니다.
