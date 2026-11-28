# Design System Mastery Skill (All-Discipline · Anti-AI-Slop · W3C DTCG 2025.10)

<p>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-0f4c75.svg" alt="License: MIT" /></a>
  <img src="https://img.shields.io/badge/Visibility-Private%20Skill%20Vault-181614.svg" alt="Private Skill Vault" />
  <img src="https://img.shields.io/badge/Tokens-W3C%20DTCG%202025.10-1d6e59.svg" alt="W3C DTCG 2025.10" />
  <a href="https://github.com/antigravity-bot"><img src="https://img.shields.io/badge/Co--built%20with-Google%20Antigravity-4285f4.svg" alt="Google Antigravity" /></a>
</p>

<p>
  <img src="https://github.com/hobby-programmer-5000.png?size=48" width="24" height="24" align="absmiddle" alt="hobby-programmer-5000" />
  <a href="https://github.com/hobby-programmer-5000"><code>@hobby-programmer-5000</code></a>
  &nbsp;×&nbsp;
  <img src="https://github.com/antigravity-bot.png?size=48" width="24" height="24" align="absmiddle" alt="antigravity-bot" />
  <a href="https://github.com/antigravity-bot"><code>@antigravity-bot</code></a>
</p>

웹과 UI/UX에만 머무르지 않고 **12개 전 디자인 분야**(웹 에디토리얼, 프로덕트 UI/UX, 네이티브 데스크톱/IDE, CLI/TUI, 공간 컴퓨팅/안전 필수 HMI, 게임 HUD, 데이터 시각화, 브랜드/그래픽, 인쇄/패키징/웨이파인딩, 발표 슬라이드/기술 문서/C4 다이어그램, 모션/사운드/햅틱, 아이코노그래피/HTML 이메일/마이크로카피)를 하나의 시스템으로 다루는 **안티 AI 슬롭(Anti-AI-Slop) 디자인 시스템 스킬 및 실물 표본집** 저장소입니다.

LLM의 분포 수렴(distributional convergence)이 만들어내는 양산형 보라-시안 그라데이션, `Inter` 단독 기본값, 3단 동일 카드 반복, 공허한 마케팅 카피를 **사전 설계 계약(`DESIGN.md`)**, **W3C DTCG `2025.10` 3계층 토큰**, **OKLCH + WCAG 2.2/APCA 이중 명암비**, 그리고 **표준 라이브러리 전용 결정론적 Python 감사 CLI**로 차단합니다.

---

## 12개 분야 8종 인터랙티브 시각 표본집 (`showcase/`)

실제 브라우저에서 확인 가능한 8개 표본([showcase/index.html](./showcase/index.html))은 동일한 SaaS 카드 틀을 복제하지 않고 각 매체의 물리적·인지적 제약에 맞춰 설계했습니다.

- **01. 웹 에디토리얼 & 인쇄 그리드:** 스위스 비대칭 12단 판면, 따뜻한 지면(`#FAF7F0`), `KLREQ`(`word-break: keep-all`), 1px 실선 위계
- **02. 네이티브 데스크톱 IDE · 프로 툴:** 4px 고밀도 다크 그래파이트(`#141619`), 70%+ 캔버스, `⌘K` 명령 팔레트, 실시간 OKLCH/APCA 인스펙터
- **03. CLI & TUI 터미널 인터페이스:** `clig.dev` `stdout`/`stderr` 분리, 복구 명령 안내, **`NO_COLOR=1` 무채색 접근성 토글**
- **04. 데이터 시각화 & 정보 디자인:** Cleveland & McGill 위치 인코딩, Tufte Data-Ink, 색약 안전(속빈/채움 원 이중 부호화) 덤벨 차트
- **05. 브랜드 그리드 · 패키징 다이선 · 환경 사이니지:** 단색 우선 `SOLA` 마크 + 16px 검증, 칼선/접지선/3mm 도련(Bleed)·CMYK 전개도, Vignelli NYCTA·DIN 1450·ISO 7001 3개 국어 환승 안내판
- **06. Assertion-Evidence 발표 슬라이드 & C4 다이어그램:** 선언형 결론 헤드라인 + 직교 C4 Level 2 컨테이너 다이어그램
- **07. 안전 필수 차량 HMI 클러스터 & 게임 HUD:** ISO 9241 `<2s` 인지 설계 + **주/야간 극성 토글**, 중앙 40% 시야선 및 5% TV 오버스캔 가이드 토글 HUD
- **08. 다국어(아랍어 RTL `ALREQ` · 일본어 `JLREQ`) · 스프링 모션 · AI 슬롭 비교:** CSS 논리 속성·방향성 아이콘 미러링, 일본어 금칙/간(間), Material 3 Expressive 스프링 vs `prefers-reduced-motion` 비교기, Before/After 시각 도해

<details>
<summary>8종 전체 시각 표본 실렌더 미리보기 펼치기 (Chrome DevTools 1360px 검증본)</summary>

![12개 디자인 분야 8종 안티-슬롭 시각 표본집 전체 미리보기](./assets/showcase-full-preview.png)

</details>

---

## 저장소 구조

```text
design-system-mastery-skill/
├── LICENSE                                                  # MIT License
├── README.md                                                # 저장소 가이드, 검증 요약, Contributors
├── CONTRIBUTORS.md                                          # 역할 분담 상세 문서
├── .gitignore
├── install.ps1                                              # Windows 전역 Antigravity 스킬 설치 스크립트
├── install.sh                                               # macOS / Linux 전역 Antigravity 스킬 설치 스크립트
├── assets/
│   └── showcase-full-preview.png                            # 8종 표본 Chrome DevTools 실렌더 프리뷰
├── design-system-mastery/                                   # Antigravity 직접 로드용 스킬 패키지
│   ├── SKILL.md                                             # 6대 철칙, 5개 오퍼레이션, Progressive Disclosure 라우터
│   ├── references/
│   │   ├── anti-slop-taxonomy.md                            # 40+ 전 분야 AI 슬롭 분류 및 6단계 unslop 교정 절차
│   │   ├── universal-design-domains.md                      # 12대 디자인 도메인 통합 규격서
│   │   ├── global-systems-and-tokens.md                     # W3C DTCG 2025.10, OKLCH/HCT, 다국어 조판, 글로벌 시스템 벤치마크
│   │   └── global-references-and-citations.md               # Crossref Tier 1 검증 완료 DOI 논문 15편, 표준 12건, 시스템 18건
│   ├── scripts/
│   │   ├── design_auditor.py                                # 표준 라이브러리 전용 결정론적 감사 CLI (4개 서브커맨드)
│   │   └── test_design_auditor.py                           # 단위 테스트 스위트 (9개 테스트)
│   └── examples/
│       ├── DESIGN.template.md                               # 사전 설계 계약서 템플릿
│       └── design-tokens.dtcg.json                          # W3C DTCG 2025.10 3계층 스타터 토큰
└── showcase/                                                # 12개 분야 8종 인터랙티브 시각 표본집 프로젝트
    ├── DESIGN.md                                            # 표본집 사전 설계 계약서 (audit-brief PASS, anti-slop 0/100)
    ├── tokens.dtcg.json                                     # 42개 DTCG 2025.10 토큰 (audit-tokens PASS)
    └── index.html                                           # 독립 실행형 인터랙티브 시각 표본집 (audit-code 0/0/0/0 PASS)
```

---

## 설치 및 실행

### 1. Antigravity 전역 스킬 설치

**Windows (PowerShell):**
```powershell
.\install.ps1
```

**macOS / Linux:**
```bash
chmod +x ./install.sh && ./install.sh
```

설치 후 Antigravity 대화에서 `/design-system-mastery` 또는 `"design-system-mastery 스킬로 디자인 시스템 설계/감사해줘"` 형태로 바로 사용할 수 있습니다.

### 2. 결정론적 감사 CLI (`design_auditor.py`, 외부 패키지 의존성 없음)

```bash
# 단위 테스트 실행 (9/9)
python design-system-mastery/scripts/test_design_auditor.py

# 프론트엔드/UI 코드의 AI 슬롭, 토큰 우회, CJK/RTL, 접근성 검사
python design-system-mastery/scripts/design_auditor.py audit-code showcase/index.html --format markdown

# W3C DTCG 2025.10 토큰 스키마, 순환 별칭, 3계층 구조, 명암비 검증
python design-system-mastery/scripts/design_auditor.py audit-tokens showcase/tokens.dtcg.json

# WCAG 2.2 명암비 + APCA W3 Lc + OKLCH 좌표 실측
python design-system-mastery/scripts/design_auditor.py check-contrast "#EBB33A" "#141619" --size 14 --weight 600

# DESIGN.md 사전 설계 계약서 완전성 검사
python design-system-mastery/scripts/design_auditor.py audit-brief showcase/DESIGN.md
```

---

## 검증 게이트 실행 결과

| 검증 항목 | 도구 | 결과 |
|---|---|---|
| 스킬 문서 산문 슬롭 검사 | `anti-slop-editor` (`slop_engine.py scan`) | `SKILL.md` · 4종 레퍼런스 · `showcase/DESIGN.md` **전 파일 `0/100`** |
| 학술 DOI·서지·링크 검증 | `reference-fact-check` (`--tier 1`) | **15편 DOI Crossref 실측, 1:1 본문-서지 매핑, APA 7판 정렬 `PASS`** |
| 감사 CLI 단위 테스트 | `test_design_auditor.py` | **9/9 통과** |
| 표본집 코드·토큰·브리프 감사 | `design_auditor.py` | `audit-code` **0/0/0/0 PASS**, `audit-tokens` **42개 PASS**, `audit-brief` **PASS** |
| 실브라우저 시각 검수 | Chrome DevTools (`1360px`) | 가로 오버플로우 `0`, 전 인터랙션 동작 확인 |

---

## Contributors

상세 역할 분담은 [CONTRIBUTORS.md](./CONTRIBUTORS.md)에 정리되어 있습니다.

| Contributor | Role | Scope |
|---|---|---|
| <img src="https://github.com/hobby-programmer-5000.png?size=48" width="24" height="24" align="absmiddle" alt="hobby-programmer-5000" /> [`@hobby-programmer-5000`](https://github.com/hobby-programmer-5000) | Human Creator & Creative Director | 12개 전 분야 안티-슬롭 설계 방향 정의, 다국어·학술·기업 표준 전수 조사 지시, `/anti-slop-editor`·`/reference-fact-check` 연동 요구, 시각 표본 정성 검수 및 배포 승인 |
| <img src="https://github.com/antigravity-bot.png?size=48" width="24" height="24" align="absmiddle" alt="antigravity-bot" /> [`@antigravity-bot`](https://github.com/antigravity-bot) | AI Research, Skill Architect & Tooling Co-Developer (`Google Antigravity`) | 글로벌 표준·논문 15편 DOI 검증, `SKILL.md`·4종 레퍼런스 집필, `design_auditor.py` 및 단위 테스트 구현, 8종 인터랙티브 시각 표본집 제작 및 Chrome DevTools 실렌더 검수 |

---

## License

This repository is licensed under the **[MIT License](./LICENSE)**. Copyright (c) 2026 `hobby-programmer-5000`.

> **라이선스 선정 근거 (공개 전환 가정):** 디자인 시스템 스킬, W3C DTCG 스타터 토큰, 그리고 CI용 감사 스크립트(`design_auditor.py`)는 향후 공개 시 개인·프리랜서·기업 프로덕트 파이프라인 어디서나 법적 마찰 없이 도입할 수 있어야 실효성이 극대화됩니다. 비상업 라이선스(PolyForm Noncommercial)는 실무 CI/업무 환경 도입을 차단하고, GNU GPL은 토큰·스니펫 복제 시 카피레프트 우려를 유발합니다. 이에 디자인 시스템·에이전트 스킬 생태계 표준(`impeccable`, `vercel-labs/agent-skills`, `Daangn SEED`, `GOV.UK`, `Tailwind`)과 정합하며 저작권 표시 및 면책 조항을 보장하는 **MIT 라이선스**를 채택했습니다.

---

## References

학술 논문 15편의 전체 APA 7판 서지 및 DOI는 [design-system-mastery/references/global-references-and-citations.md](./design-system-mastery/references/global-references-and-citations.md)에서 확인할 수 있습니다.

- W3C Design Tokens Community Group (`2025.10`): https://www.designtokens.org/tr/drafts/format/
- W3C WCAG 2.2 & WCAG 3.0 Draft / CSS Color 4: https://www.w3.org/TR/WCAG22/ · https://www.w3.org/TR/css-color-4/
- W3C Multilingual Layout Requirements (`KLREQ` / `JLREQ` / `CLREQ` / `ALREQ`): https://www.w3.org/TR/klreq/ · https://www.w3.org/TR/jlreq/ · https://www.w3.org/TR/clreq/ · https://www.w3.org/TR/alreq/
- Apple HIG, Material 3 Expressive, Fluent 2, IBM Carbon: https://developer.apple.com/design/human-interface-guidelines/ · https://m3.material.io/ · https://fluent2.microsoft.design/ · https://carbondesignsystem.com/
- Public & Regional Systems (`GOV.UK`, `DSFR`, `KRDS`, `Daangn SEED`, `Japan DADS`, `SmartHR`, `Ant Design X`, `Arco`, `TDesign`): https://design-system.service.gov.uk/ · https://www.krds.go.kr/ · https://seed-design.io/ · https://design.digital.go.jp/
- Open-Source Anti-Slop Tooling (`anthropics/skills`, `pbakaus/impeccable`, `vercel-labs/agent-skills`, `Leonxlnx/taste-skill`, `clig.dev`): https://github.com/anthropics/skills · https://github.com/pbakaus/impeccable · https://clig.dev/

---

<p align="center">
  <img src="https://github.com/hobby-programmer-5000.png?size=48" width="22" height="22" align="absmiddle" alt="hobby-programmer-5000" />
  <a href="https://github.com/hobby-programmer-5000"><code>@hobby-programmer-5000</code></a>
  &nbsp;×&nbsp;
  <img src="https://github.com/antigravity-bot.png?size=48" width="22" height="22" align="absmiddle" alt="antigravity-bot" />
  <a href="https://github.com/antigravity-bot"><code>@antigravity-bot</code></a>
  &nbsp;·&nbsp;
  <sub>Co-architected with Google Antigravity · MIT License</sub>
</p>
