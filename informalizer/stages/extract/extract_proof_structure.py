"""
Step 1 of the pipeline: turn a Lean proof file into structured JSON.

For every lemma/theorem in the file we record:
  - its name, source lines and full statement text
  - every tactic inside it, with the goal Lean was proving right before that tactic
  - every `have` step (an intermediate claim), with its claim text
  - which other lemmas in the same file it uses (so we can informalize bottom-up)

It runs the Lean REPL (https://github.com/leanprover-community/repl) on the file,
so the file must compile in the Lean project you point it at.

Output format: schemas/proof_structure.schema.json

Usage:
  python -m informalizer.stages.extract.extract_proof_structure \
      --lean-project ~/lean414 \
      --repl-binary ~/repl414/.lake/build/bin/repl \
      --proof-file samples/P5.lean \
      --output out/P5.structure.json
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

DECLARATION_START_PATTERN = re.compile(
    r"^(?:private\s+|protected\s+)?(theorem|lemma)\s+([^\s(:{\[]+)"
)
HAVE_STEP_PATTERN = re.compile(r"^\s*(?:have|obtain|suffices)\b")


def run_lean_repl(lean_project_folder, repl_binary_path, proof_file_path):
    """Ask the Lean REPL to compile the file and report every tactic with its goal."""
    repl_request = json.dumps({"path": str(proof_file_path), "allTactics": True})
    finished_process = subprocess.run(
        ["lake", "env", str(repl_binary_path)],
        cwd=lean_project_folder,
        input=repl_request,
        capture_output=True,
        text=True,
    )
    if finished_process.returncode != 0:
        raise RuntimeError("Lean REPL failed:\n" + finished_process.stderr)
    return json.loads(finished_process.stdout)


def find_declarations(source_lines):
    """Find each lemma/theorem and the line range it covers (1-based, inclusive)."""
    declarations = []
    for line_index, line_text in enumerate(source_lines):
        match = DECLARATION_START_PATTERN.match(line_text)
        if match:
            declarations.append(
                {"kind": match.group(1), "name": match.group(2), "start_line": line_index + 1}
            )
    for position, declaration in enumerate(declarations):
        if position + 1 < len(declarations):
            declaration["end_line"] = declarations[position + 1]["start_line"] - 1
        else:
            declaration["end_line"] = len(source_lines)
    return declarations


def statement_text(source_lines, declaration):
    """The declaration's header up to `:= by` (its statement), as written in the file."""
    header_lines = []
    for line_number in range(declaration["start_line"], declaration["end_line"] + 1):
        line_text = source_lines[line_number - 1]
        if ":=" in line_text:
            header_lines.append(line_text.split(":=")[0])
            break
        header_lines.append(line_text)
    return "\n".join(header_lines).strip()


def build_structure(repl_output, source_lines):
    error_messages = [m for m in repl_output.get("messages", []) if m["severity"] == "error"]
    declarations = find_declarations(source_lines)
    all_declaration_names = {d["name"] for d in declarations}

    for declaration in declarations:
        declaration["statement"] = statement_text(source_lines, declaration)
        declaration["tactics"] = []
        declaration["have_steps"] = []
        declaration["uses_lemmas"] = set()
        declaration["lean_warnings"] = []

    # Lean's linters flag dead code ("this tactic is never executed", "'ring' tactic does nothing",
    # "unused variable"). The clean stage uses these, so keep them with the declaration they belong to.
    for message in repl_output.get("messages", []):
        if message["severity"] != "warning":
            continue
        message_line = message["pos"]["line"]
        owning_declaration = next(
            (d for d in declarations if d["start_line"] <= message_line <= d["end_line"]), None
        )
        if owning_declaration is not None:
            owning_declaration["lean_warnings"].append(
                {"line": message_line, "column": message["pos"]["column"], "message": message["data"]}
            )

    for tactic in repl_output.get("tactics", []):
        tactic_line = tactic["pos"]["line"]
        owning_declaration = next(
            (d for d in declarations if d["start_line"] <= tactic_line <= d["end_line"]), None
        )
        if owning_declaration is None:
            continue
        tactic_record = {
            "line": tactic_line,
            "column": tactic["pos"]["column"],
            "tactic": tactic["tactic"],
            "goal_before": tactic["goals"],
        }
        owning_declaration["tactics"].append(tactic_record)
        if HAVE_STEP_PATTERN.match(tactic["tactic"]):
            owning_declaration["have_steps"].append(tactic_record)
        for constant_name in tactic.get("usedConstants", []):
            # Lean reports full names such as IMO2025.P5.round1_main; the file says round1_main.
            short_name = constant_name.split(".")[-1]
            if short_name in all_declaration_names and short_name != owning_declaration["name"]:
                owning_declaration["uses_lemmas"].add(short_name)

    for declaration in declarations:
        declaration["uses_lemmas"] = sorted(declaration["uses_lemmas"])

    return {
        "schema_version": 1,
        "compiled_without_errors": len(error_messages) == 0,
        "errors": error_messages,
        "declaration_count": len(declarations),
        "tactic_count": sum(len(d["tactics"]) for d in declarations),
        "declarations": declarations,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lean-project", required=True, help="Lean project folder the proof compiles in")
    parser.add_argument("--repl-binary", required=True, help="Path to the built Lean REPL binary")
    parser.add_argument("--proof-file", required=True, help="Proof file, relative to the Lean project")
    parser.add_argument("--output", required=True, help="Where to write the structure JSON")
    arguments = parser.parse_args()

    lean_project_folder = Path(arguments.lean_project).expanduser()
    source_lines = (lean_project_folder / arguments.proof_file).read_text().splitlines()
    repl_output = run_lean_repl(lean_project_folder, Path(arguments.repl_binary).expanduser(), arguments.proof_file)
    structure = build_structure(repl_output, source_lines)

    output_path = Path(arguments.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(structure, indent=2, ensure_ascii=False))
    print(
        f"{arguments.proof_file}: compiled_without_errors={structure['compiled_without_errors']}, "
        f"{structure['declaration_count']} declarations, {structure['tactic_count']} tactics -> {output_path}"
    )


if __name__ == "__main__":
    main()
