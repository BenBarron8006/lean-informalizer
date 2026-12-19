"""The extract stage's committed fixture must match its schema (no Lean needed)."""

import json
from pathlib import Path

import jsonschema

REPO_ROOT = Path(__file__).resolve().parent.parent


def load_json(relative_path):
    return json.loads((REPO_ROOT / relative_path).read_text())


def test_p5_fixture_matches_proof_structure_schema():
    schema = load_json("schemas/proof_structure.schema.json")
    p5_structure = load_json("tests/fixtures/IMO2025_P5.structure.json")
    jsonschema.validate(p5_structure, schema)


def test_p5_fixture_has_expected_counts():
    p5_structure = load_json("tests/fixtures/IMO2025_P5.structure.json")
    assert p5_structure["compiled_without_errors"]
    assert p5_structure["declaration_count"] == 14
    assert p5_structure["tactic_count"] == 684


def test_main_theorem_uses_its_lemmas():
    p5_structure = load_json("tests/fixtures/IMO2025_P5.structure.json")
    declarations_by_name = {d["name"]: d for d in p5_structure["declarations"]}
    assert declarations_by_name["imo2025_p5_draw_b"]["uses_lemmas"] == ["imo2025_p5_draw1_main"]
