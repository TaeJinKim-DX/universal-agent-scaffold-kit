#!/usr/bin/env python3
"""Interactive decision interview for agent scaffold customization.

This script asks Q0-Q12 from the interview guide and writes:
- agent-contract.json (schema-compatible manifest for this kit)
- agent-contract.reference-overrides.json (reference-only deployment/runtime choices)
"""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import TypedDict


Option = tuple[str, str]


class Question(TypedDict):
    """Interview question schema used by the runner."""

    id: str
    text: str
    options: list[Option]
    default: str


QUESTIONS: list[Question] = [
    {
        "id": "Q0",
        "text": "프로젝트 유형",
        "options": [
            ("chat", "챗 어시스턴트 (툴 없음)"),
            ("tool_automation", "툴 자동화 에이전트"),
            ("extraction", "추출/분류 파이프라인"),
            ("rag", "RAG 어시스턴트"),
            ("research", "리서치/분석 에이전트"),
            ("team", "멀티 에이전트 팀/서브에이전트"),
        ],
        "default": "chat",
    },
    {
        "id": "Q1",
        "text": "핵심 목표 출력 스타일",
        "options": [
            ("natural", "자연어만"),
            ("json_first", "JSON 우선 구조화 출력"),
            ("mixed", "혼합 (사람용 텍스트 + 기계용 JSON)"),
        ],
        "default": "mixed",
    },
    {
        "id": "Q2",
        "text": "실행 환경",
        "options": [
            ("local_ci", "로컬 / CI 전용"),
            ("server", "서버 (VM / 베어메탈)"),
            ("container", "컨테이너"),
            ("serverless", "서버리스"),
        ],
        "default": "container",
    },
    {
        "id": "Q3",
        "text": "지연시간 모드",
        "options": [
            ("interactive", "인터랙티브 (<5초)"),
            ("batch", "배치"),
            ("async", "비동기 작업"),
        ],
        "default": "interactive",
    },
    {
        "id": "Q4",
        "text": "데이터 민감도",
        "options": [
            ("low", "낮음"),
            ("med", "보통"),
            ("high", "높음"),
        ],
        "default": "med",
    },
    {
        "id": "Q5",
        "text": "툴 권한 범위",
        "options": [
            ("read_only", "읽기 전용"),
            ("mutating", "상태 변경 가능"),
            ("networked", "외부 네트워크 호출 허용"),
        ],
        "default": "read_only",
    },
    {
        "id": "Q6",
        "text": "승인 게이트",
        "options": [("on", "사용"), ("off", "미사용")],
        "default": "off",
    },
    {
        "id": "Q7",
        "text": "토폴로지",
        "options": [
            ("single", "단일"),
            ("planner_executor", "플래너 + 실행기"),
            ("team_subagents", "팀 / 서브에이전트"),
        ],
        "default": "single",
    },
    {
        "id": "Q8",
        "text": "제어 흐름",
        "options": [("chain", "대부분 선형"), ("graph", "분기 / 루프 / 재시도")],
        "default": "chain",
    },
    {
        "id": "Q9",
        "text": "메모리 모델",
        "options": [
            ("none", "없음"),
            ("light_retrieval", "경량 검색"),
            ("enterprise_retrieval", "엔터프라이즈 검색"),
        ],
        "default": "none",
    },
    {
        "id": "Q10",
        "text": "오프라인 검증 필요 여부",
        "options": [("yes", "예 (권장)"), ("no", "아니오")],
        "default": "yes",
    },
    {
        "id": "Q11",
        "text": "배포 타겟",
        "options": [
            ("local_only", "로컬 전용"),
            ("container", "컨테이너"),
            ("k8s_gitops", "Kubernetes + GitOps"),
        ],
        "default": "container",
    },
    {
        "id": "Q12",
        "text": "LLM 호스팅 방식",
        "options": [
            ("gateway_in_cluster", "클러스터 내부 게이트웨이"),
            ("direct_api", "외부 API 직접 호출"),
            ("self_hosted_endpoint", "자체 호스팅 엔드포인트"),
        ],
        "default": "gateway_in_cluster",
    },
]


QUESTION_GUIDE: dict[str, str] = {
    "Q0": "어떤 종류의 에이전트를 만들지 먼저 정합니다.",
    "Q1": "결과를 사람 친화적으로 볼지, 시스템 연동용으로 구조화할지 정합니다.",
    "Q2": "어디서 실행할지(로컬/서버/컨테이너/서버리스)를 정합니다.",
    "Q3": "응답 속도 우선인지, 처리량/비용 우선인지 정합니다.",
    "Q4": "데이터 민감도에 따라 보안/로그 정책 강도를 정합니다.",
    "Q5": "에이전트가 읽기만 할지, 변경/외부호출도 할지 정합니다.",
    "Q6": "위험 작업 전에 사용자 승인 절차를 둘지 정합니다.",
    "Q7": "실행 구조(단일/분리/팀)를 정합니다.",
    "Q8": "흐름을 단순 선형으로 갈지, 분기/재시도를 쓸지 정합니다.",
    "Q9": "검색/메모리 기능의 수준을 정합니다.",
    "Q10": "API 키 없이도 테스트 가능하게 오프라인 검증을 강제할지 정합니다.",
    "Q11": "배포 형태(로컬/컨테이너/k8s_gitops)를 정합니다.",
    "Q12": "LLM 연결 방식을 정합니다.",
}


OPTION_GUIDE: dict[str, dict[str, str]] = {
    "Q0": {
        "chat": "예: 챗봇 FAQ/도우미",
        "tool_automation": "예: 반복 작업 자동화(파일/시스템 처리)",
        "extraction": "예: 문서에서 정보 추출/분류",
        "rag": "예: 사내 문서 검색 기반 답변",
        "research": "예: 자료 조사 후 요약/분석 보고",
        "team": "예: 역할별 에이전트 협업",
    },
    "Q1": {
        "natural": "사람이 읽기 쉬운 답변 위주",
        "json_first": "시스템 연동/자동처리 위주",
        "mixed": "읽기 + 연동을 같이 챙기는 균형형",
    },
    "Q2": {
        "local_ci": "개인/소규모 테스트에 적합",
        "server": "운영 서버에 직접 배포",
        "container": "재현성과 배포 표준화에 유리",
        "serverless": "운영 부담은 낮지만 제약이 있음",
    },
    "Q3": {
        "interactive": "즉시 응답 UX가 중요한 경우",
        "batch": "대량 처리/비용 최적화 중심",
        "async": "오래 걸리는 작업을 백그라운드 처리",
    },
    "Q4": {
        "low": "민감정보 거의 없음",
        "med": "일반 서비스 수준의 보호 필요",
        "high": "개인/민감 데이터 중심, 엄격한 통제 필요",
    },
    "Q5": {
        "read_only": "조회/요약 중심으로 안전하게 시작",
        "mutating": "파일/상태 변경 작업 포함",
        "networked": "외부 API/서비스 연동 포함",
    },
    "Q6": {
        "on": "실수 방지를 위해 변경 전 승인",
        "off": "빠른 실험/자동화 우선",
    },
    "Q7": {
        "single": "가장 단순, 빠른 시작",
        "planner_executor": "계획과 실행을 분리해 통제력 강화",
        "team_subagents": "복잡한 문제를 역할 분해",
    },
    "Q8": {
        "chain": "단순 순차 처리",
        "graph": "조건 분기/재시도/루프 처리",
    },
    "Q9": {
        "none": "검색 기능 없이 단순 운영",
        "light_retrieval": "기본 문서 검색 연동",
        "enterprise_retrieval": "대규모/권한 기반 검색",
    },
    "Q10": {
        "yes": "키 없이도 테스트 가능한 안전한 기본값",
        "no": "실제 API 중심 빠른 실험",
    },
    "Q11": {
        "local_only": "로컬 실행 중심",
        "container": "일반적인 팀 표준 배포",
        "k8s_gitops": "조직형 운영 자동화 배포",
    },
    "Q12": {
        "gateway_in_cluster": "내부 게이트웨이로 중앙 관리",
        "direct_api": "외부 API 직접 연동",
        "self_hosted_endpoint": "자체 모델/엔드포인트 운영",
    },
}


Q0_DEFAULTS: dict[str, dict[str, object]] = {
    "chat": {
        "profile": "single",
        "orchestration_model": "chain",
        "memory_model": "none",
        "adapters": {"cli": True, "http": False},
        "approval_mode": "off",
    },
    "tool_automation": {
        "profile": "planner_executor",
        "orchestration_model": "graph",
        "memory_model": "none",
        "adapters": {"cli": True, "http": True},
        "approval_mode": "on",
    },
    "extraction": {
        "profile": "single",
        "orchestration_model": "chain",
        "memory_model": "none",
        "adapters": {"cli": True, "http": False},
        "approval_mode": "off",
    },
    "rag": {
        "profile": "single",
        "orchestration_model": "graph",
        "memory_model": "light_retrieval",
        "adapters": {"cli": True, "http": True},
        "approval_mode": "off",
    },
    "research": {
        "profile": "planner_executor",
        "orchestration_model": "graph",
        "memory_model": "light_retrieval",
        "adapters": {"cli": True, "http": True},
        "approval_mode": "off",
    },
    "team": {
        "profile": "team_subagents",
        "orchestration_model": "graph",
        "memory_model": "none",
        "adapters": {"cli": True, "http": True},
        "approval_mode": "off",
    },
}


def _prompt_choice(question: Question) -> str:
    """Prompt one question and return the selected option key."""
    qid = str(question["id"])
    text = str(question["text"])
    options = question["options"]
    default = str(question["default"])

    print(f"\n{qid}. {text}")
    guide = QUESTION_GUIDE.get(qid)
    if guide:
        print(f"   안내: {guide}")
    for idx, option in enumerate(options, start=1):
        key, label = option
        marker = " (default)" if key == default else ""
        print(f"  {idx}) {label} [{key}]{marker}")
        detail = OPTION_GUIDE.get(qid, {}).get(str(key))
        if detail:
            print(f"     - {detail}")

    try:
        raw = input("옵션 번호 또는 키를 입력하세요 (Enter=기본값): ").strip()
    except EOFError:
        print(f"EOF 감지. 기본값 사용: {default}")
        return default
    if raw == "":
        return default

    keys = {str(key) for key, _ in options}
    if raw in keys:
        return raw

    if raw.isdigit():
        idx = int(raw)
        if 1 <= idx <= len(options):
            return str(options[idx - 1][0])

    mapped = _map_free_form_answer(raw, options)
    if mapped is not None:
        print(f"자유입력 '{raw}'을(를) '{mapped}'로 매핑했습니다. 필요하면 다시 실행해 변경하세요.")
        return mapped

    print(f"유효하지 않은 입력 '{raw}'. 기본값 사용: {default}")
    return default


def _map_free_form_answer(raw: str, options: list[Option]) -> str | None:
    """Map free-form input to the closest known option key."""
    text = raw.strip().lower()
    if not text:
        return None

    available = {key for key, _ in options}

    keyword_map: dict[str, tuple[str, ...]] = {
        "single": ("single", "simple", "one", "solo"),
        "planner_executor": ("planner", "executor", "plan", "split"),
        "team_subagents": ("team", "multi", "subagent", "sub-agent"),
        "chain": ("linear", "chain", "simple flow"),
        "graph": ("graph", "branch", "loop", "retry"),
        "none": ("none", "no", "off", "disable"),
        "light_retrieval": ("light", "basic retrieval", "small rag"),
        "enterprise_retrieval": ("enterprise", "advanced retrieval", "full rag"),
        "local_only": ("local", "ci", "dev only"),
        "container": ("container", "docker", "podman"),
        "k8s_gitops": ("k8s", "kubernetes", "gitops", "argocd"),
        "gateway_in_cluster": ("gateway", "in-cluster", "litellm"),
        "direct_api": ("api", "direct", "saas"),
        "self_hosted_endpoint": ("self-hosted", "onprem", "on-prem", "local model"),
        "yes": ("yes", "y", "true", "required"),
        "no": ("no", "n", "false", "not needed"),
        "on": ("on", "enable", "required"),
        "off": ("off", "disable", "not needed"),
        "chat": ("chat", "assistant", "qa"),
        "tool_automation": ("tool", "automation", "workflow", "planner", "executor", "plan"),
        "extraction": ("extract", "classification", "parse"),
        "rag": ("rag", "retrieval", "knowledge"),
        "research": ("research", "analysis", "investigation"),
        "team": ("team", "multi", "subagent", "swarm"),
        "natural": ("natural", "text", "plain"),
        "json_first": ("json", "structured"),
        "mixed": ("mixed", "both", "hybrid"),
        "local_ci": ("local", "ci"),
        "server": ("server", "vm", "baremetal", "bare-metal"),
        "serverless": ("serverless", "lambda", "function"),
        "interactive": ("interactive", "realtime", "real-time", "fast"),
        "batch": ("batch", "bulk", "offline job"),
        "async": ("async", "queue", "background"),
        "low": ("low",),
        "med": ("medium", "med"),
        "high": ("high",),
        "read_only": ("read-only", "readonly", "safe"),
        "mutating": ("mutating", "write", "change state"),
        "networked": ("network", "external", "internet"),
    }

    best_key: str | None = None
    best_score = 0

    for key in available:
        score = 0
        if text == key:
            score += 100
        if key in text:
            score += 10
        label = ""
        for option_key, option_label in options:
            if option_key == key:
                label = option_label.lower()
                break
        if label and text in label:
            score += 15
        if label:
            for word in text.replace("/", " ").replace("-", " ").split():
                if word and word in label:
                    score += 2
        for token in keyword_map.get(key, ()):
            if token in text:
                score += 5
        if score > best_score:
            best_score = score
            best_key = key

    if best_key is None or best_score <= 0:
        return None
    return best_key


def _derive_reference_decisions(answers: dict[str, str]) -> dict[str, object]:
    """Derive scaffold reference decisions from interview answers."""
    base = dict(Q0_DEFAULTS[answers["Q0"]])
    base["goal_output_style"] = answers["Q1"]
    base["runtime_environment"] = answers["Q2"]
    base["latency_mode"] = answers["Q3"]
    base["data_sensitivity"] = answers["Q4"]
    base["tooling_permissions"] = answers["Q5"]
    base["profile"] = answers["Q7"]
    base["orchestration_model"] = answers["Q8"]
    base["memory_model"] = answers["Q9"]
    base["mock_required"] = answers["Q10"] == "yes"
    base["deployment_target"] = answers["Q11"]
    base["llm_hosting"] = answers["Q12"]
    if answers["Q6"] in {"on", "off"}:
        base["approval_mode"] = answers["Q6"]
    return base


def _questions_for_q0(q0_answer: str) -> list[Question]:
    questions = deepcopy(QUESTIONS)
    defaults = Q0_DEFAULTS.get(q0_answer)
    if not isinstance(defaults, dict):
        return questions

    q6_default = defaults.get("approval_mode")
    q7_default = defaults.get("profile")
    q8_default = defaults.get("orchestration_model")
    q9_default = defaults.get("memory_model")

    for question in questions:
        qid = str(question["id"])
        if qid == "Q6" and isinstance(q6_default, str):
            question["default"] = q6_default
        elif qid == "Q7" and isinstance(q7_default, str):
            question["default"] = q7_default
        elif qid == "Q8" and isinstance(q8_default, str):
            question["default"] = q8_default
        elif qid == "Q9" and isinstance(q9_default, str):
            question["default"] = q9_default
    return questions


def _build_manifest(decisions: dict[str, object]) -> dict[str, object]:
    """Build schema-compatible agent-contract manifest."""
    llm_hosting = str(decisions["llm_hosting"])
    llm_name = {
        "gateway_in_cluster": "litellm-gateway",
        "direct_api": "direct-api",
        "self_hosted_endpoint": "self-hosted-endpoint",
    }.get(llm_hosting, "mock")

    providers: dict[str, object] = {
        "orchestrator": {"name": "reference-orchestrator", "version": "0.1.0", "modes": ["sync"]},
        "llm": {"name": llm_name, "version": "0.1.0", "modes": ["sync"]},
        "tools": {"name": "inprocess", "version": "0.1.0", "modes": ["sync"]},
    }

    memory_model = str(decisions["memory_model"])
    if memory_model != "none":
        providers["memory"] = {"name": memory_model, "version": "0.1.0", "modes": ["sync"]}

    adapters = decisions["adapters"]
    if not isinstance(adapters, dict):
        adapters = {"cli": True, "http": False}

    manifest = {
        "version": "1",
        "profile": str(decisions["profile"]),
        "providers": providers,
        "capabilities": {
            "adapters": {"cli": bool(adapters.get("cli", True)), "http": bool(adapters.get("http", False))},
            "verification": {"mock_required": bool(decisions["mock_required"])},
        },
    }
    return manifest


def _write_json(path: Path, payload: dict[str, object]) -> None:
    """Write JSON payload with stable formatting."""
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    """Run interview and write manifest plus reference decisions."""
    print("Universal Agent 인터뷰 러너")
    print("답변을 바탕으로 즉시 스캐폴드 커스터마이징용 agent-contract.json을 생성합니다.")

    answers: dict[str, str] = {}
    first_question = QUESTIONS[0]
    answers[str(first_question["id"])] = _prompt_choice(first_question)

    guided_questions = _questions_for_q0(answers["Q0"])
    for question in guided_questions[1:]:
        answers[str(question["id"])] = _prompt_choice(question)

    decisions = _derive_reference_decisions(answers)
    manifest = _build_manifest(decisions)

    contract_path = Path("agent-contract.json")
    overrides_path = Path("agent-contract.reference-overrides.json")

    _write_json(contract_path, manifest)
    _write_json(
        overrides_path,
        {
            "answers": answers,
            "reference_decisions": decisions,
        },
    )

    print("\n생성된 파일:")
    print(f"- {contract_path}")
    print(f"- {overrides_path}")

    llm_provider = "unknown"
    providers_obj = manifest.get("providers")
    if isinstance(providers_obj, dict):
        llm_obj = providers_obj.get("llm")
        if isinstance(llm_obj, dict):
            name_obj = llm_obj.get("name")
            if isinstance(name_obj, str):
                llm_provider = name_obj

    mock_required = False
    capabilities_obj = manifest.get("capabilities")
    if isinstance(capabilities_obj, dict):
        verification_obj = capabilities_obj.get("verification")
        if isinstance(verification_obj, dict):
            mock_obj = verification_obj.get("mock_required")
            if isinstance(mock_obj, bool):
                mock_required = mock_obj

    print("\n요약:")
    print(f"- profile: {manifest['profile']}")
    print(f"- llm provider: {llm_provider}")
    print(f"- deployment_target: {decisions['deployment_target']}")
    print(f"- mock_required: {mock_required}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
