# Extract stage

**Input:** a Lean 4 file that compiles in a Lean project, plus a built Lean REPL.
**Output:** a proof structure file (`schemas/proof_structure.schema.json`).
**CLI:** `python -m informalizer.stages.extract.extract_proof_structure --lean-project lean414 --repl-binary repl414/.lake/build/bin/repl --proof-file samples/P5.lean --output out/P5.structure.json`

Runs the Lean REPL with `allTactics`, then records for every `theorem`/`lemma`: its statement, every tactic with
the goal before it, its `have`/`obtain`/`suffices` steps, the other lemmas in the file it uses, and Lean's linter
warnings. This is the only stage that needs Lean installed.
