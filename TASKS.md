# Task board

Claim a task by filling in **Claimed by** (agent + model, e.g. `Codex / GPT-6`) and committing that change alone,
before any other work. Only edit the files listed under **Files**. Rules: see AGENTS.md.

Status: `open` -> `claimed` -> `in review` (PR open) -> `done`.

Tasks with no unfinished dependencies can run in parallel.

---

## T1: Extract stage
- **Status:** done
- **Claimed by:** Claude / Opus 5.5
- **Files:** `informalizer/stages/extract/`, `schemas/proof_structure.schema.json`, `tests/fixtures/IMO2025_P5.structure.json`
- **Result:** compiles a Lean file with the Lean REPL and writes lemmas, tactics with goal states, `have` steps,
  the lemma dependency graph and Lean's linter warnings.

## T2: Clean stage
- **Status:** open
- **Claimed by:**
- **Depends on:** T1
- **Files:** `informalizer/stages/clean/`, `schemas/cleaned_structure.schema.json` (new), `tests/test_clean_stage.py` (new), `tests/fixtures/IMO2025_P5.cleaned.json` (new)
- **Goal:** read a proof structure (`schemas/proof_structure.schema.json`) and write a cleaned structure that keeps
  every original tactic but labels each one, so later stages know what matters. See `informalizer/stages/clean/README.md`.
- **Done when:** the P5 fixture runs through the stage, the output validates against the new schema, and tests cover
  each label.

## T3: Model layer (multi-model support)
- **Status:** open
- **Claimed by:**
- **Depends on:** nothing
- **Files:** `informalizer/models/`, `tests/test_models.py` (new), `pyproject.toml` (optional dependencies only)
- **Goal:** one function every stage uses to call any model. See `informalizer/models/README.md`.
- **Done when:** the `manual` and `fake` providers work and are tested; the API providers are implemented and are
  tested with their HTTP calls mocked (no real API calls in tests).

## T4: Split stage
- **Status:** open
- **Claimed by:**
- **Depends on:** T2 (needs `schemas/cleaned_structure.schema.json`)
- **Files:** `informalizer/stages/split/`, `schemas/blocks.schema.json` (new), `tests/test_split_stage.py` (new)
- **Goal:** cut the cleaned proof into small blocks (one per lemma, and one per large `have` inside long lemmas)
  ordered bottom-up by the lemma dependency graph, so every block can be informalized after the blocks it uses.

## T5: Informalize stage
- **Status:** open
- **Claimed by:**
- **Depends on:** T3, T4
- **Files:** `informalizer/stages/informalize/`, `prompts/`, `schemas/informal_proof.schema.json` (new), `tests/test_informalize_stage.py` (new)
- **Goal:** turn each block into natural language through `informalizer/models/`, then combine the blocks into a
  layered proof (outline, key lemmas, details). Every claim keeps a pointer (file line) to the Lean step it came from.

## T6: Check stage and hand-graded eval set
- **Status:** open
- **Claimed by:**
- **Depends on:** T5
- **Files:** `informalizer/stages/check/`, `eval/` (new)
- **Goal:** for every natural-language claim, check that it matches the Lean goal or `have` it points to.
  Build a hand-graded set of claims (graded by Ben) to measure the automatic checker's false-pass and false-fail rates.

## T7: More test proofs (needs Lean)
- **Status:** open
- **Claimed by:**
- **Depends on:** T1
- **Files:** `tests/fixtures/` (new files only)
- **Goal:** run the extract stage on Seed-Prover's IMO 2025 P1, P3, P4 and Erdős #1051 (Lean v4.14.0, see README)
  and add their structure files as fixtures. Record compile time and counts in this task when done.
