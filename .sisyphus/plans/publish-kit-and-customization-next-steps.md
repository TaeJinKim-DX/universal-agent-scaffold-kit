# Publish Kit + Customization Next Steps

## TL;DR
> **Summary**: 현재 레포는 "범용 계약/문서/검증기" 중심의 킷이며, 커스터마이징은 `docs/universal-agent-interview.md`를 통해 "결정(Decision)"을 JSON manifest로 정리하는 단계까지 제공된다. 자동으로 질문을 던지는 인터랙티브 러너/CLI는 아직 이 레포에 포함되어 있지 않으므로, 배포 시 그 기대치를 README에 명확히 적는다.
> **Deliverables**: GitHub 배포 준비(라이선스/CI/README 명확화) + (선택) 인터뷰 러너 추가 계획
> **Effort**: Short
> **Parallel**: YES (2 waves)
> **Critical Path**: 배포 형태 결정(공개/사내) → 필수 메타/CI 추가 → 릴리즈/태그

## Context
### Original Request
- "지금은 customization이 아예 안된 초기설정만 된거란거지? 이 상태에서 깃허브에 올려서 뿌리면 되는가?"

### Current State (repo facts)
- 커스터마이징(결정 캡처) 가이드: `docs/universal-agent-interview.md` (Q0-Q12)
- 스캐폴드 생성 프롬프트: `agent-scaffold-infra-prompt.md` (REFERENCE에 `deployment_target=k8s_gitops` 스위치, 인터뷰 러너 권장)
- 계약(PRD): `UNIVERSAL_AGENT_PRD.md`
- 문서/스펙 컴플라이언스 검증기: `scripts/validate_docs.py` (stdlib-only, `python3 scripts/validate_docs.py`로 OK/FAIL)

## Work Objectives
### Core Objective
- 이 레포를 GitHub에 올려 재배포해도 혼란이 없도록 "무엇을 제공하는지/무엇을 아직 제공하지 않는지"를 명확히 하고, PR/CI에서 컴플라이언스가 자동으로 깨지지 않게 만든다.

### Must Have
- 공개/사내 배포 모두에서 사용자가 "이 레포는 실행 가능한 에이전트가 아니라 생성/계약 킷"임을 즉시 이해
- PR/브랜치에서 `scripts/validate_docs.py`가 자동 실행되어 문서 룰이 깨지면 실패

### Must NOT Have
- UNIVERSAL 섹션에 특정 벤더/프레임워크 강제 문구가 추가되는 흐름(자동/수동)
- 배포 직전에 비밀/토큰/내부 도메인 경로가 포함되는 것

## Decisions (confirmed)
- 배포 범위: 공개 오픈소스(Public repo)
- 라이선스: MIT

## Execution Strategy
### Wave 1 (foundation)
- 라이선스 결정 + 공개 배포 체크리스트 확정
- GitHub CI에서 validator 자동 실행 설계

### Wave 2 (polish + release)
- README/문서에서 커스터마이징 흐름(수동 인터뷰 vs 자동 러너) 기대치 명확화
- 릴리즈 태그/체인지로그 초안

## TODOs

- [ ] 1. 라이선스/공개 배포 메타데이터 셋 확정

  **What to do**:
  - MIT 라이선스로 `LICENSE` 파일을 추가한다.
  - Public repo 기준 문서(최소 `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`) 포함 여부를 확정한다.

  **Acceptance Criteria**:
  - [ ] `LICENSE` 파일이 존재하며, README에 라이선스가 표기된다.
  - [ ] `CONTRIBUTING.md`/`CODE_OF_CONDUCT.md`/`SECURITY.md` 포함 여부가 명시되고(추가했다면 파일이 존재한다).

- [ ] 2. GitHub Actions: validator 자동 실행 추가

  **What to do**:
  - `.github/workflows/validate-docs.yml` 추가
  - 트리거: `push`(default branch) + `pull_request`
  - 실행: `python3 scripts/validate_docs.py` 및 `python3 scripts/validate_docs.py --self-test`
  - 파이썬 버전: 3.11 (reference)

  **Acceptance Criteria**:
  - [ ] PR에서 validator가 실패하면 체크가 빨갛게 실패한다.
  - [ ] 로컬에서도 동일 커맨드가 `OK`를 출력한다.

- [ ] 3. README에 "커스터마이징은 어디서 일어나는가"를 명시

  **What to do**:
  - `docs/universal-agent-interview.md`로 결정 캡처 → `agent-contract.json`(manifest) 작성 → `agent-scaffold-infra-prompt.md`로 새 레포 생성 흐름을 5줄 이내로 정리한다.
  - "이 레포 자체에는 인터랙티브 질문 CLI(예: run_interview)가 포함되지 않는다"를 명확히 쓴다.

  **Acceptance Criteria**:
  - [ ] README 상단에서 30초 내로 사용 흐름을 이해 가능

- [ ] 4. (선택) 인터뷰 러너 제공 위치 결정

  **What to do**:
  - 옵션 1: 이 킷 레포에 `scripts/run_interview.py`를 추가(문서와 동일 Q0-Q12를 stdlib-only로 질문)
  - 옵션 2: "생성된 스캐폴드 레포"에만 포함(현재 프롬프트의 reference requirement 유지)
  - 권장: 옵션 2 유지 + README에서 "생성된 레포에 포함"을 명시(킷은 문서/계약/검증기에 집중)

  **Acceptance Criteria**:
  - [ ] 사용자 기대치(질문이 자동으로 나오나?) 혼란이 사라진다.

- [ ] 5. 릴리즈 방식 확정 및 v0.1.0 태그

  **What to do**:
  - 첫 공개라면 `v0.1.0` 태그 + 간단 릴리즈 노트(무엇이 들어있고, 무엇이 아직 없는지)
  - PUB인 경우: SECURITY.md(취약점 제보 경로) 여부도 결정

  **Acceptance Criteria**:
  - [ ] GitHub 릴리즈/태그 기준으로 소비자가 "안정된 스냅샷"을 가질 수 있다.

## Final Verification Wave
- [ ] F1. 문서 룰 회귀 점검: `python3 scripts/validate_docs.py` (must print `OK`)
- [ ] F2. README 온보딩 점검: 새 사용자 관점에서 2분 내 실행 흐름 이해 가능
