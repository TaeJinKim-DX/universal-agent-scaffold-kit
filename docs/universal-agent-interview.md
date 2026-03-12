# Universal Agent Interview Guide (Decision Capture)

> File purpose: Captures Q0-Q12 customization decisions and maps them to manifest/scaffold choices.

이 문서는 범용 Agent 런타임을 스캐폴드(scaffold)로 생성하기 전에, 요구사항을 결정(Decision)으로 정리하고 `agent-contract.json`(manifest)을 만드는 인터뷰 가이드다.

## Output

인터뷰의 결과는 아래 형태의 JSON manifest로 정리한다. (예: `agent-contract.json`)

필수(required) 필드:
- `version` (string)
- `profile` (string)
- `providers` (object)
  - `orchestrator` (object: `name`, `version`, `modes`)
  - `llm` (object: `name`, `version`, `modes`)
  - `tools` (object: `name`, `version`, `modes`)
  - `memory` (object: `name`, `version`, `modes`) (optional)

선택(optional) 필드(권장):
- `capabilities.adapters.cli` (boolean)
- `capabilities.adapters.http` (boolean)
- `capabilities.verification.mock_required` (boolean)

예시(minimal example):

```json
{
  "version": "1",
  "profile": "single",
  "providers": {
    "orchestrator": {"name": "reference-orchestrator", "version": "0.1.0", "modes": ["sync"]},
    "llm": {"name": "mock", "version": "0.1.0", "modes": ["sync"]},
    "tools": {"name": "inprocess", "version": "0.1.0", "modes": ["sync"]}
  },
  "capabilities": {
    "adapters": {"cli": true, "http": false},
    "verification": {"mock_required": true}
  }
}
```

## Interview UX Requirements

- Each question MUST be presented in this structure:
  - `What I'm asking` (1 sentence)
  - `Options` (3-5 options, plain language)
  - `Recommended default` (exactly 1)
  - `Pros/Cons` (1-2 bullets each option)
  - `Best for` (which project types)
  - `What changes in the scaffold` (explicit: which manifest fields and which artifacts/modules toggle)
- User-facing interview questions SHOULD default to Korean for KR users, while keys/IDs/schema tokens remain English.
- If the user answers free-form instead of picking an option:
  - The interviewer MUST map it to the closest option, explain why in 1-2 sentences, and allow override.
- The interview MUST start with project discovery (Q0) so recommendations are contextual.

## Recommendation

안전한 기본값(safe defaults)을 먼저 제안하고, 이후 답변(Q1~Q12)으로 필요 시 덮어쓴다.

### Safe Defaults (by Q0 archetype)

| Q0 archetype | Initial `profile` | Initial `orchestration_model` | Initial `memory_model` | Adapters | Approval posture |
|---|---|---|---|---|---|
| Chat assistant (no tools) | `single` | `chain` | `none` | `cli` only | `approval.mode=off` |
| Tool automation agent | `planner_executor` | `graph` | `none` | `cli` (+ optional `http`) | `approval.mode=on` |
| Extraction / classification pipeline | `single` | `chain` | `none` | `cli` only | `approval.mode=off` |
| RAG assistant | `single` | `graph` | `light_retrieval` | `cli` (+ optional `http`) | `approval.mode=off` |
| Research / analysis agent | `planner_executor` | `graph` | `light_retrieval` | `cli` (+ optional `http`) | `approval.mode=off` |
| Multi-agent team/subagents | `team_subagents` | `graph` | `none` | `cli` (+ optional `http`) | `approval.mode=off` |

### Option Quality Bar

- For the following questions, the doc MUST include a full option comparison (Options + Recommended default + Pros/Cons + Best for + What changes in the scaffold):
  - Q7 (Topology)
  - Q8 (Control flow / orchestration model)
  - Q10 (Offline verification)
  - Q11 (Deployment target)
  - Q12 (LLM hosting)
- “Recommended default” MUST be justified in 1-2 sentences and must be safe for new projects.
- The doc MUST include a “Safe Defaults” table keyed by Q0 archetype.

## Guardrails

- 이 문서는 도메인 예시(특정 업무 endpoint/데이터 스키마 등)를 포함하지 않는다.
- UNIVERSAL 성격의 결정은 특정 프레임워크/벤더를 강제하지 않는다.
- 오프라인 검증이 필요한 경우, `LLM_PROVIDER=mock`를 기준으로 네트워크 호출을 금지한다.

## REFERENCE MAPPING

아래 "Reference Mapping" 섹션만 참고(reference) 매핑이다. (예: 특정 라이브러리/게이트웨이/배포 타겟 이름)

## Interview Questions

### Exact Question Set (must appear verbatim as headings or numbered items)

- Q0. Project archetype: chat | tool automation | extraction/classification | RAG | research/analysis | multi-agent team
- Q1. Core goal: What is the agent’s primary job and output format? (1-2 examples of expected output)
- Q2. Runtime: Where does it run? (local/CI, server, container, serverless)
- Q3. Latency vs cost: interactive (<5s) vs batch vs async
- Q4. Data sensitivity: PII/secrets? retention rules? (low/med/high)
- Q5. Tooling: external network allowed? file writes allowed? (read-only vs mutating)
- Q6. Governance: approval gate needed for mutating/external calls? (on/off)
- Q7. Topology: single vs planner+executor vs team/subagents (describe why)
- Q8. Control flow: mostly linear vs heavy branching/loops/retries
- Q9. Memory/RAG: none vs light retrieval vs enterprise retrieval
- Q10. Verification: must run offline/no keys? (default YES)
- Q11. Deployment target (optional): local-only vs container vs k8s_gitops (GitLab CI + ArgoCD)
- Q12. LLM hosting: external API vs in-cluster gateway (LiteLLM) vs self-hosted model endpoint (optional)

### Manifest Mapping Rules (must be in the doc)

- Q0 sets initial defaults; later answers may override
- If Q7 indicates subagent/team decomposition -> `profile=team_subagents`
- Else if Q7 indicates explicit planning + execution separation -> `profile=planner_executor`
- Else -> `profile=single`
- If Q8 indicates heavy branching/loops -> `orchestration_model=graph` else `chain`
- If Q10 offline/no keys YES -> require `LLM_PROVIDER=mock` in verification + “no network in mock mode”
- If Q11 indicates k8s_gitops -> set `deployment_target=k8s_gitops` and include reference artifacts (deploy/k8s, infra/gitlab, infra/argocd)

### Q0. Project archetype

What I'm asking
프로젝트 유형(archetype)을 고르면 이후 기본값을 안전하게 추천할 수 있다.

Options
- A) Chat assistant (no tools)
- B) Tool automation agent
- C) Extraction / classification pipeline
- D) RAG assistant
- E) Research / analysis agent
- F) Multi-agent team/subagents

Recommended default
- A) Chat assistant (no tools)

Pros/Cons
- A) Pros: 가장 단순, 구현/검증 부담이 낮음; Cons: 툴/부작용 자동화에는 부적합
- B) Pros: 승인/재시도/로그 등 가드레일에 유리; Cons: 구조가 복잡해짐
- C) Pros: 출력 포맷/검증 중심으로 단순화 가능; Cons: 상호작용성은 낮음
- D) Pros: 검색/근거 기반 답변에 적합; Cons: 데이터 커넥터/권한 등 고려 필요
- E) Pros: 아티팩트/인용/멀티스텝에 적합; Cons: 비용/지연이 커질 수 있음
- F) Pros: 병렬 분해/합성에 강함; Cons: 합성 규칙/관측이 어려움

Best for
- 빠른 시작/불확실성이 큰 초기 프로젝트는 단순한 archetype으로 시작 후 확장

What changes in the scaffold
- sets initial defaults for `profile`, `orchestration_model`, `memory_model`, adapters, and approval posture

### Q1. Core goal: What is the agent’s primary job and output format? (1-2 examples of expected output)

What I'm asking
에이전트의 1차 목표와 출력 포맷(예시 1-2개)을 정의한다.

Options
- Natural language answer only
- JSON-first (strict structured output)
- Mixed (human text + machine JSON)

Recommended default
- Mixed (human text + machine JSON)

Pros/Cons
- Natural language: Pros 간단; Cons 자동 검증/연동이 어려움
- JSON-first: Pros 검증/연동 쉬움; Cons 초기 프롬프트/스키마 비용
- Mixed: Pros 사용자/시스템 모두 만족; Cons 두 출력 유지 필요

Best for
- Mixed: 대부분의 제품/플랫폼 통합

What changes in the scaffold
- influences `response_envelope.result` shape and validation rules

### Q2. Runtime: Where does it run? (local/CI, server, container, serverless)

What I'm asking
실행 환경에 따라 배포/관측/권한 모델이 달라진다.

Options
- local/CI only
- server (VM/baremetal)
- container
- serverless

Recommended default
- container

Pros/Cons
- local/CI: Pros 가장 단순; Cons 운영/확장 한계
- server: Pros 제약 적음; Cons 환경 편차
- container: Pros 이식성/재현성; Cons 이미지/런타임 관리 필요
- serverless: Pros 운영 간소; Cons 런타임 제약/콜드스타트

Best for
- container: 팀 개발/테스트/배포 표준화

What changes in the scaffold
- sets deployment packaging defaults; may add container metadata

### Q3. Latency vs cost: interactive (<5s) vs batch vs async

What I'm asking
대기시간/비용/처리량 목표를 선택한다.

Options
- interactive (<5s)
- batch
- async job

Recommended default
- interactive (<5s)

Pros/Cons
- interactive: Pros UX 좋음; Cons 비용/최적화 필요
- batch: Pros 비용 절감; Cons 응답 지연
- async: Pros 큰 작업에 적합; Cons 큐/상태 필요

Best for
- interactive: 챗/도구 보조

What changes in the scaffold
- affects timeouts/retry defaults and whether async runner is needed

### Q4. Data sensitivity: PII/secrets? retention rules? (low/med/high)

What I'm asking
데이터 민감도는 로깅/저장/접근통제를 바꾼다.

Options
- low
- med
- high

Recommended default
- med

Pros/Cons
- low: Pros 개발 간단; Cons 보안 기대치 낮음
- med: Pros 실무 기본; Cons 일부 마스킹 필요
- high: Pros 규정/감사에 유리; Cons 운영/규정 비용

Best for
- med: 대부분의 내부/외부 서비스

What changes in the scaffold
- tightens redaction/log policy and storage defaults

### Q5. Tooling: external network allowed? file writes allowed? (read-only vs mutating)

What I'm asking
툴 실행 범위(네트워크/파일 쓰기)가 안전/승인 정책을 결정한다.

Options
- read-only (no file writes; limited network)
- mutating (file writes allowed)
- networked (external calls allowed)

Recommended default
- read-only

Pros/Cons
- read-only: Pros 안전; Cons 자동화 한계
- mutating: Pros 작업 자동화; Cons 승인/감사 필요
- networked: Pros 통합 용이; Cons 키/보안/정책 강화 필요

Best for
- read-only: 초기/보수적 환경

What changes in the scaffold
- sets tool sandbox policy + approval gates + capabilities report

### Q6. Governance: approval gate needed for mutating/external calls? (on/off)

What I'm asking
부작용(side effect) 전에 승인(approval) 게이트가 필요한지 결정한다.

Options
- on
- off

Recommended default
- on (if mutating/networked), else off

Pros/Cons
- on: Pros 안전/감사; Cons 마찰/속도 저하
- off: Pros 빠름; Cons 실수 위험

Best for
- on: 파일 변경/외부 호출이 있는 도구 자동화

What changes in the scaffold
- sets `approval.mode` and adds policy/approval module wiring

### Q7. Topology: single vs planner+executor vs team/subagents (describe why)

What I'm asking
에이전트 구조(토폴로지)를 선택한다.

Options
(see option card below)

Recommended default
(see option card below)

Pros/Cons
(see option card below)

Best for
(see option card below)

What changes in the scaffold
(see option card below)

Copy/Paste Option Cards
- Q7 (Topology / profile)
  - Options:
    - `single` (단일 에이전트): 가장 단순한 구조
    - `planner_executor` (플래너/실행 분리): 계획 생성과 실행(툴/부작용)을 분리
    - `team_subagents` (팀/서브에이전트): 역할별로 분해/병렬 실행 후 합성
  - Recommended default: `single`
  - Pros/Cons:
    - single: Pros 단순/구현 빠름; Cons 복잡한 승인/재시도 제어는 한계
    - planner_executor: Pros 계획-실행 분리로 통제력 높음; Cons 구조와 구현 복잡도 증가
    - team_subagents: Pros 역할 분담/병렬화에 유리; Cons 운영/관측/디버깅 난이도 상승
  - Best for:
    - single: 챗봇/단순 RAG/선형 파이프라인
    - planner_executor: 툴 자동화, 변경 작업(파일/DB), 승인 게이트
    - team_subagents: 복잡한 리서치/코드+리서치 혼합, 병렬로 결과를 모아야 하는 경우
  - What changes in the scaffold:
    - sets `profile` in manifest
    - planner_executor/team_subagents: plan/artifact 로그 + subagent 레지스트리/어그리게이터 모듈 필요

### Q8. Control flow: mostly linear vs heavy branching/loops/retries

What I'm asking
control flow 모델을 결정한다.

Options
(see option card below)

Recommended default
(see option card below)

Pros/Cons
(see option card below)

Best for
(see option card below)

What changes in the scaffold
(see option card below)

Copy/Paste Option Cards
- Q8 (Control flow / orchestration_model)
  - Options:
    - `chain` (선형): 단계가 대부분 고정 순서
    - `graph` (분기/루프): 조건 분기, 재시도, 루프(툴-생각-검증) 필요
  - Recommended default: `graph`
  - Pros/Cons:
    - chain: Pros 구현/이해 쉬움; Cons 예외/재시도/분기 처리 유연성 낮음
    - graph: Pros 분기/재시도/승인 등 복합 제어에 유리; Cons 상태관리/테스트 복잡도 증가
  - Best for:
    - chain: 추출/분류/ETL 같은 순방향 처리
    - graph: 에이전트(툴, 재시도, 승인, 다중 라우팅)
  - What changes in the scaffold:
    - sets `orchestration_model` in manifest
    - graph: 상태(state) + 체크포인트/재시도 정책(또는 동등 기능) 요구

### Q9. Memory/RAG: none vs light retrieval vs enterprise retrieval

What I'm asking
메모리/검색 요구를 결정한다.

Options
- none
- light retrieval
- enterprise retrieval

Recommended default
- none (RAG가 만족한 거리면 light retrieval)

Pros/Cons
- none: Pros 단순; Cons 장기 문맥 한계
- light retrieval: Pros 간단한 문서/임베딩 연동; Cons 컨텐츠 관리 필요
- enterprise retrieval: Pros ACL/풀텍스트/연합 검색; Cons 아키텍처가 커짐

Best for
- light retrieval: 사내 문서가 초기 소스를 위해 잘 정리된 경우

What changes in the scaffold
- may add MemoryProvider wiring and retrieval adapters; updates capabilities report

### Q10. Verification: must run offline/no keys? (default YES)

What I'm asking
오프라인(키 없이)로도 검증을 실행해야 하는지 결정한다.

Options
(see option card below)

Recommended default
(see option card below)

Pros/Cons
(see option card below)

Best for
(see option card below)

What changes in the scaffold
(see option card below)

Copy/Paste Option Cards
- Q10 (Offline verification)
  - Options:
    - `yes` (기본): API 키 없이도 smoke/eval 가능(LLM mock)
    - `no`: 실 LLM 호출 기반 테스트 허용
  - Recommended default: `yes`
  - Pros/Cons:
    - yes: Pros 재현성/보안/CI 안정성 높음; Cons 실제 모델 품질 확인은 별도 필요
    - no: Pros 빠른 실제품질 점검 가능; Cons 키/네트워크 의존으로 회귀 안정성 저하
  - Best for:
    - yes: CI 안정성/재현성, 보안(키 없이 가능)
    - no: 빠른 프로토타입(단, 회귀 테스트가 흔들림)
  - What changes in the scaffold:
    - sets `capabilities.verification.mock_required` and enforces “no network in mock mode”

### Q11. Deployment target (optional): local-only vs container vs k8s_gitops (GitLab CI + ArgoCD)

What I'm asking
배포 타겟을 선택한다.

Options
(see option card below)

Recommended default
(see option card below)

Pros/Cons
(see option card below)

Best for
(see option card below)

What changes in the scaffold
(see option card below)

Copy/Paste Option Cards
- Q11 (Deployment target / deployment_target)
  - Options:
    - `local_only`: CLI 중심(서버 배포 없음)
    - `container`: 컨테이너 실행(로컬/서버)
    - `k8s_gitops`: Kubernetes + GitLab CI + ArgoCD
  - Recommended default: `container`
  - Pros/Cons:
    - local_only: Pros 가장 빠른 실험; Cons 운영/확장/협업에 한계
    - container: Pros 이식성/재현성/배포 표준화; Cons 컨테이너 러닝커브 필요
    - k8s_gitops: Pros 운영 자동화/표준화/관측성; Cons 초기 설정/운영 복잡도 높음
  - Best for:
    - local_only: 개인/팀 실험, 배포 불필요
    - container: 단일 서비스 배포/이식성
    - k8s_gitops: 멀티 환경(DEV/STG/PROD), 운영/관측 표준화
  - What changes in the scaffold:
    - sets `deployment_target`
    - k8s_gitops: `deploy/k8s/`, `infra/gitlab/`, `infra/argocd/` 생성(REFERENCE 전용)

### Q12. LLM hosting: external API vs in-cluster gateway (LiteLLM) vs self-hosted model endpoint (optional)

What I'm asking
LLM 호스팅 방식을 선택한다.

Options
(see option card below)

Recommended default
(see option card below)

Pros/Cons
(see option card below)

Best for
(see option card below)

What changes in the scaffold
(see option card below)

Copy/Paste Option Cards
- Q12 (LLM hosting / llm_hosting)
  - Options:
    - `gateway_in_cluster`: 클러스터 내 LLM 게이트웨이(라우팅/폴백/키 중앙화)
    - `direct_api`: 애플리케이션에서 외부 LLM API 직접 호출
    - `self_hosted_endpoint`: 자체 호스팅 모델 엔드포인트(vLLM 등)
  - Recommended default: `gateway_in_cluster`
  - Pros/Cons:
    - gateway_in_cluster: Pros 정책/키/관측 중앙화; Cons 게이트웨이 운영비용 발생
    - direct_api: Pros 가장 단순한 시작; Cons 키 분산/벤더 종속 가능성
    - self_hosted_endpoint: Pros 데이터 주권/장기 비용 제어; Cons 인프라 운영 난이도 높음
  - Best for:
    - gateway_in_cluster: 멀티 모델/멀티 프로바이더, 관측/정책/키 중앙화, 장애 폴백
    - direct_api: 가장 단순, 인프라 최소
    - self_hosted_endpoint: 데이터 주권/장기 비용 최적화(운영 난이도↑)
  - What changes in the scaffold:
    - sets `llm_hosting` and LLM provider wiring
    - gateway: 중앙 라우팅 설정/metrics
    - self_hosted: 엔드포인트 헬스체크/리소스 설정(REFERENCE 전용)

### Reference Mapping (for REFERENCE IMPLEMENTATION section only)

- Orchestration library:
  - Default: LangGraph for tool-using agents, multi-step control flow, or multi-agent/team patterns.
  - Use LangChain for simple linear (non-cyclic) pipelines.
  - Custom orchestration only for specialized runtime constraints.
- LLM integration:
  - Default (this org): in-cluster LiteLLM Gateway (routing/fallbacks, centralized keys, Prometheus metrics).
  - Direct provider calls only for minimal complexity prototypes.
  - Self-hosted endpoints for strict sovereignty or high-volume cost reasons.
