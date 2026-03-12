- Profiles를 `## UNIVERSAL REQUIREMENTS` 하위 `### Profiles`로 추가하고, `#### 10) Profiles (single / planner_executor / team_subagents)`로 프로필 ID 토큰을 문서 상단에서 안정적으로 노출했다.
- `planner_executor`의 계획은 안정 JSON(plan_json)로 정의하고, ordered steps/tool calls + 결정론적 직렬화(UTF-8, 키 사전식 정렬, 배열 순서 보존, 비결정적 값 분리)를 요구했다.
- `planner_executor`는 계획 아티팩트(artifacts)를 툴 실행 이전에 기록하고, 각 툴 호출을 `(correlation_id, step_id, call_id)`로 추적 가능하도록 명문화했다.
- `team_subagents`는 격리 경계(isolation boundaries)와 결정론적 합성(deterministic aggregation)을 위해 안정 정렬(stable ordering) + 네임스페이스(namespacing) + 충돌 해결(conflict resolution) 규칙을 고정했다.
## Task 1 learnings
- UNIVERSAL REQUIREMENTS에서는 벤더/프레임워크 이름을 금지하고, 불변 계약(invariants)만 MUST/MUST NOT로 규정한다.
- REFERENCE IMPLEMENTATION에서만 구체 스택 예시(Python, LangGraph, LiteLLM gateway 등)를 허용한다.
- CLI adapter는 필수, HTTP adapter는 optional로 계약에 명시한다.
- 오프라인 검증을 위해 를 명시하고, mock 모드에서는 네트워크 호출을 금지한다.

- (fix) 오프라인 검증은 LLM_PROVIDER=mock 모드를 기준으로 정의하고, mock 모드에서는 네트워크 호출을 금지한다.
## Task 2 learnings
- provider/plugin을 runtime 선택 단위로 정의하고, Config(config) 기반 선택 + capabilities report 기반 능력/제약 노출을 pluggable의 작동 정의로 고정했다.
- OrchestratorProvider/LLMClient/ToolRunner/MemoryProvider(optional) 인터페이스를 역할 중심으로 최소 계약(minimum contract)만 문서화해, 구현 다양성은 허용하되 결합 규칙은 강제했다.
- timeout/retry의 ownership을 orchestrator vs llm vs tool runner로 분리하고, 기본값/상한은 capabilities report로 노출하도록 했다.
- ValidationError/ProviderError/ToolError 최소 분류를 `errors[*]`로 정규화 매핑해, 어댑터/프로바이더별 비호환 에러 노출을 방지했다.

- (Task 4) `## UNIVERSAL REQUIREMENTS`에 결정론적 검증(Deterministic Verification) 하위 섹션을 추가하고, 기본 검증 문구를 영어 원문 그대로 포함했다: `LLM_PROVIDER=mock` + no API keys.
- (Task 4) mock 모드에서 외부 네트워크 호출을 전면 금지(MUST NOT)하고, 허용 접근(canned responses / golden transcript / record-replay optional)을 명시해 오프라인 CI 재현성을 고정했다.
- (Task 4) 응답 봉투 비교 시 MAY VARY vs MUST BE STABLE 필드를 분리해, `request_id`/`timings` 같은 변동 요소를 무시하고 `status`/`result`/`errors[*]` 안정성을 검증하도록 기준을 만들었다.

- (Task 5) `agent-scaffold-infra-prompt.md`를 capability-first 관점으로 재구성해, 불변조건(Core Invariants)과 변형(Providers/Profiles)을 분리했다.
- (Task 5) `## UNIVERSAL REQUIREMENTS`를 framework-agnostic으로 유지하고, LangGraph/LiteLLM 같은 구체 스택은 `## REFERENCE IMPLEMENTATION` 기본값(reference defaults)으로만 이동했다.
- (Task 5) 레포 트리 강제 대신, 필수 코어 디렉토리(core required directories) + provider/profile별 optional additions로 repo structure 요구를 완화했다.
- (Task 5) 금지 패턴(banned patterns)을 명시해 도메인 endpoint/SQL 전제/시크릿 로깅을 구조적으로 차단했다.
- (Task 5) reference-only 인터뷰 러너(`scripts/run_interview.py`) 요구를 추가해 Q0-Q12 옵션/기본값 기반으로 `agent-contract.json`을 생성하고, `LLM_PROVIDER=mock` 오프라인에서 동작하도록 했다.

- (Task 6) Added minimal machine-readable agent-contract manifest schema + example under `spec/`, keeping JSON Schema restricted to `type/properties/required/additionalProperties` only.
- (Task 6) Manifest keys align with PRD/scaffold reference ids: `profile` uses `single|planner_executor|team_subagents`, and `providers` requires `orchestrator|llm|tools` with optional `memory`.
- (Task 6) Kept schema stable with `additionalProperties: false`, while allowing optional boolean `capabilities` for adapters and verification.

## Task 10/11 learnings
- 인터뷰 문서에서 `REFERENCE MAPPING`을 경계로 vendor/framework 단어를 분리했다. (계획의 Q12 질문에 `LiteLLM`이 포함되므로, 해당 문자열이 경계 이전에 나오지 않게 배치)
- validator는 질문 블록(Q7/Q8/Q10/Q11/Q12)에서 `Options:` / `Recommended default:` 존재 여부를 presence-check로 검증하도록 추가했다.
