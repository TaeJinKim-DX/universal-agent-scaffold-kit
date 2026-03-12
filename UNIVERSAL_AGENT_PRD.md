# Universal Agent PRD (Contracts & Invariants)

> File purpose: Defines framework-agnostic runtime contracts and invariants that every generated implementation must preserve.

이 문서는 특정 프레임워크/벤더에 종속되지 않는 범용 에이전트(agent) 런타임의 계약(contract)과 불변조건(invariants)을 정의한다.
구현은 교체 가능한 구성요소(provider)와 실행 토폴로지(profile)로 분리하며, 모든 어댑터(adapter)는 동일한 응답 봉투(response envelope)를 반환한다.

- 목표(goal): 재사용 가능한 핵심 계약(core contracts) + 교체 가능한 변형(variants)을 명확히 분리
- 비목표(non-goals): 특정 도메인 입력/출력 스키마, 특정 엔드포인트, 특정 저장소 스키마를 규정하지 않음

## UNIVERSAL REQUIREMENTS

### Core Invariants

#### Response Envelope (response envelope)
- MUST: 모든 어댑터(adapter)는 동일한 응답 봉투(response envelope)를 반환한다. (CLI/HTTP/기타 전부)
- MUST: 응답 봉투에는 최소한 `request_id`, `status`, `result`, `errors`, `timings`가 포함된다. (`result`의 내부 구조는 변형 가능)
- MUST: `errors`는 리스트(list)이며, 각 항목은 `code`, `message`, `stage`(예: `plan`/`act`/`evaluate`)를 포함할 수 있다.
- MUST NOT: 어댑터별로 서로 다른 최상위 응답 스키마를 사용하지 않는다.

#### Adapter Contract (adapters; CLI required, HTTP optional)
- MUST: CLI 어댑터(CLI adapter)는 항상 제공된다. (로컬 실행, CI 검증, 오프라인 평가에 필수)
- MUST: HTTP 어댑터(HTTP adapter)는 선택 사항(optional)이며, 존재하더라도 핵심 계약(core contracts)을 변경하지 않는다.
- MUST: 모든 어댑터는 동일한 오케스트레이션 엔트리포인트(orchestration entrypoint)를 호출한다.
- MUST NOT: HTTP 존재 여부가 필수 요구사항이 되지 않도록(=HTTP 없이는 동작 불가) 설계하지 않는다.

#### Orchestration Entrypoint (orchestration entrypoint)
- MUST: 단일하고 안정적인 실행 진입점(entrypoint)을 제공한다. (예: `run_agent(input, *, request_id=None) -> response_envelope`)
- MUST: 엔트리포인트는 (a) 입력 정규화(normalization) (b) 계획(plan) (c) 실행(act) (d) 평가(evaluate) (e) 응답 생성(respond)을 포함하는 제어 흐름(control flow)을 책임진다.
- MUST: 실행 과정의 주요 단계(stage)별로 `timings`를 채울 수 있어야 한다.
- MUST NOT: 어댑터가 계획/실행 로직을 복제하거나 우회하지 않는다.

#### Tool Execution (tool execution)
- MUST: 툴(tool)은 명시적으로 등록(registered)되고, 표준화된 실행기(tool runner)를 통해서만 호출된다.
- MUST: 툴 호출은 입력/출력/소요시간/에러를 구조화(structured)된 형태로 기록할 수 있어야 한다. (저장소/관측 가능성의 최소 기준)
- MUST: 툴 실행에는 타임아웃(timeout)과 취소(cancellation) 가능성을 고려한 계약(예: `timeout_sec`)이 존재해야 한다.
- MUST NOT: 툴 실행이 암묵적(side-effect hidden)으로 발생하거나, 외부 호출/파일 변경이 로깅/정책 없이 수행되지 않는다.

#### Policy / Approval (policy, approval)
- MUST: 위험한 동작(예: 외부 네트워크 호출, 상태 변경, 파일 쓰기 등)은 정책(policy) 분류를 통해 식별될 수 있어야 한다.
- MUST: 승인(approval) 게이트는 구성(config)으로 켜고 끌 수 있으며, 켜진 경우 mutating/external 동작은 승인 없이는 실행되지 않는다.
- MUST: 정책 위반 또는 승인 거부는 응답 봉투의 `status`/`errors`로 일관되게 표현된다.
- MUST NOT: 시크릿(secret) 또는 민감정보(PII 등)를 로그/아티팩트에 평문으로 저장하지 않는다.

#### Storage / Observability / Evaluation (storage, observability, evaluation)
- MUST: 저장소(storage)는 (최소) 요청(request)과 결과(result) 그리고 선택적으로 실행 로그(artifacts)를 지속(persist)할 수 있다.
- MUST: 관측성(observability)은 요청 단위 상관관계(correlation)를 제공한다. (예: `request_id` 기반)
- MUST: 로그(logging)는 구조화(structured)된 이벤트(event) 형태로 남길 수 있으며, 민감정보는 마스킹(redaction)된다.
- MUST: 검증/평가(verification/evaluation)는 오프라인(offline)에서도 실행 가능해야 하며, 외부 키(API keys) 없이도 기본 smoke/eval을 수행할 수 있어야 한다.
- MUST NOT: 검증이 외부 서비스 의존(네트워크/키 필수)으로 고정되지 않는다.

#### Layering Invariants (core / providers / profiles)
- MUST: 핵심 계약(core contracts)은 어떤 구체 구현(provider implementation)에도 의존(import)하지 않는다.
- MUST: provider 구현은 오직 core의 인터페이스(interface)에만 의존한다.
- MUST: profile은 provider를 인터페이스를 통해 조합(compose)하며, 구체 구현에 하드코딩되지 않는다.
- MUST NOT: 순환 의존(cyclic dependency) 또는 상위 레이어가 하위 레이어 구현을 직접 참조하는 구조를 만들지 않는다.

#### Explicit Invariants vs Variants (invariants vs variants)
- MUST: 이 문서의 `## UNIVERSAL REQUIREMENTS`는 불변조건(invariants)만을 규정한다.
- MUST: 특정 기술 선택(프레임워크, 벤더, 배포 플랫폼)은 `## REFERENCE IMPLEMENTATION` 또는 별도의 프로필/프로바이더 문서로만 기술한다.
- MUST NOT: `UNIVERSAL REQUIREMENTS`에 특정 라이브러리/벤더/플랫폼을 강제(MUST use ...)하는 문장을 포함하지 않는다.


### Deterministic Verification (mock / record-replay)

- MUST: 문서/스펙의 기본 검증(default verification)은 오프라인(offline)에서 동작해야 한다.
- MUST: 아래 문장을 `## UNIVERSAL REQUIREMENTS`에 **그대로** 포함한다.
  - default verification runs with `LLM_PROVIDER=mock` and requires no API keys.
- MUST: `mock` provider(mock provider)는 외부 네트워크(network)와 외부 키(API keys) 없이 smoke/eval을 재현 가능(reproducible)하게 실행한다.
- MUST: 허용되는 결정론(determinism) 구현 접근은 다음 중 하나(또는 조합)다.
  - canned responses (canned responses): 입력 패턴에 대해 사전 정의된 응답을 반환
  - golden transcript (golden transcript): 고정된 “대화/툴 호출/결과” 트랜스크립트를 기준으로 비교
  - record-replay (record-replay; optional): 최초 실 실행을 기록(record)하고 이후 재생(replay)
- MUST: 결정론을 위해 런타임은 최소 다음 제어점을 제공한다.
  - fixed seed (fixed seed): 난수/샘플링이 있는 모든 경로에 동일 seed 주입
  - injected time source (time source injection): `now()` 같은 시간 소스를 주입 가능하게 하여 동일 입력 → 동일 타임라인을 재현
- MUST: mock 입력 매칭(matching)은 canonicalization(canonicalization) 규칙을 적용한 뒤 수행한다.
  - 예: 공백/줄바꿈 정규화, JSON은 키 사전식 정렬 + 안정 직렬화(UTF-8), 숫자/불리언/널 표기 통일, 툴 입력(tool input)에서 의미 없는 키 제거
  - MUST: canonicalization 규칙은 문서화되고, mock 모드에서 동일하게 적용된다.
- MUST: 응답 봉투(response envelope) 비교 시 “변동 가능” 필드와 “안정” 필드를 명시한다.
  - MAY VARY: `request_id`, `timings` (값/세부 항목), 기타 순수 추적용(correlation/debug) 메타데이터
  - MUST BE STABLE: `status`, `result`(canonicalized), `errors[*].code`, `errors[*].stage` (및 `errors[*].provider`가 있으면 그 값도)
- MUST NOT: `LLM_PROVIDER=mock` 모드에서 LLM/툴/tool runner/provider 어떤 경로로도 외부 네트워크 호출을 수행하지 않는다.
  - 예: DNS/HTTP(S)/socket 등 네트워크 접근 금지
  - 예: 외부 API를 래핑한 툴은 mock 모드에서 반드시 stub/fixture로 대체

#### Acceptance commands (commands only; mock)

```bash
# smoke (no network, no API keys)
LLM_PROVIDER=mock python -m agent.cli --input "ping"

# eval (deterministic/offline)
LLM_PROVIDER=mock python -m agent.eval --suite smoke --seed 0
```

### Provider / Plugin Model (providers, plugins)

이 문서에서 provider/plugin은 에이전트 런타임(runtime)의 구체 구현을 교체 가능하게 만드는 단위다. 여기서 “pluggable”의 의미는 (a) **runtime에서 Config(config)로 선택 가능** 하고 (b) 선택된 구현이 **capabilities report**(capabilities report)로 자신의 능력/제약을 보고할 수 있으며 (c) 이 보고 형식은 전송 방식(transport)에 독립적(transport-agnostic)이라는 것이다.

#### Interfaces (interfaces)

- OrchestratorProvider (OrchestratorProvider)
  - 책임(responsibility): `ingest/plan/act/evaluate/respond` 제어 흐름(control flow)을 수행하고, `LLMClient`/`ToolRunner`/`MemoryProvider`를 조합(compose)하여 응답 봉투(response envelope)를 완성한다.
  - 최소 계약(minimum contract): (a) 요청 처리 함수(예: `run(request, config) -> response_envelope`) (b) `get_capabilities() -> capabilities_report`.

- LLMClient (LLMClient)
  - 책임: 모델 호출을 추상화하고, 호출 단위 타임아웃(timeout)과 재시도(retry)를 정책/예산(budget) 안에서 처리한다.
  - 최소 계약: (a) 생성(generate) 또는 동등 기능 호출 (b) `get_capabilities()`.

- ToolRunner (ToolRunner)
  - 책임: 툴(tool) 등록/조회, 입력 검증(validation), 정책(policy)/승인(approval) 적용, 실행(execution), 결과/에러 기록을 담당한다.
  - 최소 계약: (a) `run_tool(call, *, timeout_ms, policy_context) -> tool_result` (b) `get_capabilities()`.

- MemoryProvider (MemoryProvider) (optional)
  - 책임: 요청 단위 또는 세션 단위의 메모리/컨텍스트(memory/context) 저장·조회·요약을 제공한다.
  - 최소 계약: (a) `load(context_id)` (b) `append(events)` (c) `get_capabilities()`.
  - 선택성(optional): 런타임은 MemoryProvider가 없어도 동작해야 하며, 있는 경우에도 core contracts를 변경하지 않는다.

#### Runtime Selection via Config (config selection)

- MUST: provider 선택은 runtime에서 Config(config)로 이루어진다. (예: 파일/환경변수/CLI 플래그 등 구현은 자유)
- MUST: 프로필(profile) 또한 Config로 선택한다. provider와 profile은 서로 독립적인 선택이며, profile은 “책임/토폴로지”를, provider는 “구체 구현”을 나타낸다.
- 권장 참조 키(recommended reference keys; 구현은 aliasing/renaming 가능):
  - `profile`
  - `providers.orchestrator`
  - `providers.llm`
  - `providers.tools`
  - `providers.memory` (optional)
- MUST: 다른 구현에서 키 이름을 바꾸거나(aliasing/renaming) 레이아웃을 달리하더라도, **의미적으로 동등한 매핑**(예: `aliases` 또는 구성 변환 레이어)을 제공해 상호 이식(portability) 가능해야 한다.

#### Capabilities Report (capabilities report)

- MUST: 모든 provider는 transport-agnostic한 capabilities report를 제공한다. (동일한 내용이 JSON 파일/CLI 출력/내부 구조체 등 어떤 형태로든 직렬화 가능)
- MUST: capabilities report는 최소 다음 메타데이터(metadata)를 포함한다.
  - `name` (provider name)
  - `version` (provider version)
  - `modes` (modes; 예: `sync`, `async` 같은 실행 모드 식별자)
- SHOULD: capabilities report는 지원 범위와 제약을 포함한다. (예: 지원 profile, 지원 tool 종류, 최대 타임아웃 한도, 기본 재시도 정책의 유무)

#### Lifecycle (lifecycle)

- 기본 원칙(default stance): provider는 **stateless** 를 기본으로 하며, 요청(request) 처리에는 외부 전역 상태에 의존하지 않는다.
- MUST: 초기화/종료 훅(lifecycle hooks)은 optional이며, 존재하는 경우에도 “없을 때도 동작”하는 경로가 있어야 한다.
  - 예: `initialize(config)` / `shutdown()` (선택)

#### Timeout / Retry Ownership (timeout, retry)

- MUST: 타임아웃(timeout)과 재시도(retry)의 소유권(ownership)을 다음과 같이 분리한다.
  - OrchestratorProvider: 요청 전체 예산(budget)과 단계(stage)별 시간 예산을 정하고, 상위 수준의 재시도(예: 단계 재실행) 여부를 결정한다.
  - LLMClient: 모델 호출 단위의 타임아웃과 “일시적 실패(transient failure)”에 대한 자동 재시도를 (오케스트레이터가 부여한 예산 안에서) 수행할 수 있다.
  - ToolRunner: 툴 호출 단위 타임아웃을 적용하고, 정책/멱등성(idempotency) 조건이 만족될 때만 제한적 재시도를 수행할 수 있다.
- SHOULD: 각 provider는 기본값(default)과 상한(max) 타임아웃/재시도 가능 여부를 capabilities report로 노출한다.

#### Minimal Error Taxonomy + Envelope Mapping (errors[*])

- MUST: 최소 에러 분류(error taxonomy)는 다음 3가지를 포함한다.
  - `ValidationError`: 입력/구성(config)/계약(contract) 위반
  - `ProviderError`: provider 내부 또는 외부 의존(예: 모델 호출) 실패
  - `ToolError`: 툴 호출 실패(입력/실행/정책/승인 포함)
- MUST: 위 에러는 응답 봉투(response envelope)의 `errors[*]` 항목으로 매핑된다.
  - `errors[*].code`: 위 분류를 기반으로 한 안정 코드(예: `ValidationError`)
  - `errors[*].message`: 사용자/운영자가 이해 가능한 메시지
  - `errors[*].stage`: `ingest|plan|act|evaluate|respond` 중 해당 단계
  - `errors[*].provider`: 관련 provider 식별자(예: `providers.llm`)
- MUST NOT: provider 구현이 제각각의 비호환 에러 구조를 최상위에 노출하지 않는다. (항상 envelope로 정규화)

#### Cancellation / Streaming (out of scope; additive later)

- MUST: 취소(cancellation)와 스트리밍(streaming)은 현재 범위(out of scope)이며, 지금 당장 이를 구현/강제하지 않는다.
- MUST: 다만 이후에 **additive** 로 확장 가능해야 한다. (예: 선택적 파라미터/옵션 추가로 기존 호출자/구현을 깨지 않음)

#### Implementation Scope (scope)

- MUST NOT: 모든 provider의 구현을 요구하지 않는다.
- MUST: 최소 1개의 “작동하는(reference) provider 세트”만 있으면 된다. (예: orchestrator+llm+tools, memory는 optional)

### Profiles

이 문서에서 프로필(profile)은 “동일한 핵심 계약(core contracts) + 동일한 제공자(provider) 인터페이스” 위에서, **책임 분리(responsibility split)** 와 **실행 토폴로지(topology)** 를 정의하는 선택지다. 프로필은 프레임워크/벤더와 무관하며, 구현은 OrchestratorProvider 같은 오케스트레이터(orchestrator provider)가 제공하는 제어 흐름(control flow) 방식(체인/그래프/루프 등)을 통해 실현된다.

- MUST: 런타임은 구성(config)에서 프로필을 선택할 수 있어야 하며, 선택된 프로필의 책임/상태(state)/아티팩트(artifacts)/툴 호출 흐름(tool call flow)/합성(aggregation) 규칙을 문서화하고 강제한다.
- MUST: 어떤 프로필이든 외부 어댑터(adapter)는 동일한 응답 봉투(response envelope)를 반환한다.
- MUST: 단계(stage) 용어는 참조(reference)로 `ingest` → `plan` → `act` → `evaluate` → `respond` 를 사용할 수 있으며, 프로필은 각 단계를 “누가/언제/어떻게” 수행하는지의 차이로 정의한다.
- MUST NOT: 프로필 정의에 특정 라이브러리/벤더를 요구하거나 이름을 포함하지 않는다.

#### `single`

- 언제 사용(when-to-use): 단계가 비교적 선형(linear)이고, 계획/실행 분리 또는 팀 합성이 필요하지 않을 때.
- 책임(responsibilities): 단일 오케스트레이터(orchestrator)가 `ingest`~`respond` 전체를 수행한다.
- 상태(state): 요청 단위 상태는 단일 실행 컨텍스트(context)로 관리한다.
- 아티팩트(artifacts): 툴 호출 로그(tool call logs)와 주요 판단(예: 승인/거부)을 아티팩트로 남긴다.
- 툴 호출 흐름(tool call flow): 오케스트레이터(orchestrator) → (필요 시) 툴 러너(tool runner) → 결과를 `result`에 반영 → 응답 봉투 반환.
- 합성(aggregation): 외부 합성은 없다(단일 실행 결과).

#### `planner_executor`

- 언제 사용(when-to-use): 툴 실행(특히 변경(mutating) 또는 외부 호출(external))이 중요하고, 실행 전 계획(plan)을 독립 아티팩트로 남겨 감사(audit)/재현(replay)/검증(verification)을 해야 할 때.
- 책임(responsibilities):
  - 플래너(planner): 실행 가능한 단계(step)와 툴 호출(tool calls)을 **명시적으로 나열한 계획(plan)** 을 생성한다.
  - 실행자(executor): 계획을 검증(validation)한 뒤, 계획에 명시된 순서대로 툴을 실행하고 결과를 수집한다.
- 상태(state): 플래너 단계는 부작용(side effects)을 최소화하고, 툴 부작용은 실행자 단계에서만 수행한다.
- 아티팩트(artifacts):
  - MUST: 플래너 산출물인 계획은 안정적 JSON(plan_json)으로 기록되고, 툴 실행 **이전** 에 저장되어야 한다.
  - MUST: 최종 응답 봉투의 `artifacts`에는 (a) 계획(plan_json) 참조, (b) 실행 로그(run log) 참조, (c) 툴 호출 로그 요약이 포함되어야 한다.
- 툴 호출 흐름(tool call flow): 플래너(planner) → `plan_json` 생성/기록 → 실행자(executor) → 계획(plan) 검증 → 툴 러너(tool runner)로 `tool_calls` 실행(순서 고정) → 결과 수집/평가(evaluate) → 응답 생성(respond).

##### Stable Plan JSON (plan_json)

- MUST: 계획은 “정렬 가능한 단계(step) 목록”을 포함하며, `steps[]`는 **명시적 실행 순서(ordered steps)** 다.
- MUST: 각 단계의 `tool_calls[]` 또한 **명시적 실행 순서(ordered tool calls)** 다.
- MUST: 계획은 최소 다음 키를 포함하는 JSON 객체로 표현된다(키 이름은 안정적이어야 함).
  - `plan_version`: 문자열(예: "1")
  - `profile`: 문자열(항상 "planner_executor")
  - `request_id` 또는 `correlation_id`: 문자열(요청 상관관계 키; 구현이 택한 봉투 키와 정렬)
  - `steps`: 배열(ordered)
- MUST: `steps[*]`는 최소 `step_id`, `title`, `intent`, `depends_on`, `tool_calls`를 포함한다.
- MUST: `tool_calls[*]`는 최소 `call_id`, `tool_id` 또는 `tool_name`, `side_effect_class`, `timeout_ms`, `input`을 포함한다.
- MUST: 안정 표현(stable representation)을 위해 다음 직렬화 규칙을 정의한다.
  - MUST: JSON은 UTF-8로 직렬화한다.
  - MUST: 객체 키(key)는 사전식(lexicographic) 정렬로 직렬화한다.
  - MUST: 배열(array)은 의미상 순서를 가지며, 그 순서를 보존한다.
  - MUST NOT: 계획 본문에 실행 시점의 시간/난수 같은 비결정적 값(non-deterministic)을 필수로 포함하지 않는다(필요 시 실행 로그(run log)로 분리).

예시(example; 값은 불투명(opaque)일 수 있음):

```json
{
  "plan_version": "1",
  "profile": "planner_executor",
  "request_id": "<string>",
  "steps": [
    {
      "step_id": "S001",
      "title": "plan",
      "intent": "<string>",
      "depends_on": [],
      "tool_calls": [
        {
          "call_id": "T001",
          "tool_name": "<string>",
          "side_effect_class": "read_only",
          "timeout_ms": 60000,
          "input": {}
        }
      ]
    }
  ]
}
```

- MUST: 실행자는 계획 실행 전, (a) `depends_on` 순환 없음, (b) 툴 등록/정책 위반 없음, (c) 승인(approval) 필요 조건 충족 여부를 검증한다.
- MUST NOT: 실행자는 계획에 없는 추가 툴 호출을 임의로 수행하지 않는다(예외가 필요하면 read-only 검증/로깅 목적에 한정하고 문서화).

#### `team_subagents`

- 언제 사용(when-to-use): 역할(role) 단위 분해(decomposition)와 병렬(parallel) 실행, 그리고 결과 합성(aggregation)이 필요한 경우.
- 책임(responsibilities):
  - 디스패처(dispatcher): 작업을 서브태스크(subtasks)로 나누고 서브에이전트(subagent)에게 할당한다.
  - 서브에이전트(subagent): 할당된 범위 내에서 실행하고, 결과를 구조화된 형태로 반환한다.
  - 어그리게이터(aggregator): 서브에이전트 결과를 결정론적으로 합성해 단일 응답으로 만든다.
- 상태(state): 서브에이전트 간 공유 가능한 상태는 오직 저장소(storage) 같은 명시적 경계(boundary)를 통해서만 교환한다.
- 아티팩트(artifacts): 각 서브에이전트 실행의 (a) 결과 요약, (b) 툴 호출 로그, (c) 오류를 개별 아티팩트로 기록하고, 어그리게이터가 이를 합성한다.
- 툴 호출 흐름(tool call flow): 디스패처(dispatcher) → 서브에이전트(subagents) 실행(각자 툴 러너(tool runner) 사용 가능) → 어그리게이터(aggregator)가 결과 수집 → 결정론적 합성 후 응답 봉투 생성.

##### Isolation Boundaries (isolation boundaries)

- MUST: 서브에이전트는 다른 서브에이전트의 내부 상태(state)/프롬프트/중간 산출물을 직접 참조하거나 공유하지 않는다.
- MUST: 서브에이전트는 자신에게 할당된 입력/정책 범위를 넘어선 툴 호출을 수행하지 않는다.
- MUST: 합성(aggregation)을 위한 공유는 명시적 저장/아티팩트 경계(artifacts boundary)로만 수행한다.

##### Deterministic Aggregation (stable ordering + conflict resolution)

- MUST: 합성 순서는 안정적(stable ordering)이어야 하며, 최소 다음 중 하나로 고정한다.
  - `subagent_id` 사전식 정렬(lexicographic order)
  - 또는 dispatcher가 부여한 `order` 오름차순(동률은 `subagent_id`)
- MUST: 기본 출력 구조는 충돌을 피하기 위해 네임스페이스(namespacing)로 보존한다(예: `result.by_subagent[subagent_id]=...`).
- MUST: 동일 키 병합(merge)이 필요하면 충돌 해결(conflict resolution) 규칙을 결정론적으로 고정한다.
  - MUST: 우선순위(priority) 리스트가 있으면 그 순서를 따른다.
  - MUST: 우선순위가 없으면 안정 정렬에서 first-wins 또는 last-wins 중 하나를 선택해 고정하고, 충돌 발생 사실을 `artifacts`에 기록한다.
- MUST: `errors`/`artifacts` 합성도 결정론적이어야 하며, 최소 `(subagent_id, call_id, sequence)` 기준으로 안정 정렬 후 병합한다.

#### Technique Mapping (subagent delegation / graph-based orchestration)

- `subagent delegation` → `team_subagents`
- 그래프 기반 오케스트레이션(graph-based orchestration) → 어떤 프로필이든 가능. 프로필은 토폴로지 선택이고, 그래프/체인/루프는 OrchestratorProvider 같은 오케스트레이터 제공자(orchestrator provider)가 제공하는 제어 흐름 구현(Variants)으로 선택된다.

## REFERENCE IMPLEMENTATION

이 섹션은 예시(reference)이며, 다른 구현은 동일한 불변조건(invariants)을 만족하는 한 자유롭게 대체될 수 있다.

- 기본 언어(language) 예시: Python 3.11+
- 오케스트레이터(orchestrator provider) 예시: 그래프 기반(graph-based) 오케스트레이션 구현 (예: LangGraph)
- LLM 게이트웨이(LLM gateway) 예시: 중앙 라우팅(gateway) 기반 구성 (예: LiteLLM gateway)
- 어댑터(adapters) 예시: CLI 기본 제공 + HTTP는 선택 사항으로 토글 가능
- 오프라인 검증(offline verification) 예시:
  - `LLM_PROVIDER=mock` 모드에서 smoke/eval이 실행되어야 하며, 이 모드는 네트워크 호출을 수행하지 않는다.
  - 결정적(deterministic) 재현을 위해 시간(time)과 랜덤(seed) 주입이 가능해야 한다.
