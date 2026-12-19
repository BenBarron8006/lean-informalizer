# Rules for every AI agent working in this repo

This file is the single source of rules for Codex, Claude Code, Gemini CLI, Cursor and any other agent.
`CLAUDE.md` and `GEMINI.md` only point here. Do not copy rules into them.

## What this project is

A pipeline that turns long AI-generated Lean 4 proofs into readable natural-language proofs in which every
claim points back to the Lean step it came from. See README.md for the pipeline.

## Architecture: independent stages joined by file contracts

```
Lean file -> extract -> clean -> split -> informalize -> check
```

- Each stage lives in its own folder: `informalizer/stages/<stage>/`.
- Stages talk to each other **only through JSON files** whose formats are defined in `schemas/`.
- **A stage never imports code from another stage.** Shared helpers go in `informalizer/common/`
  (create it only when two stages really need the same code).
- Each stage has a CLI entry point (`python -m informalizer.stages.<stage>.<module>`) that reads one JSON file
  and writes one JSON file.
- Each stage folder has a `README.md` that states its input schema, output schema and what it does.
  That README is the stage's spec. Read it before working on the stage.
- Model calls go **only** through `informalizer/models/` (see its README). No stage imports a vendor SDK
  (anthropic, openai, google, etc.) directly. This keeps every stage model-agnostic.
- Prompts are plain text files in `prompts/`, never strings buried in code, so any model can be tried with
  the same prompt.

## How to work without overlapping other agents

1. Pick one open task in `TASKS.md`. Put your agent and model name in its **Claimed by** field and commit
   that change first, on its own, so other agents see the claim.
2. Work on a branch named `task/<task-id>-<short-name>` (for example `task/T2-clean-stage`).
3. Only edit the files your task lists under **Files**. If you need to change something outside them
   (especially anything in `schemas/`), stop and add a new task to `TASKS.md` instead of editing it.
4. Schema changes are their own task. A schema change must bump `schema_version`, update every stage README
   that mentions the schema, and regenerate the affected fixtures.
5. When done: tests pass, the stage README matches the code, mark the task done in `TASKS.md`, open a pull request.

## Code style

- Python 3.11+. The owner is a math student who is still learning Python: write obvious code with long,
  descriptive names (no one-letter variables except loop indices like `i`), short functions, comments that say
  why, and no dense one-liners.
- Standard library first. Add a dependency only if it saves real work, and add it to `pyproject.toml`.
- No secrets in the repo. API keys come from environment variables only.

## Tests

- `pytest` from the repo root. Tests must run **without Lean installed**: use the fixtures in `tests/fixtures/`.
- Every stage gets tests that read a fixture, run the stage, and validate the output against its schema.
- `tests/fixtures/IMO2025_P5.structure.json` is real extract-stage output for Seed-Prover's IMO 2025 Problem 5
  (767 lines, 14 lemmas, 684 tactics). Use it as the main test input.

## Lean

- Only the extract stage runs Lean. Setup is in README.md.
- The Seed-Prover test proofs need Lean / Mathlib v4.14.0 (folder `lean414/`, REPL in `repl414/`, both ignored by git).
