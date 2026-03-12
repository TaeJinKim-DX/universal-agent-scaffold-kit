# Repository File Map

This file explains what each primary file does so users can navigate the repo without verbal handoff.

Project name: `Universal Agent Scaffold Kit`

## Root files

- `README.md`: entrypoint, quickstart, and how to generate a scaffold
- `.gitignore`: prevents generated/cache files from polluting commits
- `UNIVERSAL_AGENT_PRD.md`: framework-agnostic contracts and invariants
- `agent-scaffold-infra-prompt.md`: copy/paste prompt to generate a new runnable scaffold repo
- `LICENSE`: open-source license (MIT)
- `CHANGELOG.md`: release history and notable changes
- `STYLEGUIDE.md`: documentation/comment conventions for self-explanatory files
- `CONTRIBUTING.md`: contribution and PR expectations
- `CODE_OF_CONDUCT.md`: community behavior expectations
- `SECURITY.md`: private vulnerability reporting policy

## Docs

- `docs/universal-agent-interview.md`: Q0-Q12 decision capture guide for customization
- `docs/reference-deployment-k8s-gitops.md`: optional reference deployment profile for Kubernetes + GitOps
- `docs/repo-file-map.md`: this file

## Scripts

- `scripts/validate_docs.py`: compliance gate for universal/reference boundaries and required content
- `scripts/run_interview.py`: interactive interview runner that writes customization outputs

## Spec

- `spec/agent-contract.manifest.schema.json`: schema for contract manifest structure
- `spec/agent-contract.example.json`: example manifest conforming to schema

## CI

- `.github/workflows/validate-docs.yml`: GitHub Actions workflow that runs validator and self-test on push/PR
