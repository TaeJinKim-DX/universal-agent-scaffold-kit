# Contributing Guide

This repository is a docs-first kit for generating framework-agnostic agent scaffolds.

## What to change here

- Update contracts and invariant language in `UNIVERSAL_AGENT_PRD.md`
- Update scaffold generation instructions in `agent-scaffold-infra-prompt.md`
- Update interview decision capture in `docs/universal-agent-interview.md`
- Keep compliance checks aligned in `scripts/validate_docs.py`

## Before opening a pull request

Run both commands locally:

```bash
python3 scripts/validate_docs.py
python3 scripts/validate_docs.py --self-test
```

Expected result: both commands print `OK`.

## Pull request expectations

- Keep `## UNIVERSAL REQUIREMENTS` framework-agnostic
- Put vendor-specific defaults only in `## REFERENCE IMPLEMENTATION`
- Keep examples domain-neutral in universal sections
- Explain why the change is needed, not only what changed

## Commit style

- Use short, imperative commit subjects
- Keep changes scoped (docs/spec/validator in one logical unit)
