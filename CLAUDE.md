# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Repository Is

This is `devncat` — a **Claude Code plugin marketplace** that bundles eight plugins as git submodules under `plugins/`. It is NOT a Flutter application itself; it provides Claude Code skills/commands for Flutter development and other workflows.

GitHub: `vp-k/devncat`

## Repository Structure

```
.claude-plugin/marketplace.json   # Marketplace manifest (lists 8 plugins)
plugins/
├── flutter-craft/                 # Git submodule → vp-k/flutter-craft
├── design-polish/                 # Git submodule → vp-k/design-polish
├── auto-complete-loop/            # Git submodule → vp-k/auto-complete-loop
├── godot-craft/                   # Git submodule → vp-k/godot-craft
├── multi-ai-roundtable/           # Git submodule → vp-k/multi-ai-roundtable
├── product-discovery/             # Git submodule → vp-k/product-discovery
├── open-reach/                    # Git submodule → vp-k/open-reach
└── web-pipeline/                  # Git submodule → vp-k/web-pipeline
```

## Plugins

> 플러그인마다 하는 일, 주요 명령, 지켜야 할 경계만 쓴다. 버전별 변경 내역은 `plugins/<플러그인>/CHANGELOG.md`에 쓰고, 여기에는 쓰지 않는다.
> 상한: 파일 전체 20,000바이트, 플러그인 설명 5줄, 이 섹션의 한 줄 300자. 설명 줄에서 빈 줄, `Key command` 줄, `릴리스 기록:` 줄은 세지 않는다.
> `scripts/check-claude-md.py`가 커밋 때 이 상한을 검사하고, 넘으면 커밋을 막는다. 이 섹션에 릴리스 노트가 쌓여 파일이 74KB까지 커진 적이 있다.

### flutter-craft (v1.4.2)
Flutter Feature-Driven Development with Clean Architecture. Provides a full workflow: brainstorm → plan → execute → verify → finish. Enforces Clean Architecture layer order (domain → data → presentation) and priority-based testing (Repository → State → Widget).

Key commands: `/brainstorm`, `/plan`, `/execute`

### design-polish (v2.8.3)
Design polishing with WCAG accessibility checks. Has a built-in BM25 search engine over design knowledge (styles, palettes, typography pairings; counts in `node scripts/search.cjs --help`). Requires `npm install` for puppeteer + axe-core (see "design-polish Setup").
Health Score는 렌더 DOM 실측으로 매긴다. 적용 뒤에는 다시 캡처해 before/after를 비교하고, 회귀면 롤백한다.
디자인 계약(`.design-polish/DESIGN.md` + `design-decisions.json`)을 저장해 두고, 토큰 드리프트 래칫이 기존 위반은 동결하고 신규 위반만 막는다.
가독성·상투 패턴 린트(DP-R/DP-P)는 보고 전용이라 점수에 들어가지 않는다. 단위테스트는 `npm test`.
**계약:** auto-complete-loop `design.sh`가 읽는 `health-score.json` 필드(score/styleMode/regression/tokenDrift)는 이름과 의미를 바꾸지 않는다. 필드는 추가만 한다.

릴리스 기록: `plugins/design-polish/CHANGELOG.md`

Key commands: `/design-polish`, `/design-renewal`

### auto-complete-loop (v4.27.3)
AI coding completion framework with Ralph Loop + DoD/SPEC/TDD verification. Orchestrates full project lifecycle: PM Planning → Doc Planning → Implementation → Code Review → Verification.

Key command: `/full-auto <requirements>` (runs all phases), plus standalone commands like `/plan-docs-full` (PM + Doc planning only with 4 strict gates), `/code-review-loop`, `/plan-docs-auto`, `/implement-docs-auto`

리뷰 모드: `solo`(Claude 서브에이전트 3개 병렬, 폴백 순차) / `codex`(기본, Claude+codex 2자) / `dual`(codex 2회 분할 병렬 독립 리뷰+Claude, 3자) / `teams`.
게이트 결과는 스크립트만 `verification.json`에 기록하고, stop-hook이 그 기록을 fail-closed로 검사한다. 모델 자기신고로는 완주할 수 없다.
기획 Phase가 인수 테스트와 SPEC을 해시로 동결한다. 바꾸려면 사용자 승인을 받아 `acceptance-unlock` 후 재동결한다. 결정은 `shared-gate.sh record-decision`으로 이유와 함께 `.claude/acl-decisions.jsonl`에 남긴다. 테스트는 `tests/*.bats`, 검사를 더하는 기준은 `CONTRIBUTING.md`.
보고 작성 규칙의 단일 출처는 `rules/report-writing-rules.md`이고, session-start 훅이 매 세션 주입한다. 규칙을 바꿀 때는 그 파일만 고친다.

릴리스 기록: `plugins/auto-complete-loop/CHANGELOG.md`

### godot-craft (v1.3.1)
텍스트 한 줄로 플레이 가능한 Godot 4 게임을 자율 생성하는 6-Phase 파이프라인 (Concept → Scaffold → Implement → Test → Review → Verify). 이미지 에셋 생성(Gemini API/Flux/Worker)과 Gemini Flash 기반 Visual QA 포함.

### product-discovery (v1.1.1)
제품 발견 도구. 사용자 인터뷰 준비/분석 (The Mom Test) + 출시 후 분석 (지표 추천/회고/런치 분석/경쟁 구도). auto-complete-loop v4.0.0에서 분리됨.

Key commands: `/interview-prep <기획문서>`, `/interview-summary <녹취>`, `/post-analysis [--only metrics|retro|launch|competitive]`

### multi-ai-roundtable (v2.1.0)
AI 토론 워크플로우. 실제 codex 바이너리를 Bash로 직접 호출해 비판적 관점을 수집하고, 여기에 Claude의 창의적 대안 관점을 더한 뒤, Claude가 중재·합성하여 합의 로드맵을 도출하고 병렬 에이전트로 실행. quota 감지 시 즉시 Claude 폴백. (종료된 gemini CLI를 두 번째 외부 CLI에서 제거 — v2.0.0. 이제 외부 CLI는 codex 하나)

Key command: `/roundtable <프로젝트 경로 또는 설명>`

### open-reach (v2.2.1)
리서치 중 공개 소스가 표준 fetch(WebFetch/curl)로 막혔을 때(WAF 403·JS 챌린지·봇 차단) 쓰는 도구. 허용되는 공개 접근 경로를 차례로 시도해 성공하면 본문 마크다운을, 실패하면 분류된 사유와 시도 이력(attempts)을 남긴다.
티어: HTTP(T1, `curl_cffi`가 있으면 TLS 임퍼소네이션), 자기선언 대체 경로(선언된 feed·amphtml·oembed 등만), Phase 0 공개 플랫폼 어댑터, 브라우저(T2, `--allow-browser` opt-in), 공개 아카이브(Wayback, 마지막 티어).
**경계(NG-1~NG-13)는 코드 정책 계층에서 fail-closed로 강제하고, 완화·개정은 사용자 승인 없이 하지 않는다.** 로그인월·페이월은 돌파하지 않고 보고만 한다(종료코드 2). 인증 우회·CAPTCHA 해결·프록시 로테이션·지속 신원 위장은 없고, 경계 사유로는 아카이브 티어에 들어가지 않는다.
호스트당 동시성 1 + 최소 간격 1.0s, SSRF 차단, 취득 본문 미보관. 재귀 링크 추적은 두지 않는다. robots.txt는 기본 미조회이고 `--respect-robots`로 차단을 복원한다.
CLI: `python -m open_reach.engine {fetch|search|explain|bench|compare|baseline|refresh}`. 순수 표준 라이브러리로 동작한다.

릴리스 기록: `plugins/open-reach/CHANGELOG.md`

Key command: `/open-reach <URL>` (배치 `fetch --batch`, 검색 `search "<질의>"`)

### web-pipeline (v2.18.0)
웹 프로젝트에 위험 등급(T0–T4), 추적되는 작업(`Docs/Work/<TaskId>/`), 실제 검증 증거, 승인 게이트, 내구성 있는 작업 큐를 도입·운영하는 파이프라인. 엔진(Python 3.11+)은 프로젝트 안에 복사되어 `python -m web_pipeline …`로 돌고, 플러그인은 도입·진단·업그레이드·복원만 맡는다(`scripts/pipeline.py`, kit 해시 검증). 표준 정책은 로컬 리뷰 + 사용자 영수증, 엄격 정책은 서명. codex-web-pipeline 2.10.1에서 이어짐.

Key commands: `/web-pipeline:adopt`, `/web-pipeline:status`, `/web-pipeline:task <TaskId>`, `/web-pipeline:loop`, `/web-pipeline:upgrade`

## Plugin Architecture

Each plugin follows the Claude Code plugin structure:
- `.claude-plugin/plugin.json` — Plugin metadata
- `commands/*.md` — Slash commands (user-invocable)
- `skills/*/SKILL.md` — Skills (auto-triggered or referenced by commands)
- `hooks/` — Lifecycle hooks (e.g., session-start, stop-hook)
- `rules/` — Shared rules injected into context
- `agents/` — Agent definitions

## Key Scripts

- `plugins/auto-complete-loop/scripts/shared-gate.sh` — Central quality gate utility. Subcommands: `init`, `status`, `update-step`, `quality-gate`, `secret-scan`, `record-error`, etc. Used by all auto-complete-loop workflows.
- `plugins/design-polish/scripts/search.cjs` — BM25 search over design JSON data
- `plugins/design-polish/scripts/capture.cjs` — Puppeteer screenshot + axe-core WCAG check

## ⚠️ 커밋/푸시 규칙 — 반드시 읽고 따를 것

> **`plugins/` 내 각 폴더는 독립 git 레포의 서브모듈입니다.**
> 플러그인 코드를 수정하면 **해당 플러그인 폴더에서** 커밋/푸시해야 합니다.
> 이 루트 레포에서 커밋하면 서브모듈 참조만 업데이트됩니다.
>
> **마켓플레이스 배포 경로**: `.claude-plugin/marketplace.json`의 각 플러그인 `source`는
> **HTTPS git URL 직접 참조**(`{"source": "url", "url": "https://github.com/vp-k/<플러그인>.git"}`)다.
> 이유: ① `/plugin marketplace add`가 plain clone만 수행해 서브모듈이 초기화되지 않으므로
> 상대 경로(`./plugins/...`)는 원격 사용자에게 빈 디렉토리가 됨, ② `{"source": "github", "repo": ...}`
> 형식은 SSH(`git@github.com:`)로 clone해 **SSH 키 없는 사용자의 설치가 실패**함 (실측 검증).
> 따라서 **플러그인 레포에 푸시해도 설치본은 바로 바뀌지 않는다.** 사용자는
> `claude plugin marketplace update devncat` → `claude plugin update <플러그인>@devncat` → Claude Code 재시작
> 순서로 받는다 (루트 서브모듈 ref 갱신은 이 모노레포 체크아웃의 정합용으로 계속 유지).

### 플러그인 코드 수정 후 커밋/푸시 순서

```bash
# 1️⃣ 해당 플러그인 폴더로 이동하여 커밋/푸시
cd plugins/auto-complete-loop    # (또는 design-polish, flutter-craft)
git add <수정한 파일>
git commit -m "메시지"
git push

# 2️⃣ 루트로 돌아와서 서브모듈 참조 업데이트
cd <project-root>
git add plugins/auto-complete-loop
git commit -m "chore: update auto-complete-loop submodule ref"
git push
```

### ✅ 버전 업데이트 규칙 — 커밋 전 반드시 확인

플러그인 동작/기능에 변화가 있는 커밋이면 **푸시 전에 반드시 버전을 올린다.** 잊으면 사용자가 받는 마켓플레이스 캐시가 갱신되지 않거나, 변경 사항을 추적할 수 없게 된다.

**무엇을 바꾸나:**

1. `plugins/<플러그인>/.claude-plugin/plugin.json`의 `version` 필드 (필수)
2. 해당 플러그인의 메인 `SKILL.md` frontmatter `version` 필드 (있는 경우)
3. 루트 `CLAUDE.md`의 "Plugins" 섹션에 적힌 버전 표시만 (예: `### multi-ai-roundtable (v1.1.0)`). 설명에 변경 내역을 덧붙이지 않는다
4. 플러그인의 `CHANGELOG.md` 맨 위에 새 버전 절 추가 (파일이 없으면 만든다). 릴리스 노트는 여기에만 쓴다

**SemVer 가이드 (`MAJOR.MINOR.PATCH`):**

| 범위 | 예시 |
|------|------|
| **PATCH** (예: 1.1.0 → 1.1.1) | 오탈자, 문구 수정, 작은 버그픽스, 동작 변화 없음 |
| **MINOR** (예: 1.0.0 → 1.1.0) | 새 명령/플래그 추가, 기존 동작 보강(하위호환), Phase 흐름 재구성 |
| **MAJOR** (예: 1.x → 2.0) | 기존 명령/인자 호환성 깨는 변경, 동작 패러다임 변경 |

**커밋 흐름에서의 위치:**

```
플러그인 폴더(서브모듈)에서
  └─ ① 코드 수정
  └─ ② plugin.json / SKILL.md frontmatter version 변경 + CHANGELOG.md 맨 위에 절 추가 ← 잊지 마
  └─ ③ git add → commit → push

루트로 돌아와서
  └─ ④ CLAUDE.md Plugins 섹션의 버전 표기만 갱신 (필요 시, 변경 내역은 쓰지 않음)
  └─ ⑤ git add plugins/<플러그인> [+ CLAUDE.md] → commit → push
```

루트 커밋 메시지에는 새 버전을 명시한다 (예: `chore: update multi-ai-roundtable submodule ref (v1.1.0 — deterministic CLI invocation)`).

순수 문서 정정(README 오탈자 등)으로 동작이 안 바뀐다면 PATCH도 생략 가능하지만, 의심되면 **올린다**.

### ❌ 절대 하지 말 것

- **루트에서 `plugins/` 내부 파일을 직접 `git add`하지 않는다** — 서브모듈이 깨짐
- **코드 리뷰 등 자동화 수정 후 루트에서만 커밋하지 않는다** — 각 플러그인 레포에 먼저 푸시
- **버전 안 올리고 동작 변경을 푸시하지 않는다** — 위 "버전 업데이트 규칙" 참조
- **루트 CLAUDE.md의 플러그인 설명에 릴리스 노트를 쓰지 않는다** — 플러그인 `CHANGELOG.md`에 쓴다

### 서브모듈 기본 명령

```bash
# 클론 후 서브모듈 초기화
git submodule init && git submodule update

# 클론 후 한 번: 커밋 때 CLAUDE.md 크기 검사 켜기 (.githooks/pre-commit)
git config core.hooksPath .githooks

# 모든 서브모듈 최신으로 업데이트
git submodule foreach 'git checkout main && git pull'

# 서브모듈 상태 확인 (mode 160000이어야 정상)
git ls-tree HEAD plugins/
```

## design-polish Setup

```bash
cd plugins/design-polish && npm install
```

Required for screenshot capture and WCAG checks. Environment variables: `BASE_URL` (default: `http://localhost:3000`), `FULL_PAGE`, `WAIT_TIME`, `TIMEOUT`.
