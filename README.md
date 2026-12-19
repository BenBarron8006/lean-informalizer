# lean-informalizer

Turns long AI-generated Lean 4 proofs into readable, checkable natural-language mathematics.

AI provers now produce Lean proofs that are thousands of lines long (for example, ByteDance Seed-Prover's
IMO 2025 solutions and its Erdős #1051 proof). Lean has checked that they are correct, but no human can read them.
This project translates such a proof into a layered natural-language proof that a mathematician can follow,
where every claim points back to the Lean step it came from, so a reader can check that it is faithful.

## Pipeline

1. **Extract** (`informalizer/stages/extract/`, done): compile the proof with the Lean REPL and record,
   for every lemma, its statement, every tactic with the goal before it, every `have` step, and which other lemmas it uses.
2. **Clean up** (planned): drop unused steps and collapse automation (`simp`, `omega`, `nlinarith`) into routine steps.
3. **Split** (planned): blocks at lemma and `have` boundaries, ordered bottom-up by the lemma dependency graph.
4. **Informalize** (planned): an LLM writes each block from its goal states, then combines the blocks into an outline,
   key lemmas, and details.
5. **Check** (planned): every natural-language claim is linked to a Lean goal or `have`, so it can be checked
   by a person or an automatic judge whose error rate has been measured.

## Repo layout

Each stage is an independent folder under `informalizer/stages/` and stages exchange only JSON files defined in
`schemas/`, so several agents (and several models) can work at once without touching each other's code.
All model calls go through `informalizer/models/`, so any model (Claude, GPT, Gemini, a local model) can run any stage.

- Rules for AI agents: `AGENTS.md` (Claude Code and Gemini CLI read it through `CLAUDE.md` / `GEMINI.md`)
- Open work and who owns it: `TASKS.md`
- Tests (no Lean needed): `pip install -e ".[dev]" && pytest`

## Setup

The Seed-Prover proofs compile under Lean v4.14.0, so they need a Lean project pinned to that version:

```bash
# Lean toolchain manager
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none

# Lean project pinned to Lean / Mathlib v4.14.0
mkdir lean414 && cd lean414
echo 'leanprover/lean4:v4.14.0' > lean-toolchain
cat > lakefile.lean <<'EOF'
import Lake
open Lake DSL
package lean414
require mathlib from git "https://github.com/leanprover-community/mathlib4" @ "v4.14.0"
EOF
lake update && lake exe cache get
cd ..

# Lean REPL at the same version
git clone --depth 1 --branch v4.14.0 https://github.com/leanprover-community/repl.git repl414
cd repl414 && lake build && cd ..
```

Put proof files inside the Lean project (for example `lean414/samples/P5.lean`) and run:

```bash
python -m informalizer.stages.extract.extract_proof_structure \
    --lean-project lean414 \
    --repl-binary repl414/.lake/build/bin/repl \
    --proof-file samples/P5.lean \
    --output out/P5.structure.json
```

On Seed-Prover's IMO 2025 Problem 5 (767 lines) this compiles in about two minutes and finds 14 lemmas,
684 tactics and the lemma dependency graph.

## Test proofs

- [ByteDance-Seed/Seed-Prover](https://github.com/ByteDance-Seed/Seed-Prover) (Apache 2.0): IMO 2025 P1, P3, P4, P5
  (767 to 4,357 lines, with the authors' own natural-language proofs as PDFs for comparison) and Erdős #1051 (2,990 lines).

## License

Apache 2.0
