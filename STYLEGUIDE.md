# Documentation and Comment Style Guide

This guide keeps repository files self-explanatory for new users.

## Markdown files

- Start with a clear H1 title
- Add a one-line purpose near the top
- Use explicit section headings
- Keep technical keys/IDs in English
- Keep requirement language explicit (`MUST`, `MUST NOT`) for contract docs

## Python files

- Include a module docstring describing file purpose
- Add function docstrings for public/entrypoint functions
- Keep docstrings concise and behavior-focused
- Prefer self-explanatory code names over long comments

## JSON files

- JSON does not support comments
- Keep schema and example files discoverable via `docs/repo-file-map.md`
- Use stable key ordering and readable indentation

## File purpose rule

Each user-facing file should explain what it is for without requiring verbal handoff.
