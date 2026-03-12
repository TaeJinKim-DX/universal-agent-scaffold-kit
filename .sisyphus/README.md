# .sisyphus

이 디렉터리는 이 프로젝트(Universal Agent Scaffold Kit)를 만들면서 생성된 내부 작업 산출물이다.

중요:
- `.sisyphus/`는 에이전트를 "생성"하거나 "실행"하는 데 필수는 아니다.
- 하지만 팀 내부에서 "무슨 의도로 무엇을 했는지"(계획/결정/검증 증적)를 그대로 재현하기 위해 포함한다.

포함되는 것(예시):
- `plans/`: 작업 계획서(무엇을 어떤 순서로 했는지)
- `notepads/`: 진행 중 메모/이슈/학습 기록
- `evidence/`: 검증 결과(validator 출력 등) 스냅샷
- `boulder.json`: 작업 자동화/세션 관련 메타 파일

사용자(레포 소비자) 관점의 필수 진입점:
- `README.md`
- `scripts/run_interview.py`
- `agent-scaffold-infra-prompt.md`
- `docs/universal-agent-interview.md`
- `scripts/validate_docs.py`
