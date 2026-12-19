# Clean stage (spec)

**Input:** a proof structure file (`schemas/proof_structure.schema.json`), from the extract stage.
**Output:** a cleaned structure file (`schemas/cleaned_structure.schema.json`, to be written in task T2).
**CLI:** `python -m informalizer.stages.clean.clean_proof_structure --input X.structure.json --output X.cleaned.json`

## What it does

AI-generated proofs are full of steps that do nothing or that only matter to Lean. This stage does **not** delete
anything and does **not** rewrite Lean. It copies the input and adds a `label` to every tactic, so later stages can
skip or compress steps while the full record stays available for checking.

Labels:

- `dead`: Lean's linter says the step is useless. Use the declaration's `lean_warnings` whose line and column
  match the tactic, with messages such as "this tactic is never executed" or "'ring' tactic does nothing".
  (On the P5 fixture there are 35 warnings; most are of this kind.)
- `routine`: closes or simplifies a goal by automation, with no idea a reader needs (for example `simp`, `norm_num`,
  `ring`, `linarith`, `nlinarith`, `omega`, `positivity`, `decide`, `field_simp`, `aesop`, `exact?`-style calls).
  Keep the list of tactic names in one clearly named constant so it is easy to edit.
- `key_step`: introduces something a reader needs: a `have` / `obtain` / `suffices` claim, an induction or case
  split, a use of another lemma from the same file, or a choice of witness (`use`, `refine ⟨...⟩`, `exists`).
- `bookkeeping`: everything else (`intro`, `rw` of a hypothesis, `constructor`, `exact h`).

Also add, per declaration, counts of each label, so we can see how much of each lemma is noise.

## Things to decide and document in this README when implementing

- How a tactic that is both automation and inside a `have` is labelled (suggestion: the `have` line is `key_step`,
  the tactics proving it are labelled on their own).
- How `<;>` combinations and nested tactic blocks are handled.
