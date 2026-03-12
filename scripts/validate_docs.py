#!/usr/bin/env python3
"""
Doc/prompt compliance gate (stdlib-only).

This validator ensures that agent scaffold documentation follows the
UNIVERSAL vs REFERENCE separation rule:
- UNIVERSAL sections must be framework-agnostic (no vendor names)
- Vendor-specific content must only appear in REFERENCE sections

Usage:
  python3 scripts/validate_docs.py
  python3 scripts/validate_docs.py --explain-checks
  python3 scripts/validate_docs.py --self-test
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


# Vendor names that must NOT appear in UNIVERSAL sections
VENDOR_NAMES = ["LangGraph", "LangChain", "LiteLLM", "OpenAI", "Anthropic"]

# Domain patterns that indicate leaked domain-specific knowledge
BANNED_DOMAIN_PATTERNS = ["/ask", "/ocr", "/invoice"]


@dataclass(frozen=True)
class CheckInfo:
    """Metadata about each validation check."""
    check_id: str
    description: str


CHECKS: list[CheckInfo] = [
    CheckInfo(
        "DOC01",
        "Require H2 boundaries in PRD/scaffold: '## UNIVERSAL REQUIREMENTS' and '## REFERENCE IMPLEMENTATION'.",
    ),
    CheckInfo(
        "DOC02",
        "Extract UNIVERSAL/REFERENCE sections by H2 heading boundaries.",
    ),
    CheckInfo(
        "PRD01",
        "PRD UNIVERSAL contains required tokens (Core Invariants, Providers/provider, Profiles, Deterministic Verification, LLM_PROVIDER=mock).",
    ),
    CheckInfo(
        "SCAF01",
        "Scaffold UNIVERSAL contains required tokens (Core Invariants, Providers, Profiles, capabilities, LLM_PROVIDER=mock).",
    ),
    CheckInfo(
        "DOC03",
        "Disallow mandatory framework phrasing: vendor/library names (LangGraph/LangChain/LiteLLM, etc.) must not appear in UNIVERSAL sections.",
    ),
    CheckInfo(
        "DOC04",
        "Banned domain leakage patterns do not appear in UNIVERSAL sections.",
    ),
    CheckInfo(
        "SPEC01",
        "Validate spec/agent-contract.example.json against spec/agent-contract.manifest.schema.json (subset: type/properties/required/additionalProperties).",
    ),
    CheckInfo(
        "INTV01",
        "Interview doc exists and includes required headings/tokens.",
    ),
    CheckInfo(
        "INTV02",
        "Interview doc universal portion (before 'REFERENCE MAPPING') contains no vendor/library names.",
    ),
    CheckInfo(
        "INTV03",
        "Interview Output section covers schema required top-level fields.",
    ),
    CheckInfo(
        "INTV04",
        "Interview includes option cards for Q7/Q8/Q10/Q11/Q12 (presence checks for 'Options:' and 'Recommended default:').",
    ),
]


def _print_fail(errors: list[str]) -> None:
    """Print validation failure message with error list."""
    sys.stdout.write("FAIL\n")
    for e in errors:
        sys.stdout.write(f"- {e}\n")


def _print_ok() -> None:
    """Print validation success message."""
    sys.stdout.write("OK\n")


def _repo_root() -> Path:
    """Get repository root directory (parent of scripts/)."""
    # scripts/validate_docs.py -> repo root
    return Path(__file__).resolve().parents[1]


def _read_text(path: Path) -> tuple[str | None, list[str]]:
    """Read file contents or return error if file missing/unreadable."""
    try:
        return path.read_text(encoding="utf-8"), []
    except FileNotFoundError:
        return None, [f"missing file: {path.as_posix()}"]
    except OSError as ex:
        return None, [f"unable to read file: {path.as_posix()} ({ex.__class__.__name__}: {ex})"]


def _extract_h2_section(text: str, title: str) -> str | None:
    """Extract section between '## {title}' heading and next H2."""

    m = re.search(r"(?m)^##\s+" + re.escape(title) + r"\s*$", text)
    if not m:
        return None

    start = m.start()
    rest = text[m.end() :]
    m2 = re.search(r"(?m)^##\s+", rest)
    end = m.end() + (m2.start() if m2 else len(rest))
    return text[start:end]


def _extract_between(text: str, start_pat: str, end_pat: str) -> str | None:
    """Extract substring between two regex patterns."""

    ms = re.search(start_pat, text)
    if not ms:
        return None
    start = ms.end()
    rest = text[start:]
    me = re.search(end_pat, rest)
    end = start + (me.start() if me else len(rest))
    return text[start:end]


def _extract_question_block(text: str, q: str) -> str | None:
    """Extract a question block (e.g., 'Q7.') from interview doc."""

    start_pat = rf"(?m)^(###\s+)?{re.escape(q)}"
    end_pat = r"(?m)^(?:###\s+Q\d+\b|##\s+)"
    return _extract_between(text, start_pat, end_pat)


def check_interview_doc(interview_path: Path, schema_path: Path) -> list[str]:
    """Validate interview document structure and content."""
    errors: list[str] = []
    text, errs = _read_text(interview_path)
    errors += errs
    if text is None:
        return errors

    required_tokens = [
        "Output",
        "Interview Questions",
        "Recommendation",
        "Guardrails",
        "Interview UX Requirements",
        "Q0. Project archetype",
        "REFERENCE MAPPING",
    ]
    errors += _require_all(interview_path.as_posix(), "DOC", text, required_tokens)

    universal = text.split("REFERENCE MAPPING")[0].lower()
    for name in ["langgraph", "langchain", "litellm", "openai", "anthropic"]:
        if name in universal:
            errors.append(
                f"{interview_path.as_posix()}: vendor/library name appears before REFERENCE MAPPING: {name}"
            )

    schema_text, errs = _read_text(schema_path)
    errors += errs
    if schema_text is not None:
        try:
            schema = json.loads(schema_text)
        except json.JSONDecodeError as ex:
            errors.append(f"invalid JSON in schema file: {schema_path.as_posix()} ({ex})")
            schema = None
        if isinstance(schema, dict):
            required = schema.get("required")
            required_fields = [x for x in required if isinstance(x, str)] if isinstance(required, list) else []
            output_section = _extract_h2_section(text, "Output") or ""
            for f in required_fields:
                if not re.search(r"\b" + re.escape(f) + r"\b", output_section):
                    errors.append(
                        f"{interview_path.as_posix()} Output: missing coverage for schema required field: {f}"
                    )

    for q in ["Q7.", "Q8.", "Q10.", "Q11.", "Q12."]:
        block = _extract_question_block(text, q)
        if not block:
            errors.append(f"{interview_path.as_posix()}: missing question block: {q}")
            continue
        if "Options:" not in block:
            errors.append(f"{interview_path.as_posix()} {q}: missing 'Options:'")
        if "Recommended default:" not in block:
            errors.append(f"{interview_path.as_posix()} {q}: missing 'Recommended default:'")

    return errors


def _extract_required_sections(doc_label: str, doc_text: str) -> tuple[str | None, str | None, list[str]]:
    """Extract UNIVERSAL and REFERENCE sections by H2 boundaries."""
    errors: list[str] = []

    universal = _extract_h2_section(doc_text, "UNIVERSAL REQUIREMENTS")
    reference = _extract_h2_section(doc_text, "REFERENCE IMPLEMENTATION")

    if universal is None:
        errors.append(f"{doc_label}: missing required heading '## UNIVERSAL REQUIREMENTS'")
    if reference is None:
        errors.append(f"{doc_label}: missing required heading '## REFERENCE IMPLEMENTATION'")

    return universal, reference, errors


def _require_all(doc_label: str, section_label: str, text: str, needles: Iterable[str]) -> list[str]:
    """Check that all required tokens are present in text."""
    errors: list[str] = []
    for n in needles:
        if n not in text:
            errors.append(f"{doc_label} {section_label}: missing required content: {n}")
    return errors


def _require_any(
    doc_label: str, section_label: str, text: str, options: Iterable[str], name: str
) -> list[str]:
    """Check that at least one of the options is present in text."""
    for opt in options:
        if opt in text:
            return []
    opts = "/".join(options)
    return [f"{doc_label} {section_label}: missing required content: {name} ({opts})"]


def check_required_content_prd(universal_text: str) -> list[str]:
    """Validate PRD UNIVERSAL section has required tokens."""
    errors: list[str] = []
    errors += _require_all(
        "UNIVERSAL_AGENT_PRD.md",
        "UNIVERSAL",
        universal_text,
        ["Core Invariants", "Profiles", "Deterministic Verification", "LLM_PROVIDER=mock"],
    )
    errors += _require_any(
        "UNIVERSAL_AGENT_PRD.md",
        "UNIVERSAL",
        universal_text,
        ["Providers", "provider"],
        "Providers/provider",
    )
    return errors


def check_required_content_scaffold(universal_text: str) -> list[str]:
    """Validate scaffold UNIVERSAL section has required tokens."""
    return _require_all(
        "agent-scaffold-infra-prompt.md",
        "UNIVERSAL",
        universal_text,
        ["Core Invariants", "Providers", "Profiles", "capabilities", "LLM_PROVIDER=mock"],
    )


def check_vendor_names_not_in_universal(doc_label: str, universal_text: str) -> list[str]:
    """Ensure no vendor/library names appear in UNIVERSAL section."""
    errors: list[str] = []
    lower = universal_text.lower()
    for name in VENDOR_NAMES:
        if name.lower() in lower:
            errors.append(
                f"{doc_label} UNIVERSAL: vendor/library name appears outside REFERENCE sections: {name}"
            )
    return errors


def check_banned_domain_patterns(doc_label: str, universal_text: str) -> list[str]:
    """Ensure no domain-specific patterns leak into UNIVERSAL section."""
    errors: list[str] = []
    for pat in BANNED_DOMAIN_PATTERNS:
        if pat in universal_text:
            errors.append(f"{doc_label} UNIVERSAL: banned domain leakage pattern found: {pat}")
    return errors


def _schema_type_name(value: Any) -> str:
    """Get JSON schema type name for a Python value."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, str):
        return "string"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    return type(value).__name__


def _type_matches(schema_type: str, value: Any) -> bool:
    """Check if Python value matches JSON schema type."""
    if schema_type == "object":
        return isinstance(value, dict)
    if schema_type == "string":
        return isinstance(value, str)
    if schema_type == "boolean":
        return isinstance(value, bool)
    if schema_type == "array":
        return isinstance(value, list)
    return False


def validate_schema_subset(instance: Any, schema: Any, path: str = "$") -> list[str]:
    """Validate instance against a minimal JSON Schema subset.

    Supported keywords: type, properties, required, additionalProperties
    Supported types: object, string, boolean, array
    """

    if not isinstance(schema, dict):
        return [f"schema error at {path}: schema node is not an object"]

    errors: list[str] = []

    schema_type = schema.get("type")
    if isinstance(schema_type, str):
        if schema_type not in {"object", "string", "boolean", "array"}:
            return [f"schema error at {path}: unsupported type: {schema_type}"]
        if not _type_matches(schema_type, instance):
            errors.append(
                f"type mismatch at {path}: expected {schema_type}, got {_schema_type_name(instance)}"
            )
            return errors

    properties = schema.get("properties")
    required = schema.get("required")
    additional = schema.get("additionalProperties")

    is_object_schema = (
        schema_type == "object"
        or properties is not None
        or required is not None
        or additional is not None
    )

    if not is_object_schema:
        return errors

    if not isinstance(instance, dict):
        errors.append(f"type mismatch at {path}: expected object, got {_schema_type_name(instance)}")
        return errors

    if isinstance(required, list):
        for k in required:
            if isinstance(k, str) and k not in instance:
                errors.append(f"missing required key at {path}: {k}")

    props: dict[str, Any] = properties if isinstance(properties, dict) else {}
    allow_additional = True
    if isinstance(additional, bool):
        allow_additional = additional

    for k, v in instance.items():
        if k in props:
            errors.extend(validate_schema_subset(v, props[k], f"{path}.{k}"))
        else:
            if not allow_additional:
                errors.append(f"unexpected key at {path}: {k}")

    return errors
def check_manifest_example_valid(schema_path: Path, example_path: Path) -> list[str]:
    """Validate manifest example JSON against schema."""
    errors: list[str] = []

    schema_text, read_errs = _read_text(schema_path)
    errors += read_errs
    example_text, read_errs = _read_text(example_path)
    errors += read_errs

    if errors:
        return errors

    try:
        schema = json.loads(schema_text or "")
    except json.JSONDecodeError as ex:
        return [f"invalid JSON in schema file: {schema_path.as_posix()} ({ex})"]

    try:
        example = json.loads(example_text or "")
    except json.JSONDecodeError as ex:
        return [f"invalid JSON in example file: {example_path.as_posix()} ({ex})"]

    val_errors = validate_schema_subset(example, schema, path="$")
    return [f"manifest example does not validate: {e}" for e in val_errors]


def run_repo_checks() -> list[str]:
    """Run all repository validation checks (main entry point)."""
    root = _repo_root()
    prd_path = root / "UNIVERSAL_AGENT_PRD.md"
    scaffold_path = root / "agent-scaffold-infra-prompt.md"
    schema_path = root / "spec" / "agent-contract.manifest.schema.json"
    example_path = root / "spec" / "agent-contract.example.json"
    interview_path = root / "docs" / "universal-agent-interview.md"

    errors: list[str] = []

    prd_text, errs = _read_text(prd_path)
    errors += errs
    scaffold_text, errs = _read_text(scaffold_path)
    errors += errs

    if prd_text is not None:
        prd_universal, prd_reference, errs = _extract_required_sections(prd_path.name, prd_text)
        errors += errs
        if prd_universal is not None:
            errors += check_required_content_prd(prd_universal)
            errors += check_vendor_names_not_in_universal(prd_path.name, prd_universal)
            errors += check_banned_domain_patterns(prd_path.name, prd_universal)

    if scaffold_text is not None:
        scaffold_universal, scaffold_reference, errs = _extract_required_sections(
            scaffold_path.name, scaffold_text
        )
        errors += errs
        if scaffold_universal is not None:
            errors += check_required_content_scaffold(scaffold_universal)
            errors += check_vendor_names_not_in_universal(scaffold_path.name, scaffold_universal)
            errors += check_banned_domain_patterns(scaffold_path.name, scaffold_universal)

    errors += check_manifest_example_valid(schema_path, example_path)

    errors += check_interview_doc(interview_path, schema_path)

    return errors


def run_self_test() -> list[str]:
    """Run internal self-tests to verify validator logic."""
    errors: list[str] = []

    # Negative case 1: missing UNIVERSAL heading should fail.
    doc_missing_universal = "# Title\n\n## REFERENCE IMPLEMENTATION\n\ntext\n"
    u, r, errs = _extract_required_sections("synthetic.md", doc_missing_universal)
    if not errs:
        errors.append("self-test: expected missing UNIVERSAL heading to be detected")
    if u is not None or r is None:
        errors.append("self-test: section extraction did not behave as expected for missing UNIVERSAL")

    # Negative case 2: vendor name in UNIVERSAL should fail.
    doc_vendor_in_universal = (
        "## UNIVERSAL REQUIREMENTS\n\nThis mentions LangGraph in UNIVERSAL.\n\n"
        "## REFERENCE IMPLEMENTATION\n\nAllowed: LangGraph here.\n"
    )
    u, r, errs = _extract_required_sections("synthetic.md", doc_vendor_in_universal)
    if errs or u is None:
        errors.append("self-test: failed to extract UNIVERSAL/REFERENCE from synthetic vendor doc")
    else:
        v_errs = check_vendor_names_not_in_universal("synthetic.md", u)
        if not v_errs:
            errors.append("self-test: expected vendor leakage in UNIVERSAL to be detected")

    return errors


def main(argv: list[str]) -> int:
    """Main CLI entry point."""
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--explain-checks", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.explain_checks:
        for c in CHECKS:
            sys.stdout.write(f"{c.check_id} - {c.description}\n")
        return 0

    if args.self_test:
        errs = run_self_test()
        if errs:
            _print_fail(errs)
            return 1
        _print_ok()
        return 0

    errs = run_repo_checks()
    if errs:
        _print_fail(errs)
        return 1
    _print_ok()
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except SystemExit:
        raise
    except Exception as ex:
        _print_fail([f"internal error: {ex.__class__.__name__}: {ex}"])
        raise SystemExit(1)
