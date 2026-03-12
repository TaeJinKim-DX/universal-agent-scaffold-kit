<!--
목적: 이 파일은 '신규 범용 Agent 런타임 레포'를 생성하기 위한 LLM용 생성 프롬프트(Generator Prompt)다.
- 사용 방법: 아래의 COPY/PASTE PROMPT 내용을 그대로 LLM에 붙여넣어, 실행 가능한 스캐폴드(scaffold) 레포를 생성한다.
- 주의: 이 파일은 `/start-work`가 실행하는 플랜(.sisyphus/plans/*.md)이 아니다. (즉, 이 파일 자체가 자동 실행/생성되지 않는다)
- 목표: 계약(contract)과 능력(capabilities) 중심으로, 프레임워크/벤더 선택을 provider/profile로 교체 가능하게 만든다.
-->

# Capability-First Agent Scaffold Generator Prompt

> File purpose: Copy/paste generator prompt used to create a fresh, runnable scaffold repository from the universal contract.

이 문서는 '범용 Agent 런타임'의 스캐폴드(scaffold)를 생성하기 위한 copy/paste 프롬프트다.
- 본문은 한국어 설명을 기본으로 하되, 키/토큰/인터페이스명은 영어(English keys/IDs)를 유지한다.
- `## UNIVERSAL REQUIREMENTS`는 프레임워크/벤더/플랫폼에 독립적(framework-agnostic)이어야 한다.
- 구체 스택(예: 특정 라이브러리, 특정 게이트웨이, 특정 배포 타겟)은 `## REFERENCE IMPLEMENTATION`에서만 기본값(reference defaults)로 제시한다.

---

## COPY/PASTE PROMPT (for repo generation)

You are a senior platform engineer. Generate a production-minded, domain-agnostic Agent runtime scaffold.

Write the output as a git-ready repository with full file contents (no ellipses). Keep code minimal but correct.

### Output Contract
- Provide a complete file tree.
- For every file, include the full contents.
- Keep the scaffold runnable out-of-box with a default configuration.
- Do not introduce unnecessary dependencies; prefer stdlib where practical.
- If `agent-contract.json` is provided in prompt context, MUST honor it as decision input (profile/providers/capabilities) and explain any mismatch.
- End-user interview/confirmation prompts MUST default to Korean for KR users, while code/schema keys stay English.

### Decision Inputs (when provided)

- Primary decision artifact: `agent-contract.json`
- Optional supplemental artifact: `agent-contract.reference-overrides.json`
- If both are provided:
  - Treat `agent-contract.json` as the canonical contract for generated scaffold config.
  - Use reference-overrides for REFERENCE IMPLEMENTATION toggles (including deployment/hosting choices).

## UNIVERSAL REQUIREMENTS

이 섹션은 불변조건(invariants)과 교체 가능한 계약(interfaces/contracts)만 규정한다. 특정 프레임워크/벤더/플랫폼을 강제하지 않는다.

### Core Invariants (hard)

- MUST: 모든 어댑터(adapter)는 동일한 응답 봉투(response envelope)를 반환한다. (transport-agnostic)
  - 최소 키(minimum keys): `request_id`, `status`, `result`, `errors`, `timings`
- MUST: CLI adapter는 항상 제공된다. (로컬 실행/CI/오프라인 검증의 기준)
- MUST: HTTP adapter는 optional이며, 존재하더라도 core contracts를 변경하지 않는다.
- MUST: 단일하고 안정적인 실행 진입점(orchestration entrypoint)을 제공한다.
  - 예: `run_agent(input, *, request_id=None) -> response_envelope`
- MUST: 제어 흐름(control flow)은 `ingest -> plan -> act -> evaluate -> respond` 단계를 지원한다. (profile에 따라 책임 분리만 달라진다)
- MUST: 툴(tool) 호출은 표준화된 실행기(tool runner)를 통해서만 수행되며, 입력/출력/시간/에러를 구조화(structured)해 기록 가능해야 한다.
- MUST: 위험 동작(외부 호출/상태 변경/파일 쓰기 등)은 정책(policy) 분류와 승인(approval) 게이트로 제어 가능해야 한다. (config toggle)
- MUST NOT: 시크릿(secret) 또는 민감정보(PII 등)를 로그(logging)나 아티팩트(artifacts)에 평문으로 남기지 않는다. (redaction required)

### Providers (interfaces + default reference provider + stub requirements)

provider는 런타임 구현을 교체 가능하게 만드는 단위다. provider는 core interface에만 의존하고, profile은 provider를 인터페이스로 조합(compose)한다.

- MUST: 아래 인터페이스(interfaces)를 정의하고, 구현을 교체 가능(pluggable)하게 만든다.
  - `OrchestratorProvider` (OrchestratorProvider): `run(request, config) -> response_envelope`, `get_capabilities() -> capabilities_report`
  - `LLMClient` (LLMClient): `generate(...) -> llm_output`, `get_capabilities() -> capabilities_report`
  - `ToolRunner` (ToolRunner): `run_tool(call, *, timeout_ms, policy_context) -> tool_result`, `get_capabilities() -> capabilities_report`
  - `MemoryProvider` (MemoryProvider) (optional): `load(context_id)`, `append(events)`, `get_capabilities()`
- MUST: 런타임은 최소 1개의 '작동하는(provider set)' 조합을 제공한다. (예: orchestrator+llm+tools; memory는 optional)
- MUST: 추가 provider들은 stub 형태로 존재해도 되지만, (a) 선택 방법(config) (b) 기능/제약(capabilities) (c) 실패 시 에러 매핑(envelope mapping)을 문서화/구현해야 한다.
- SHOULD: 기본 reference provider set(기본 조합)은 아래 `## REFERENCE IMPLEMENTATION`에서 제시한다.

### Profiles (topologies)

profile은 '토폴로지(topology) + 책임 분리(responsibility split)' 선택지다. 프레임워크가 아니라 런타임 행동의 계약이다.

- MUST: 아래 profile IDs를 지원한다.
  - `single`
  - `planner_executor`
  - `team_subagents`
- MUST: profile 선택은 Config(config)로 이루어진다.
- MUST: 어떤 profile이든 어댑터는 동일한 response envelope를 반환한다.

### Config toggles + capabilities contract (transport-agnostic)

- MUST: runtime 선택(runtime selection)은 Config(config)로 제공한다. (env/file/CLI flag 등 방식은 자유)
- MUST: 권장 참조 키(recommended reference keys; 다른 구현은 alias 가능):
  - `profile`
  - `providers.orchestrator`
  - `providers.llm`
  - `providers.tools`
  - `providers.memory` (optional)
  - `approval.mode` (예: `off|on`)
  - `obs.mode` (예: `stdout|...`)
  - `store.mode` (예: `file|...`)
- MUST: 모든 provider는 transport-agnostic한 capabilities report를 제공한다.
  - 최소 메타데이터(minimum metadata): `name`, `version`, `modes`
- MUST: capabilities report는 CLI에서 확인 가능해야 한다.
  - 예: `python -m agent.capabilities`가 JSON을 stdout으로 출력
- SHOULD: HTTP adapter가 켜져 있을 때만(있다면) 동일 정보를 HTTP로도 노출한다. (UNIVERSAL에서는 HTTP를 강제하지 않는다)

### Verification requirements (mock/offline)

- MUST: default verification runs with `LLM_PROVIDER=mock` and requires no API keys.
- MUST: `LLM_PROVIDER=mock` 모드에서는 어떤 경로로도 외부 네트워크 호출(network)을 수행하지 않는다.
- MUST: mock provider는 결정론(deterministic)을 제공한다.
  - 허용 접근: canned responses / golden transcript / record-replay(optional)
- MUST: 오프라인 smoke/eval 경로를 제공한다.
  - 예: `LLM_PROVIDER=mock python -m agent.cli --input "ping"`

### Repo structure (relaxed; required cores + optional additions)

레포 구조는 엄격한 단일 트리를 강제하지 않는다. 대신 '필수 코어 디렉토리(core required directories)'와 '선택적 확장(optional additions)'을 규정한다.

- MUST: 최소 코어(core) 디렉토리/파일을 포함한다.
  - `agent/` (core contracts, entrypoint, profiles wiring)
  - `agent/providers/` (provider interfaces + at least one working implementation)
  - `agent/adapters/` (CLI required; HTTP optional)
  - `scripts/` (verification helpers; reference interview runner는 REFERENCE에서)
  - `tests/` 또는 `eval/` (offline verification)
  - `README.md`, `.env.example` (또는 동등한 config example)
- SHOULD: provider/profile에 따라 아래 디렉토리를 추가할 수 있다.
  - `infra/` (외부 컴포넌트/게이트웨이/옵저버빌리티 통합; reference-only일 수 있음)
  - `deploy/` (배포 타겟에 따른 아티팩트; reference-only일 수 있음)
  - `docs/` (아키텍처/운영 문서)

### Banned patterns (explicit)

- MUST NOT: 도메인 전용 endpoint/route(특정 제품/업무 의미가 박힌 path)를 생성하거나 문서에 포함하지 않는다.
- MUST NOT: 저장소를 SQL로 가정하거나, 테이블/스키마/DDL 같은 SQL 전제 문장을 포함하지 않는다.
- MUST NOT: 로그(logging), 예외(traceback), 아티팩트(artifacts)에 시크릿(secret)을 평문으로 기록하지 않는다. (API keys/tokens/passwords 등)
- MUST NOT: `## UNIVERSAL REQUIREMENTS`에 특정 벤더/라이브러리/플랫폼을 "MUST use ..."로 하드코딩하지 않는다.

## REFERENCE IMPLEMENTATION

이 섹션은 '기본 참조 구현(reference defaults)'이다. 다른 구현은 UNIVERSAL REQUIREMENTS의 계약과 검증 요구를 만족하는 한 자유롭게 대체될 수 있다.

### Reference defaults (swappable)

- Language (reference): Python 3.11+
- OrchestratorProvider (reference): LangGraph 기반 provider (graph/state/checkpoint/retry를 제공하는 구현)
- LLMClient (reference): LiteLLM gateway 기반 client (라우팅/폴백/키 중앙화; app 코드는 provider SDK 직접 의존 금지)
- ToolRunner (reference): in-process tool runner + 정책/승인 토글
- Adapters (reference): CLI 기본, HTTP는 optional (예: FastAPI)

### Reference repo layout (recommended; not a strict MUST-match tree)

- Core:
  - `agent/` (entrypoint + envelope + profile wiring)
  - `agent/providers/` (interfaces + reference implementations)
  - `agent/adapters/` (cli + optional http)
- Reference-only additions (when selected by config/manifest):
  - `infra/litellm/` (gateway config; docker-compose 등은 reference)
  - `deploy/k8s/`, `infra/gitlab/`, `infra/argocd/` (deployment_target=`k8s_gitops`일 때만)

### Reference-only switch: deployment_target=k8s_gitops

- If `deployment_target` in the manifest is `k8s_gitops`:
  - Generate `deploy/k8s/`, `infra/gitlab/`, and `infra/argocd/`.
- Else:
  - Do NOT generate those directories.

- This switch is REFERENCE IMPLEMENTATION only. UNIVERSAL REQUIREMENTS MUST NOT require Kubernetes or GitOps.

### Reference-only but recommended: Interview runner (offline)

생성된 레포는 '결정(Decision) 캡처'를 위한 인터뷰 러너(interview runner)를 포함한다. 이는 reference 기능이지만, 팀이 빠르게 provider/profile/deployment 결정을 내리고 재현 가능한 manifest를 만들기 위해 권장된다.

- MUST (reference requirement): `scripts/run_interview.py` (or equivalent)
  - Q0-Q12를 질문한다. 각 질문은 Options + Recommended default를 제공한다.
  - 로컬에 `agent-contract.json` manifest를 작성한다.
  - 짧은 요약을 출력한다: `profile`, `providers`, `deployment_target` + 왜(why)
  - MUST: `LLM_PROVIDER=mock`에서 동작하며, 네트워크를 사용하지 않는다. (offline preview)
  - SHOULD: stdlib-only로 구현한다. (추가 dependency 없이 실행 가능)

### Reference manifest fields (agent-contract.json)

`agent-contract.json`는 선택된 profile/providers/capabilities를 명시한다. (다른 구현에서도 의미적으로 동등한 필드를 유지)

- 최소 예시(minimum example; keys are stable):
  - `version`
  - `profile` (single|planner_executor|team_subagents)
  - `providers.orchestrator`
  - `providers.llm`
  - `providers.tools`
  - `providers.memory` (optional)
  - `capabilities.adapters.cli` (true)
  - `capabilities.adapters.http` (true/false)
  - `capabilities.verification.mock_required` (true)
  - `deployment_target` (예: local_only|container|k8s_gitops; reference 값)

### Reference verification scripts

- Provide `scripts/run_smoke.py` (or equivalent) that:
  - validates config
  - runs one CLI request
  - runs deterministic offline eval (if present)
  - MUST succeed with `LLM_PROVIDER=mock` and no network

END.
