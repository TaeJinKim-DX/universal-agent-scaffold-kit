<!--
목적: 이 파일은 `/start-work`가 실행할 "작업 계획(Work Plan)"이다.
- 이 계획을 실행하면: 범용 Agent PRD, 사용자 친화 인터뷰 문서, 검증 스크립트, 그리고 "스캐폴드 생성 프롬프트"(agent-scaffold-infra-prompt.md)를 업데이트/생성한다.
- 이 파일 자체가 곧바로 런타임 에이전트 프로젝트(app/, infra/ 등)를 생성하는 것은 아니다.
-->

# Universal Agent PRD + Scaffold Prompt (Capability-First)

## TL;DR
> **Summary**: Create a framework-agnostic agent PRD (contracts + invariants) and rewrite `agent-scaffold-infra-prompt.md` so frameworks/topologies are selectable via providers/profiles, with one default working profile and deterministic offline verification.
> **Deliverables**: Universal PRD doc + minimal machine-readable manifest spec + rewritten scaffold generator prompt + doc validation script.
> **Effort**: Medium
> **Parallel**: YES - 2 waves
> **Critical Path**: Define invariants/contracts → rewrite scaffold prompt structure → add deterministic verification requirements → validate via docs checks

## Context
### Original Request
- User wants a “best-in-class” PRD that can be reused for any agent technique (Claude-style subagents/team, LangGraph/LangChain/custom) without hardcoding stack choices.

### Interview Summary
- Deliverables confirmed: PRD + scaffold prompt rewrite.
- Earlier KV-extraction specifics are out of scope for this plan; focus is universal agent infrastructure/spec.

### Repo Findings
- `agent-scaffold-infra-prompt.md` is a copy/paste generator prompt that currently hardcodes stack as “HARD REQUIREMENTS” (LangGraph + LiteLLM, strict repo tree).
- `README.md` is minimal (and may be missing in fresh bootstrap repos).
- No OCR/doc parsing deps or runtime code exist in this snapshot.

### Bootstrap Assumption (two-file kit)
- This plan is intended to be reusable as a “kit” together with `agent-scaffold-infra-prompt.md`.
- If a fresh repo contains only those two inputs, the executor MUST create any missing supporting files/dirs (e.g., `README.md`, `docs/`, `spec/`, `scripts/`, `.sisyphus/evidence/`) as part of execution.

### Executor Guardrail (prevents Task 1 retry loops)
- Do NOT edit `.sisyphus/boulder.json` manually; it is workflow state.
- When delegating work to a subagent/tool wrapper that requires it, ALWAYS pass `run_in_background` explicitly.
- For docs-first tasks (Task 1/10/12), create the required parent directory first (e.g., `mkdir -p docs`).

### Infrastructure Baseline (org-decided)
- Compute: RTX 4080 host; KVM available; GPU runtime configured.
- Edge/Network: Nginx for stream delivery; Kubernetes ingress via Cilium.
- Container/build: Podman.
- Cluster: Kubernetes via Kubespray; CNI/Ingress: Cilium.
- Storage: MinIO (object), PostgreSQL, MongoDB, Redis; storage classes + TopoLVM provisioner.
- DevOps: GitLab (SCM), GitLab CI/CD, ArgoCD (GitOps).
- Observability: Prometheus (metrics), Loki (logs), Grafana (UI).

### Metis Review (gaps addressed)
- Add deterministic/offline verification: require `mock` LLM provider path so smoke/eval can run without API keys.
- Add optional machine-readable manifest (minimal JSON + JSON schema) to make portability concrete.
- Define “pluggable” operationally as runtime selection via config, while keeping one default reference implementation.
- Prevent scope creep: mandate 1 working provider/profile; others may be stubs but must be discoverable.

### Defaults Applied (to remove executor ambiguity)
- Default reference stack (allowed only under REFERENCE IMPLEMENTATION tags): Python 3.11, LangGraph as orchestrator provider, LiteLLM gateway as LLM provider, CLI adapter enabled, HTTP adapter included but togglable, in-process tool sandbox.
- Alternative options are documented as stubs/notes (e.g., LangChain orchestrator provider, direct-provider LLM client), not parity promises.
- Documentation language: Korean prose with English technical terms/keys in parentheses.
- Validator-facing literal tokens MUST remain in English even in Korean docs:
  - `## UNIVERSAL REQUIREMENTS`, `## REFERENCE IMPLEMENTATION`
  - `Core Invariants`
  - `MUST`, `MUST NOT`
- Reference deployment target (this org): Kubernetes + GitLab CI + ArgoCD GitOps; Podman image build; Cilium Ingress; Prometheus/Loki/Grafana integration.
- Reference LLM path (this org): LiteLLM gateway deployed in-cluster; upstreams may be external APIs or self-hosted endpoints; mock mode required for offline verification.

## Work Objectives
### Core Objective
- Make the scaffold spec reusable across agent frameworks by mandating contracts/invariants and moving concrete stacks into swappable providers and topology profiles.

### Deliverables
- `UNIVERSAL_AGENT_PRD.md`: framework-agnostic PRD with contracts, invariants, provider/plugin model, profiles, and verification strategy.
- `docs/universal-agent-interview.md`: natural-language interview flow that outputs a decision-complete manifest (library-agnostic).
- `spec/agent-contract.manifest.schema.json` + `spec/agent-contract.example.json` (minimal): machine-readable manifest of selected providers/profile/capabilities.
- Rewritten `agent-scaffold-infra-prompt.md` that:
  - Defines core invariants as hard requirements.
  - Defines provider interfaces + profile presets.
  - Treats LangGraph/LiteLLM as *default reference providers*, not universal requirements.
  - Requires deterministic `mock` LLM provider in generated scaffold for offline tests.
- `scripts/validate_docs.py` (in this repo): validates that prompt+PRD meet invariants (section presence, banned hardcoding patterns).
- `README.md` updated to explain how to use PRD + prompt.
- `docs/reference-deployment-k8s-gitops.md`: reference-only deployment guidance aligned to this org’s infra (K8s + GitLab CI + ArgoCD + Cilium + Prom/Loki/Grafana).

### Definition of Done (verifiable)
- `python scripts/validate_docs.py` exits 0 and prints `OK`.
- `agent-scaffold-infra-prompt.md` contains required sections (Core Invariants, Providers, Profiles, Defaults) and does not state any specific framework as universally mandatory.
- PRD includes:
  - stable response envelope
  - provider interfaces
  - profile/topology definitions
  - deterministic verification requirement (`mock`)
  - clear MUST/MUST NOT guardrails
- Interview doc exists and produces the same manifest fields validated by `scripts/validate_docs.py`.
- Reference deployment doc exists and is explicitly labeled REFERENCE IMPLEMENTATION (not universal).
- Manifest schema + example validate (via script or `python -c ...` snippet in acceptance criteria).

### Must Have
- Capability-first contract layer (invariants) separated from variants (providers/profiles).
- One default working profile described as runnable out-of-box.
- Deterministic/offline test/eval mode requirement via `mock` provider.
- For this org’s reference implementation: container image + Kubernetes deploy artifacts + GitOps workflow documented.

### Must NOT Have
- No domain examples (no KV extraction, no /ask, no DB schemas).
- No promise of parity across frameworks; only contract + one reference implementation.
- No secret-bearing instructions; no logging of secrets.
- No “framework selection by fiat” in the interview; it must output library-agnostic decisions.
- No “Kubernetes is mandatory” language inside UNIVERSAL REQUIREMENTS.

## Verification Strategy
> ZERO HUMAN INTERVENTION — all verification is agent-executed.
- Test decision: docs/spec validation via `scripts/validate_docs.py` + small python checks (no external services).
- QA policy: every task below includes a concrete check and an evidence artifact.
- Evidence files written by executor under `.sisyphus/evidence/` (directory is created during execution; it may not exist before `/start-work`).

## Execution Strategy
### Parallel Execution Waves
Wave 1 (spec + contracts): Tasks 1-4
Wave 2 (prompt rewrite + validators + README): Tasks 5-9
Wave 2b (interview doc + validator hook): Tasks 10-11
Wave 3 (org reference deployment overlay): Tasks 12-13

### Dependency Matrix
- 1 blocks 2,3,5
- 2 blocks 5,6
- 3 blocks 7
- 4 blocks 5
- 5 blocks 8,9
- 7 blocks 8
- 10 blocks 11
- 5 blocks 12
- 12 blocks 13

### Agent Dispatch Summary
- Wave 1: writing (2), unspecified-high (2)
- Wave 2: writing (2), quick (2), unspecified-high (1)
- Wave 2b: writing (1), quick (1)
- Wave 3: writing (1), quick (1)

## TODOs

- [x] 1. Lock the Universal Contracts (Invariants)

  **What to do**:
  - If running in a fresh bootstrap repo, create `.sisyphus/evidence/` early to store verification outputs.
    - `mkdir -p .sisyphus/evidence`
  - Start by creating a minimal `UNIVERSAL_AGENT_PRD.md` skeleton that satisfies the QA asserts, then expand content.
    - This avoids retry loops where the validator cannot find required literal tokens.
  - Author the “Core Invariants” section content to be used verbatim by both PRD and scaffold prompt.
  - Add explicit section tags in the PRD:
    - `## UNIVERSAL REQUIREMENTS` (contains Core Invariants)
    - `## REFERENCE IMPLEMENTATION` (contains default/reference choices; allowed to mention frameworks)
  - Include: response envelope, adapter contract (CLI required, HTTP optional), orchestration entrypoint, tool execution contract, policy/approval contract, storage/obs/eval invariants.
  - Add layering invariants:
    - core contracts MUST NOT import provider implementations
    - providers MUST depend only on core interfaces
    - profiles compose providers via interfaces, not concrete implementations
  - Explicitly separate invariants vs variants.
  - IMPORTANT: Keep these literal tokens in English (validators assert them):
    - `## UNIVERSAL REQUIREMENTS`
    - `## REFERENCE IMPLEMENTATION`
    - `Core Invariants`
    - `MUST` / `MUST NOT`

  **Must NOT do**:
  - Do not mention specific libraries (LangGraph/LangChain/LiteLLM) in invariants.
  - Do not include domain schemas or endpoints.

  **Recommended Agent Profile**:
  - Category: `writing` — Reason: spec drafting and precise language.
  - Skills: `[]`
  - Omitted: `playwright` — Reason: no browser automation.

  **Parallelization**: Can Parallel: YES | Wave 1 | Blocks: 2,3,5 | Blocked By: none

  **References**:
  - Source: `.sisyphus/plans/universal-agent-prd-and-scaffold.md` — use this plan as the spec checklist.
  - Scaffold: `agent-scaffold-infra-prompt.md` — sections currently marked “HARD REQUIREMENTS” to reclassify.

  **Acceptance Criteria**:
  - [x] `UNIVERSAL_AGENT_PRD.md` includes a “Core Invariants” section with MUST/MUST NOT bullet rules.

  **QA Scenarios**:
  ```
  Scenario: PRD created with Core Invariants section
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('UNIVERSAL_AGENT_PRD.md').read_text(encoding='utf-8'); assert 'Core Invariants' in t"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-1-core-invariants.txt

  Scenario: MUST/MUST NOT guardrails present
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('UNIVERSAL_AGENT_PRD.md').read_text(encoding='utf-8'); assert 'MUST' in t and 'MUST NOT' in t"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-1-must-guardrails.txt

  Scenario: Universal vs Reference tags exist
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('UNIVERSAL_AGENT_PRD.md').read_text(encoding='utf-8'); assert '## UNIVERSAL REQUIREMENTS' in t and '## REFERENCE IMPLEMENTATION' in t"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-1-tags.txt
  ```

  **Commit**: YES | Message: `docs(prd): define universal agent invariants` | Files: `UNIVERSAL_AGENT_PRD.md`


- [x] 2. Define Provider Plugin Model (interfaces + selection)

  **What to do**:
  - Specify provider interfaces at the PRD level: OrchestratorProvider, LLMClient, ToolRunner, MemoryProvider (optional).
  - Define what “pluggable” means: runtime selection via config, capability introspection via a capabilities report (transport-agnostic; HTTP route is reference-only).
  - Add explicit lifecycle + error mapping contracts:
    - initialization/shutdown stance (stateless by default; lifecycle hooks optional)
    - timeout/retry ownership (LLM vs tool vs orchestrator)
    - minimal error taxonomy (e.g., ValidationError/ProviderError/ToolError) and mapping into the response envelope
    - cancellation/streaming stance (out of scope, but MUST be additive later)
  - Config naming: include *recommended reference keys*; allow aliasing/renaming in other implementations.
  - Define minimum provider metadata (name, version, modes) for manifest.

  **Must NOT do**:
  - Do not require implementing all providers; require only one working reference.

  **Recommended Agent Profile**:
  - Category: `unspecified-high` — Reason: contract design with edge cases.
  - Skills: `[]`

  **Parallelization**: Can Parallel: YES | Wave 1 | Blocks: 5,6 | Blocked By: 1

  **References**:
  - Source: `.sisyphus/plans/universal-agent-prd-and-scaffold.md` — use this plan as the contract checklist.

  **Acceptance Criteria**:
  - [x] PRD includes a “Provider Model” section with explicit interface contracts and config selection semantics.

  **QA Scenarios**:
  ```
  Scenario: Provider selection semantics exist (with reference key names)
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('UNIVERSAL_AGENT_PRD.md').read_text(encoding='utf-8'); assert ('Config' in t or 'Configuration' in t) and ('provider' in t.lower()) and ('profile' in t.lower())"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-2-provider-selection.txt

  Scenario: Pluggable is described as runtime selection
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('UNIVERSAL_AGENT_PRD.md').read_text(encoding='utf-8').lower(); assert 'runtime' in t and 'config' in t"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-2-pluggable-runtime.txt
  ```

  **Commit**: YES | Message: `docs(prd): add provider plugin model` | Files: `UNIVERSAL_AGENT_PRD.md`


- [x] 3. Define Agent Topology Profiles (single / planner_executor / team_subagents)

  **What to do**:
  - Specify profile behavior at contract level: responsibilities, state/artifacts, tool call flow, aggregation semantics.
  - For `planner_executor`: define the plan representation as a stable JSON object (ordered steps, tool calls explicit) and how it is logged as an artifact.
  - For `team_subagents`: define isolation boundaries (I/O only, no shared mutable state except via storage) and deterministic aggregation rules (stable ordering + conflict resolution).
  - Include a section mapping common techniques to profiles:
    - “Claude-style subagent delegation” -> team_subagents
    - “Graph-based orchestration” -> any profile via OrchestratorProvider

  **Must NOT do**:
  - Do not tie profiles to specific libraries.

  **Recommended Agent Profile**:
  - Category: `writing` — Reason: clear spec prose.
  - Skills: `[]`

  **Parallelization**: Can Parallel: YES | Wave 1 | Blocks: 7 | Blocked By: 1

  **References**:
  - Scaffold phases: `agent-scaffold-infra-prompt.md` (ingest/plan/act/evaluate/respond) — convert to profile-agnostic description.

  **Acceptance Criteria**:
  - [x] PRD includes “Profiles” section with three profiles and when-to-use guidance.

  **QA Scenarios**:
  ```
  Scenario: All three profiles are mentioned
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('UNIVERSAL_AGENT_PRD.md').read_text(encoding='utf-8'); assert all(s in t for s in ['single','planner_executor','team_subagents'])"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-3-profiles.txt

  Scenario: Subagent delegation mapping present
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('UNIVERSAL_AGENT_PRD.md').read_text(encoding='utf-8').lower(); assert 'subagent' in t or 'delegation' in t"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-3-subagent-mapping.txt
  ```

  **Commit**: YES | Message: `docs(prd): define topology profiles` | Files: `UNIVERSAL_AGENT_PRD.md`


- [x] 4. Add Deterministic Verification Requirement (mock / record-replay)

  **What to do**:
  - Mandate a `mock` LLM provider mode in the generated scaffold for offline smoke/eval.
  - Define allowed approaches: canned responses, golden transcript, record-replay (optional).
  - Make determinism concrete:
    - fixed seed + injected time source
    - canonicalization rules for matching mock inputs
    - explicitly list which response fields may vary (e.g., request_id) vs must be stable
    - in mock mode: no network calls for LLM/tools/providers (hard requirement)
  - Add acceptance commands to PRD (smoke + eval must pass without external keys).

  **Must NOT do**:
  - Do not require network access for validation.

  **Recommended Agent Profile**:
  - Category: `unspecified-high` — Reason: verification design and pitfalls.
  - Skills: `[]`

  **Parallelization**: Can Parallel: YES | Wave 1 | Blocks: 5 | Blocked By: 1

  **References**:
  - Metis guidance embedded in plan context.

  **Acceptance Criteria**:
  - [x] PRD explicitly states: “default verification runs with `LLM_PROVIDER=mock` and requires no API keys.”

  **QA Scenarios**:
  ```
  Scenario: Mock provider requirement is explicit
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('UNIVERSAL_AGENT_PRD.md').read_text(encoding='utf-8').lower(); assert 'llm_provider=mock' in t or 'mock provider' in t"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-4-mock-requirement.txt

  Scenario: Offline/no-keys language present
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('UNIVERSAL_AGENT_PRD.md').read_text(encoding='utf-8').lower(); assert ('offline' in t) or ('no api key' in t) or ('without api keys' in t)"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-4-offline.txt
  ```

  **Commit**: YES | Message: `docs(prd): require deterministic mock verification` | Files: `UNIVERSAL_AGENT_PRD.md`


- [x] 5. Rewrite `agent-scaffold-infra-prompt.md` into Capability-First Scaffold Spec

  **What to do**:
  - Add a Korean purpose comment at the very top of `agent-scaffold-infra-prompt.md`:
    - It is a generator prompt to create a new runnable agent runtime repo.
    - It is not the `/start-work` plan; it is an input template.
  - Add the same section tags used in the PRD:
    - `UNIVERSAL REQUIREMENTS` (no framework hardcoding)
    - `REFERENCE IMPLEMENTATION` (default providers/profiles for the reference scaffold)
  - Restructure prompt sections:
    - Core Invariants (hard)
    - Providers (interfaces + default reference provider + stub requirements)
    - Profiles (topologies)
    - Config toggles + capabilities contract (transport-agnostic)
    - Verification requirements (mock/offline)
  - Move LangGraph + LiteLLM from universal hard requirements into “Default Reference Implementation (Swappable)”.
  - Relax “REPO STRUCTURE (MUST MATCH)” into “Core required directories + provider-specific additions”.
  - Add explicit banned patterns: domain endpoints, SQL assumptions, logging secrets.
  - Require the generated scaffold to include a user-friendly interview runner (reference-only feature but recommended):
    - `scripts/run_interview.py` (or equivalent) asks Q0-Q12 with options + recommended defaults
    - writes `agent-contract.json` (manifest) locally
    - prints a short summary: selected profile/providers/deployment_target + why
    - must work with `LLM_PROVIDER=mock` (no network) so teams can preview decisions offline

  **Must NOT do**:
  - Do not remove out-of-box runnability requirement.

  **Recommended Agent Profile**:
  - Category: `writing` — Reason: rewriting a long generation prompt precisely.
  - Skills: `[]`

  **Parallelization**: Can Parallel: NO | Wave 2 | Blocks: 8,9 | Blocked By: 1,2,4

  **References**:
  - Source: `agent-scaffold-infra-prompt.md`
  - Spec: `UNIVERSAL_AGENT_PRD.md`

  **Acceptance Criteria**:
  - [x] `agent-scaffold-infra-prompt.md` no longer states LangGraph/LiteLLM as universal “HARD REQUIREMENTS”.
  - [x] Prompt includes explicit provider/profile/config sections.
  - [x] Prompt includes an interview runner requirement under REFERENCE IMPLEMENTATION.
  - [x] File starts with a Korean purpose comment.

  **QA Scenarios**:
  ```
  Scenario: Required section keywords present
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('agent-scaffold-infra-prompt.md').read_text(encoding='utf-8'); assert all(k in t for k in ['Core Invariants','Providers','Profiles','capabilities'])"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-5-sections.txt

  Scenario: Korean purpose comment exists at top
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('agent-scaffold-infra-prompt.md').read_text(encoding='utf-8').lstrip(); assert t.startswith('<!--') and ('목적' in t[:400])"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-5-korean-purpose-comment.txt

  Scenario: 'TECH CHOICES (DECIDED)' removed
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('agent-scaffold-infra-prompt.md').read_text(encoding='utf-8'); assert 'TECH CHOICES (DECIDED)' not in t"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-5-no-tech-choices-decided.txt

  Scenario: Universal vs Reference tags exist
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('agent-scaffold-infra-prompt.md').read_text(encoding='utf-8'); assert 'UNIVERSAL REQUIREMENTS' in t and 'REFERENCE IMPLEMENTATION' in t"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-5-tags.txt
  ```

  **Commit**: YES | Message: `docs(scaffold): make prompt capability-first and pluggable` | Files: `agent-scaffold-infra-prompt.md`


- [x] 6. Add Minimal Machine-Readable Manifest Spec (schema + example)

  **What to do**:
  - Ensure `spec/` exists.
    - `mkdir -p spec`
  - Create a minimal manifest describing chosen profile + providers + modes + version.
  - Provide JSON schema and a JSON example (to keep validation stdlib-only).
  - Reference manifest in PRD and prompt as an output of the capabilities report.
  - Constrain the schema to a validator-friendly subset: `type`, `properties`, `required`, `additionalProperties`.

  **Must NOT do**:
  - Do not create a large spec; keep it minimal and stable.

  **Recommended Agent Profile**:
  - Category: `writing` — Reason: spec definition.
  - Skills: `[]`

  **Parallelization**: Can Parallel: YES | Wave 2 | Blocks: 8 | Blocked By: 2

  **References**:
  - PRD provider metadata requirements.

  **Acceptance Criteria**:
  - [x] `spec/agent-contract.manifest.schema.json` exists.
  - [x] `spec/agent-contract.example.json` validates against the schema subset (validated by `scripts/validate_docs.py`, stdlib-only).

  **QA Scenarios**:
  ```
  Scenario: Schema + example are present
    Tool: Bash
    Steps: test -f spec/agent-contract.manifest.schema.json && test -f spec/agent-contract.example.json
    Expected: exit 0
    Evidence: .sisyphus/evidence/task-6-files-present.txt

  Scenario: Example validates (via validator)
    Tool: Bash
    Steps: python scripts/validate_docs.py
    Expected: exits 0; prints OK; includes a check that validates example.json against the schema subset
    Evidence: .sisyphus/evidence/task-6-validate-docs.txt
  ```

  **Commit**: YES | Message: `docs(spec): add minimal agent contract manifest` | Files: `spec/agent-contract.manifest.schema.json`, `spec/agent-contract.example.json`



- [x] 7. Create `scripts/validate_docs.py` (doc/prompt compliance gate)

  **What to do**:
  - Ensure `scripts/` exists.
    - `mkdir -p scripts`
  - Implement a small script that checks:
    - required sections exist in PRD and scaffold prompt
    - docs tag boundaries exist and are enforced (e.g., `UNIVERSAL REQUIREMENTS` vs `REFERENCE IMPLEMENTATION`)
    - banned patterns are absent in UNIVERSAL sections (domain leakage; mandatory-framework wording)
    - framework/library names (LangGraph/LangChain/LiteLLM/OpenAI/Anthropic) appear only under REFERENCE sections
    - manifest example validates against the schema subset (Task 6)
  - Implement `--explain-checks` to print which checks ran.
  - Implement `--self-test` to run at least one negative-case internal test.
  - Keep it lightweight; no external services.

  **Must NOT do**:
  - Do not introduce heavy dependencies.

  **Recommended Agent Profile**:
  - Category: `quick` — Reason: small Python script + checks.
  - Skills: `[]`

  **Parallelization**: Can Parallel: YES | Wave 2 | Blocks: 8,9 | Blocked By: 3

  **References**:
  - Required sections defined in Tasks 1-4.

  **Acceptance Criteria**:
  - [x] `python scripts/validate_docs.py` exits 0 and prints `OK` when repo is compliant.
  - [x] Script exits non-zero if a required section is missing (add at least one negative test in code comments or a simple internal self-check).

  **QA Scenarios**:
  ```
  Scenario: Validator runs
    Tool: Bash
    Steps: python scripts/validate_docs.py
    Expected: OK
    Evidence: .sisyphus/evidence/task-7-validator-ok.txt

  Scenario: Validator detects a missing section (self-check)
    Tool: Bash
    Steps: python scripts/validate_docs.py --self-test
    Expected: exits 0 after running internal negative cases
    Evidence: .sisyphus/evidence/task-7-validator-selftest.txt
  ```

  **Commit**: YES | Message: `chore(docs): add doc compliance validator` | Files: `scripts/validate_docs.py`


- [x] 8. Update `README.md` to position this repo (PRD + scaffold prompt)

  **What to do**:
  - If `README.md` does not exist yet (fresh bootstrap), create a minimal one first, then update it.
  - Explain:
    - what universal PRD is for
    - how to use `agent-scaffold-infra-prompt.md` to generate a new repo
    - what “providers” and “profiles” mean
    - how to run `scripts/validate_docs.py`
  - Keep it short and non-domain.

  **Must NOT do**:
  - Do not add domain examples.

  **Recommended Agent Profile**:
  - Category: `writing` — Reason: concise repo positioning.
  - Skills: `[]`

  **Parallelization**: Can Parallel: YES | Wave 2 | Blocks: none | Blocked By: 5,7

  **References**:
  - `README.md`
  - `agent-scaffold-infra-prompt.md`

  **Acceptance Criteria**:
- [x] `README.md` includes links to PRD doc and scaffold prompt and validator command.

  **QA Scenarios**:
  ```
  Scenario: README references key artifacts
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('README.md').read_text(encoding='utf-8'); assert all(s in t for s in ['UNIVERSAL_AGENT_PRD','agent-scaffold-infra-prompt.md','validate_docs.py'])"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-8-readme-links.txt

  Scenario: README remains domain-agnostic
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('README.md').read_text(encoding='utf-8').lower(); assert all(x not in t for x in ['ocr','invoice','receipt','kv extraction'])"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-8-no-domain.txt
  ```

  **Commit**: YES | Message: `docs(readme): explain universal PRD + scaffold usage` | Files: `README.md`


- [x] 9. Final Compliance Pass (validator gate)

  **What to do**:
  - Ensure `.sisyphus/evidence/` exists (`mkdir -p .sisyphus/evidence`).
  - Run validator.
  - Ensure validator enforces banned hardcoding (“MUST use LangGraph”, etc.) inside UNIVERSAL sections.
  - Save outputs as evidence.

  **Must NOT do**:
  - Do not skip evidence artifacts.

  **Recommended Agent Profile**:
  - Category: `unspecified-low` — Reason: command execution + checks.
  - Skills: `[]`

  **Parallelization**: Can Parallel: NO | Wave 2 | Blocks: none | Blocked By: 5,6,7,8

  **References**:
  - `scripts/validate_docs.py`
  - `agent-scaffold-infra-prompt.md`
  - `UNIVERSAL_AGENT_PRD.md`

  **Acceptance Criteria**:
  - [x] `python scripts/validate_docs.py` prints OK.
  - [x] Validator enforces: no mandatory-framework phrasing (LangGraph/LangChain/LiteLLM) in universal requirement sections.

  **QA Scenarios**:
  ```
  Scenario: Validator OK
    Tool: Bash
    Steps: python scripts/validate_docs.py
    Expected: OK
    Evidence: .sisyphus/evidence/task-9-validator-ok.txt

  Scenario: Validator explains checks (including mandatory-framework phrasing)
    Tool: Bash
    Steps: python scripts/validate_docs.py --explain-checks
    Expected: output includes a check for mandatory framework phrasing and passes
    Evidence: .sisyphus/evidence/task-9-validator-explain.txt
  ```

  **Commit**: YES | Message: `chore: validate universal PRD and scaffold prompt` | Files: (none, unless validator produces tracked outputs)


- [x] 10. Add Natural-Language Interview Doc (decision capture)

  **What to do**:
  - Ensure `docs/` exists.
    - `mkdir -p docs`
  - Create a short interview doc that:
    - asks a bounded set of questions
    - accepts natural language answers
    - outputs a decision-complete manifest object (JSON) matching the schema fields
  - Include recommendation rules as *library-agnostic* heuristics.
  - Include a “Reference Mapping” section that maps decisions to example stacks (allowed only under REFERENCE IMPLEMENTATION tag).

  **Interview UX Requirements (must be in the doc)**:
  - Each question MUST be presented in this structure:
    - `What I'm asking` (1 sentence)
    - `Options` (3-5 options, plain language)
    - `Recommended default` (exactly 1)
    - `Pros/Cons` (1-2 bullets each option)
    - `Best for` (which project types)
    - `What changes in the scaffold` (explicit: which manifest fields and which artifacts/modules toggle)
  - If the user answers free-form instead of picking an option:
    - The interviewer MUST map it to the closest option, explain why in 1-2 sentences, and allow override.
  - The interview MUST start with project discovery (Q0) so recommendations are contextual.

  **Option Quality Bar (must be in the doc)**:
  - For the following questions, the doc MUST include a full option comparison (Options + Recommended default + Pros/Cons + Best for + What changes in the scaffold):
    - Q7 (Topology)
    - Q8 (Control flow / orchestration model)
    - Q10 (Offline verification)
    - Q11 (Deployment target)
    - Q12 (LLM hosting)
  - “Recommended default” MUST be justified in 1-2 sentences and must be safe for new projects.
  - The doc MUST include a “Safe Defaults” table keyed by Q0 archetype.

  **Copy/Paste Option Cards (write these verbatim into the interview doc)**:
  - Q7 (Topology / agent_profile)
    - Options:
      - `single` (단일 에이전트): 가장 단순한 구조
      - `planner_executor` (플래너/실행 분리): 계획 생성과 실행(툴/부작용)을 분리
      - `team_subagents` (팀/서브에이전트): 역할별로 분해/병렬 실행 후 합성
    - Recommended default: `single` (단, 툴 실행/승인/재시도가 중요하면 `planner_executor`)
    - Best for:
      - single: 챗봇/단순 RAG/선형 파이프라인
      - planner_executor: 툴 자동화, 변경 작업(파일/DB), 승인 게이트
      - team_subagents: 복잡한 리서치/코드+리서치 혼합, 병렬로 결과를 모아야 하는 경우
    - What changes in the scaffold:
      - sets `agent_profile` in manifest
      - planner_executor/team_subagents: plan/artifact 로그 + subagent 레지스트리/어그리게이터 모듈 필요

  - Q8 (Control flow / orchestration_model)
    - Options:
      - `chain` (선형): 단계가 대부분 고정 순서
      - `graph` (분기/루프): 조건 분기, 재시도, 루프(툴-생각-검증) 필요
      - `loop` (이벤트 루프): 스트리밍/백프레셔/이벤트 기반으로 계속 도는 형태
    - Recommended default: `graph` (툴 사용/복잡한 제어가 있으면) else `chain`
    - Best for:
      - chain: 추출/분류/ETL 같은 순방향 처리
      - graph: 에이전트(툴, 재시도, 승인, 다중 라우팅)
      - loop: 장시간 실행, 스트리밍 중심, 특수 런타임 제약
    - What changes in the scaffold:
      - sets `orchestration_model` in manifest
      - graph/loop: 상태(state) + 체크포인트/재시도 정책(또는 동등 기능) 요구

  - Q10 (Offline verification)
    - Options:
      - `required` (기본): API 키 없이도 smoke/eval 가능(LLM mock)
      - `not_required`: 실 LLM 호출 기반 테스트 허용
    - Recommended default: `required`
    - Best for:
      - required: CI 안정성/재현성, 보안(키 없이 가능)
      - not_required: 빠른 프로토타입(단, 회귀 테스트가 흔들림)
    - What changes in the scaffold:
      - sets `mock_mode_required` and enforces “no network in mock mode”

  - Q11 (Deployment target / deployment_target)
    - Options:
      - `local_only`: CLI 중심(서버 배포 없음)
      - `container`: 컨테이너 실행(로컬/서버)
      - `k8s_gitops`: Kubernetes + GitLab CI + ArgoCD
    - Recommended default: `container` (조직 표준이 k8s면 `k8s_gitops`)
    - Best for:
      - local_only: 개인/팀 실험, 배포 불필요
      - container: 단일 서비스 배포/이식성
      - k8s_gitops: 멀티 환경(DEV/STG/PROD), 운영/관측 표준화
    - What changes in the scaffold:
      - sets `deployment_target`
      - k8s_gitops: `deploy/k8s/`, `infra/gitlab/`, `infra/argocd/` 생성(REFERENCE 전용)

  - Q12 (LLM hosting / llm_hosting)
    - Options:
      - `gateway_in_cluster`: 클러스터 내 LLM 게이트웨이(라우팅/폴백/키 중앙화)
      - `direct_api`: 애플리케이션에서 외부 LLM API 직접 호출
      - `self_hosted_endpoint`: 자체 호스팅 모델 엔드포인트(vLLM 등)
    - Recommended default: `gateway_in_cluster` (조직/운영 표준이 있으면)
    - Best for:
      - gateway_in_cluster: 멀티 모델/멀티 프로바이더, 관측/정책/키 중앙화, 장애 폴백
      - direct_api: 가장 단순, 인프라 최소
      - self_hosted_endpoint: 데이터 주권/장기 비용 최적화(운영 난이도↑)
    - What changes in the scaffold:
      - sets `llm_hosting` and LLM provider wiring
      - gateway: 중앙 라우팅 설정/metrics
      - self_hosted: 엔드포인트 헬스체크/리소스 설정(REFERENCE 전용)

  **Reference Recommendations (for REFERENCE IMPLEMENTATION section only)**:
  - Orchestration library:
    - Default: LangGraph for tool-using agents, multi-step control flow, or multi-agent/team patterns.
    - Use LangChain for simple linear (non-cyclic) pipelines.
    - Custom orchestration only for specialized runtime constraints.
  - Rationale to include (short): graph/state/checkpointing/retries; note LangChain AgentExecutor deprecation and prefer modern agent patterns.
  - LLM integration:
    - Default (this org): in-cluster LiteLLM Gateway (routing/fallbacks, centralized keys, Prometheus metrics).
    - Direct provider calls only for minimal complexity prototypes.
    - Self-hosted endpoints for strict sovereignty or high-volume cost reasons.

  **Project Discovery (Q0) (must appear)**:
  - Q0. Project archetype: pick the closest type
    - A) Chat assistant (no tools) — quick conversational agent
    - B) Tool automation agent — runs tools/workflows with guardrails
    - C) Extraction / classification pipeline — structured outputs + validation
    - D) RAG assistant — retrieval + answering, docs as source of truth
    - E) Research / analysis agent — multi-step reasoning + citations/artifacts
    - F) Multi-agent team/subagents — decomposition + aggregation
  - Q0 MUST set sensible defaults (overridable):
    - recommended `agent_profile`
    - recommended `orchestration_model`
    - recommended `memory_model`
    - recommended adapter set (CLI required; HTTP optional)
    - recommended policy/approval posture

  **Exact Question Set (must appear verbatim as headings or numbered items)**:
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

  **Manifest Mapping Rules (must be in the doc)**:
  - Q0 sets initial defaults; later answers may override
  - If Q7 indicates subagent/team decomposition → `agent_profile=team_subagents`
  - Else if Q7 indicates explicit planning + execution separation → `agent_profile=planner_executor`
  - Else → `agent_profile=single`
  - If Q8 indicates heavy branching/loops → `orchestration_model=graph` else `chain`
  - If Q10 offline/no keys YES → require `LLM_PROVIDER=mock` in verification + “no network in mock mode”
  - If Q11 indicates k8s_gitops → set `deployment_target=k8s_gitops` and include reference artifacts (deploy/k8s, infra/gitlab, infra/argocd)

  **Must NOT do**:
  - Do not mandate any framework/library.
  - Do not include domain examples.

  **Recommended Agent Profile**:
  - Category: `writing` — Reason: structured interview doc with crisp questions.
  - Skills: `[]`

  **Parallelization**: Can Parallel: YES | Wave 2b | Blocks: 11 | Blocked By: 1,2,3,4

  **References**:
  - Source checklist: `.sisyphus/plans/universal-agent-prd-and-scaffold.md`

  **Acceptance Criteria**:
  - [ ] `docs/universal-agent-interview.md` exists.
  - [ ] Doc includes: question set, output manifest fields, recommendation rules, guardrails.
  - [ ] Doc includes Interview UX Requirements and Q0 project discovery.

  **QA Scenarios**:
  ```
  Scenario: Interview doc includes required sections
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('docs/universal-agent-interview.md').read_text(encoding='utf-8'); assert all(s in t for s in ['Output','Interview Questions','Recommendation','Guardrails','Interview UX Requirements','Q0. Project archetype'])"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-10-interview-sections.txt

  Scenario: Interview doc stays library-agnostic in UNIVERSAL section
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('docs/universal-agent-interview.md').read_text(encoding='utf-8'); u=t.split('REFERENCE MAPPING')[0].lower(); assert all(x not in u for x in ['langgraph','langchain','litellm','openai','anthropic'])"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-10-no-framework-universal.txt
  ```

  **Commit**: YES | Message: `docs: add universal agent interview guide` | Files: `docs/universal-agent-interview.md`


- [x] 11. Extend `scripts/validate_docs.py` to enforce interview + manifest alignment

  **What to do**:
  - Add validator checks:
    - interview doc exists and includes required headings
    - interview doc’s listed output fields cover schema required fields
    - interview doc includes Q0 and the Interview UX Requirements block
    - interview doc includes option cards for Q7/Q8/Q10/Q11/Q12 (presence checks for `Options:` and `Recommended default:` under each)
  - Ensure stdlib-only.

  **Must NOT do**:
  - Do not parse freeform natural language; validate presence/coverage only.

  **Recommended Agent Profile**:
  - Category: `quick` — Reason: small validator update.
  - Skills: `[]`

  **Parallelization**: Can Parallel: NO | Wave 2b | Blocks: none | Blocked By: 10

  **References**:
  - `scripts/validate_docs.py`
  - `spec/agent-contract.manifest.schema.json`
  - `docs/universal-agent-interview.md`

  **Acceptance Criteria**:
  - [ ] `python scripts/validate_docs.py --explain-checks` includes interview alignment checks.

  **QA Scenarios**:
  ```
  Scenario: Validator reports interview checks
    Tool: Bash
    Steps: python scripts/validate_docs.py --explain-checks
    Expected: output mentions interview validation
    Evidence: .sisyphus/evidence/task-11-explain-interview.txt

  Scenario: Validator checks option cards are present
    Tool: Bash
    Steps: python scripts/validate_docs.py --explain-checks
    Expected: output mentions option-card presence checks for Q7/Q8/Q10/Q11/Q12
    Evidence: .sisyphus/evidence/task-11-explain-option-cards.txt
  ```

  **Commit**: YES | Message: `chore(docs): validate interview and manifest alignment` | Files: `scripts/validate_docs.py`


- [x] 12. Add Org Reference Deployment Overlay Doc (K8s + GitOps)

  **What to do**:
  - Ensure `docs/` exists.
    - `mkdir -p docs`
  - Create `docs/reference-deployment-k8s-gitops.md` as REFERENCE IMPLEMENTATION only.
  - Document decisions and expectations aligned to the infra baseline:
    - container build: Podman
    - CI: GitLab pipelines (build/test/image)
    - delivery: ArgoCD sync
    - ingress: Cilium Ingress (HTTP adapter) + optional Nginx edge for streaming use-cases
    - storage connectors expected in reference scaffold: MinIO/PostgreSQL/MongoDB/Redis (as selectable STORE_MODE/provider)
    - observability: Prometheus metrics endpoint + Loki-compatible structured logs + Grafana dashboard placeholders
  - Keep this doc clearly separated from UNIVERSAL REQUIREMENTS.

  **Must NOT do**:
  - Do not introduce domain logic.
  - Do not claim these are universal requirements.

  **Recommended Agent Profile**:
  - Category: `writing` — Reason: infra-aligned reference guidance.
  - Skills: `[]`

  **Parallelization**: Can Parallel: YES | Wave 3 | Blocks: 13 | Blocked By: 5

  **References**:
  - Infra baseline section in this plan.
  - `agent-scaffold-infra-prompt.md` (must reflect that deploy overlay is reference-only).

  **Acceptance Criteria**:
  - [ ] `docs/reference-deployment-k8s-gitops.md` exists.
  - [ ] Doc contains an explicit banner: REFERENCE IMPLEMENTATION.

  **QA Scenarios**:
  ```
  Scenario: Reference deployment doc exists and tagged
    Tool: Bash
    Steps: python -c "from pathlib import Path; p=Path('docs/reference-deployment-k8s-gitops.md'); t=p.read_text(encoding='utf-8'); assert 'REFERENCE IMPLEMENTATION' in t"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-12-ref-deploy-tag.txt
  ```

  **Commit**: YES | Message: `docs(ref): add k8s gitops deployment overlay` | Files: `docs/reference-deployment-k8s-gitops.md`


- [x] 13. Update Scaffold Prompt to Include Optional K8s/GitOps Artifacts (reference-only)

  **What to do**:
  - Update `agent-scaffold-infra-prompt.md` so the generator:
    - always generates core runtime per UNIVERSAL REQUIREMENTS
    - optionally generates `deploy/k8s/` and `infra/gitlab/` and `infra/argocd/` when `deployment_target=k8s_gitops` in manifest
  - Make it explicit that these artifacts are part of the REFERENCE IMPLEMENTATION for this org.

  **Must NOT do**:
  - Do not make k8s artifacts mandatory.

  **Recommended Agent Profile**:
  - Category: `writing` — Reason: prompt updates + boundary clarity.
  - Skills: `[]`

  **Parallelization**: Can Parallel: NO | Wave 3 | Blocks: none | Blocked By: 12

  **References**:
  - `agent-scaffold-infra-prompt.md`
  - `docs/reference-deployment-k8s-gitops.md`

  **Acceptance Criteria**:
  - [ ] Prompt includes a manifest-driven switch for `deployment_target=k8s_gitops`.
  - [ ] Prompt states k8s/gitops artifacts are reference-only.

  **QA Scenarios**:
  ```
  Scenario: Prompt contains deployment_target switch language
    Tool: Bash
    Steps: python -c "from pathlib import Path; t=Path('agent-scaffold-infra-prompt.md').read_text(encoding='utf-8'); assert 'deployment_target' in t and 'k8s_gitops' in t"
    Expected: exits 0
    Evidence: .sisyphus/evidence/task-13-prompt-deploy-switch.txt
  ```

  **Commit**: YES | Message: `docs(scaffold): add k8s gitops reference artifact switch` | Files: `agent-scaffold-infra-prompt.md`


## Final Verification Wave (4 parallel agents, ALL must APPROVE)
- [x] F1. Plan Compliance Audit — oracle
- [x] F2. Code/Spec Quality Review — unspecified-high
- [x] F3. Repo Usability Check (new user POV) — writing
- [x] F4. Scope Fidelity Check (no domain leakage) — deep

## Notes for This Org’s Infra
- This plan assumes the reference implementation targets K8s + GitOps (GitLab CI + ArgoCD) and observability via Prometheus/Loki/Grafana.
- These infra bindings MUST remain under REFERENCE IMPLEMENTATION sections/docs; UNIVERSAL REQUIREMENTS stay framework/platform agnostic.

## Commit Strategy
- Use small, atomic commits per task (docs/spec/script), following commit messages suggested above.
- Avoid bundling prompt rewrite with validator changes in the same commit if it makes review harder.

## Success Criteria
- The PRD and scaffold prompt are framework-agnostic by contract.
- Frameworks appear only as swappable defaults/reference providers.
- Generated scaffold requirements include deterministic offline verification via a mock provider.
- `scripts/validate_docs.py` provides an enforceable compliance gate.
