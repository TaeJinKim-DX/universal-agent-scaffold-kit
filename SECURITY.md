# Security Policy

## Reporting a vulnerability

Do not open public issues for security-sensitive reports.

Instead, report privately through one of these channels:

- GitHub: Security Advisory private report (preferred)
- Organization security mailbox configured for this repository

## What to include

- Affected file(s) and version/tag
- Reproduction steps
- Impact assessment (confidentiality/integrity/availability)
- Suggested mitigation if available

## Scope notes

This repository is docs-first and contains no production service runtime.
Security issues here are typically about:

- Leaking secrets in examples/templates
- Unsafe guidance that could cause insecure generated scaffolds
- Policy bypasses in validation logic
