# Reference Deployment: Kubernetes + GitOps

> File purpose: Optional reference deployment overlay for teams using Kubernetes + GitLab CI + ArgoCD.

REFERENCE IMPLEMENTATION

이 문서는 조직(운영) 표준을 반영한 참고(reference) 배포 가이드다. `## UNIVERSAL REQUIREMENTS`와 무관하며, 본 문서에 적힌 내용은 언제나 대체 가능하다.

## Scope

- Deployment target: `deployment_target=k8s_gitops`인 경우에만 적용하는 레퍼런스 아티팩트
- Core runtime은 항상 범용 계약(contracts/invariants)을 유지한다.

## Build (Podman)

- Container build는 Podman을 기본으로 사용한다.
- 이미지는 가능하면 멀티스테이지로 작게 유지하고, 실행환경과 빌드환경을 분리한다.

## CI/CD (GitLab)

- GitLab pipelines에서 필수 스테이지
  - lint/typecheck (해당 언어/스택)
  - unit tests
  - `python3 scripts/validate_docs.py` (docs/spec 게이트)
  - image build (Podman)
  - image publish (registry)

## Delivery (ArgoCD)

- GitOps를 기본으로 하며, ArgoCD가 표준 싱크(sync) 주체다.
- 배포 상태는 manifests를 통해 검증 가능하게 유지한다.

## Ingress

- 기본 Ingress는 Cilium Ingress를 사용한다.
- 스트리밍 용도가 필요하면 Nginx edge를 추가로 둔다. (optional)

## Storage (Selectable connectors)

레퍼런스 스캐폴드에서는 store/provider를 교체 가능하게 유지하며, 다음 연결자를 레퍼런스로 기대한다:

- MinIO (object)
- PostgreSQL
- MongoDB
- Redis

판단/선택은 `store.mode` (또는 동등한 config 키)로 결정하고, 무조건 필수로 하지 않는다.

## Observability

- Metrics: Prometheus scrape가 가능한 endpoint를 제공한다. (e.g. `/metrics`는 reference에서만)
- Logs: Loki와 호환되는 structured logs(JSON)를 권장한다.
- Dashboards: Grafana dashboard placeholder를 제공할 수 있다. (reference-only)

## Reference Artifacts (when deployment_target=k8s_gitops)

아래 항목은 템플릿(reference placeholders)이며, 실제 운영에 맞게 값/리소스를 채워 넣어야 한다.

- `deploy/k8s/`: K8s manifests (Deployment/Service/ConfigMap/Secret placeholders)
- `infra/gitlab/`: GitLab CI templates/snippets
- `infra/argocd/`: ArgoCD Application manifests / app-of-apps pattern placeholders
