# Universal Agent Scaffold Kit

공식 프로젝트 이름: `Universal Agent Scaffold Kit`

이 저장소는 프레임워크 비종속(agent framework-agnostic) 에이전트 런타임 계약을 정의하고,
그 계약을 기반으로 새 스캐폴드 레포를 생성하기 위한 docs-first 킷입니다.

## 이 레포가 제공하는 것

- 배포 가능한 커스터마이징 킷 (계약 + 인터뷰 + 스캐폴드 프롬프트 + 검증기)
- 완성형 프로덕션 런타임 자체는 아님

## 60초 커스터마이징 흐름

1. `python3 scripts/run_interview.py` 실행 후 Q0~Q12에 답변
2. 생성된 `agent-contract.json`, `agent-contract.reference-overrides.json` 확인 (`reference-overrides`에는 Q1~Q12 결정이 저장됨)
3. `agent-scaffold-infra-prompt.md`의 `COPY/PASTE PROMPT (for repo generation)`를 LLM에 붙여 넣고, 같은 컨텍스트에 `agent-contract.json` 내용도 함께 제공
4. 위 결정을 반영한 git-ready 스캐폴드 레포 생성 요청
5. 본 레포(문서/스펙 변경 포함)는 `python3 scripts/validate_docs.py`로 검증

## 초보자용 완료 기준 (Done Checklist)

아래 4개가 충족되면 "원하는 에이전트 생성 시작"이 가능한 상태입니다.

1. `python3 scripts/run_interview.py` 실행 후 `agent-contract.json`이 생성됨
2. OpenCode/OhMyOpenCode에 COPY/PASTE PROMPT + `agent-contract.json`을 함께 전달함
3. 새 디렉터리에 git-ready scaffold 레포(전체 파일 트리 + 전체 파일 내용)가 생성됨
4. 본 레포 기준 `python3 scripts/validate_docs.py` 결과가 `OK`임

## OpenCode / OhMyOpenCode에서 바로 시작하기

OhMyOpenCode를 켠 뒤 아래 순서대로 입력하면 바로 시작됩니다.

- 문서/설계 산출물은 영어(English) 중심이어도 괜찮지만,
- 실제 사용자에게 던지는 질문(인터뷰/확인 질문)은 한국어로 진행하도록 지시하세요.

1) 인터뷰 실행 (결정 파일 생성)

```bash
python3 scripts/run_interview.py
```

2) 생성 완료 후, OpenCode 채팅창에 아래 문장을 그대로 입력

```text
`agent-contract.json` 결정을 기준으로 `agent-scaffold-infra-prompt.md`의 COPY/PASTE PROMPT를 적용해서, 새로운 디렉터리에 git-ready scaffold 레포를 전체 파일 트리와 전체 파일 내용으로 생성해줘. 단, topology/profile은 `single`, `planner_executor`, `team_subagents` 3개에 고정하지 말고 내 요구사항 기준으로 가능한 대안도 함께 비교 제시한 뒤 최적안을 선택해줘.
```

한국어 질문 지시를 포함하려면 아래 문구를 추가하세요:

```text
문서와 내부 키/스키마/코드 주석은 영어를 유지해도 되지만, 최종 사용자에게 묻는 인터뷰 질문/확인 질문은 기본 한국어로 해줘.
```

3) 생성 결과 검증 요청 문구 (선택)

```text
생성된 레포에서 LLM_PROVIDER=mock 기준으로 오프라인 smoke 경로와 기본 검증 커맨드까지 실행 가능한지 체크리스트로 점검해줘.
```

편향 방지 강화를 원하면 아래 문구를 추가로 사용하세요:

```text
기본 예시 3개를 앵커로 삼지 말고, 내 목표/제약(승인 정책, 툴 부작용, 배포 환경, 지연/비용)에 따라 토폴로지 대안 2~4개를 먼저 비교해줘. 각 대안의 장단점과 왜 탈락/채택했는지도 명시해줘.
```

### OpenCode/OhMyOpenCode가 없을 때 (대체 경로)

아무 LLM 채팅 도구(웹/앱)로도 진행할 수 있습니다.

1. `python3 scripts/run_interview.py`로 `agent-contract.json` 생성
2. `agent-scaffold-infra-prompt.md`의 `COPY/PASTE PROMPT` 본문 복사
3. 같은 대화에 `agent-contract.json` 내용을 함께 붙여넣기
4. 아래를 명시해서 요청:
   - 새 디렉터리 기준
   - 전체 파일 트리
   - 각 파일 전체 내용(생략 없음)
   - git-ready 형태

## 사전 준비

- Python 3.11+
- `scripts/run_interview.py`, `scripts/validate_docs.py`는 외부 패키지 없이 동작

## 트러블슈팅 (빠른 확인)

- `python3: command not found`
  - Python 3.11+ 설치 후 다시 실행
- `agent-contract.json`이 안 만들어짐
  - 레포 루트에서 `python3 scripts/run_interview.py` 실행했는지 확인
- 생성된 스캐폴드가 인터뷰 결정을 반영하지 않음
  - LLM 프롬프트에 `agent-contract.json` 내용을 반드시 같은 컨텍스트로 전달
- 문서 검증 실패
  - `python3 scripts/validate_docs.py --explain-checks`로 실패 체크 항목 확인

## 핵심 아티팩트

- [`UNIVERSAL_AGENT_PRD.md`](UNIVERSAL_AGENT_PRD.md) (`UNIVERSAL_AGENT_PRD`): 구현이 반드시 지켜야 할 핵심 계약(불변조건, 인터페이스, 검증 요구사항)
- [`agent-scaffold-infra-prompt.md`](agent-scaffold-infra-prompt.md): 새로운 실행 가능한 스캐폴드 레포를 생성하기 위한 copy/paste 프롬프트
- [`scripts/validate_docs.py`](scripts/validate_docs.py) (`validate_docs.py`): PRD/프롬프트가 UNIVERSAL vs REFERENCE 규칙을 준수하는지 검사하는 stdlib-only 검증기
- [`scripts/run_interview.py`](scripts/run_interview.py): Q0~Q12 답변으로 계약 파일을 생성하는 인터랙티브 커스터마이징 러너
- [`docs/repo-file-map.md`](docs/repo-file-map.md): 파일별 목적 안내 맵

## 핵심 개념

### Providers

- Provider는 런타임에서 교체 가능한 구현 모듈입니다(예: orchestrator, LLM client, tool runner, optional memory).
- 계약은 provider 인터페이스 + capabilities report를 정의하고, 스캐폴드는 기본 동작 provider set + 선택 stub를 가질 수 있습니다.

### Profiles

- Profile은 실행 토폴로지/책임 분리입니다(예: `single`, `planner_executor`, `team_subagents`).
- 위 3개는 "대표 예시"이며 고정/강제 목록이 아닙니다. OhMyOpenCode는 목적에 맞는 다른 토폴로지도 제안/구성할 수 있습니다.
- Profile은 concrete 구현이 아니라 provider 인터페이스를 조합합니다.

## 스캐폴드 생성 방법

먼저 커스터마이징 결정을 만들고 싶다면:

```bash
python3 scripts/run_interview.py
```

그 다음:

1. [`agent-scaffold-infra-prompt.md`](agent-scaffold-infra-prompt.md)를 엽니다.
2. `COPY/PASTE PROMPT (for repo generation)` 섹션을 LLM에 붙여 넣습니다.
3. 새로운 디렉터리에 전체 파일 트리 + 전체 파일 내용으로 git-ready 레포를 출력하도록 요청합니다.
4. 생성된 레포에서 manifest/config를 목적에 맞게 조정합니다.

## 결정론적 오프라인 검증 (개요)

- 생성되는 스캐폴드는 `LLM_PROVIDER=mock` 기반의 오프라인/무키 검증 경로를 지원해야 합니다.
- mock 모드에서는 외부 네트워크 호출 없이 재현 가능한 동작을 유지해야 합니다.

## 이 레포 검증

```bash
python3 scripts/validate_docs.py
python3 scripts/validate_docs.py --explain-checks
python3 scripts/validate_docs.py --self-test
```

기대 결과: `python3 scripts/validate_docs.py` 실행 시 `OK`

## 오픈소스 메타데이터

- License: [MIT](LICENSE)
- Changelog: [CHANGELOG.md](CHANGELOG.md)
- Style guide: [STYLEGUIDE.md](STYLEGUIDE.md)
- Contribution guide: [CONTRIBUTING.md](CONTRIBUTING.md)
- Code of Conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- Security policy: [SECURITY.md](SECURITY.md)

## 내부 작업 산출물 안내

- `.sisyphus/`는 개발 중 생성된 계획/증적 파일입니다.
- 최종 사용자 관점에서는 `docs/repo-file-map.md`에 나온 파일부터 보면 됩니다.
