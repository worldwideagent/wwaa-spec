#!/usr/bin/env python3
"""Validate suite JSON Schema 2020-12 files and examples using Python stdlib only."""

import json
import re
import sys
from pathlib import Path

SUITE_DIR = Path(__file__).resolve().parent.parent


def resolve_ref(root_schema, ref):
    if not ref.startswith("#/"):
        raise ValueError(f"Only local JSON Pointer $ref supported, got: {ref}")
    node = root_schema
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        node = node[part]
    return node


def check_type(val, expected_type):
    if isinstance(expected_type, list):
        return any(check_type(val, t) for t in expected_type)
    if expected_type == "null":
        return val is None
    if expected_type == "boolean":
        return isinstance(val, bool)
    if expected_type == "integer":
        return isinstance(val, int) and not isinstance(val, bool)
    if expected_type == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if expected_type == "string":
        return isinstance(val, str)
    if expected_type == "array":
        return isinstance(val, list)
    if expected_type == "object":
        return isinstance(val, dict)
    raise ValueError(f"Unknown JSON Schema type: {expected_type}")


def equal_strict(a, b):
    if isinstance(a, bool) != isinstance(b, bool):
        return False
    return a == b


def validate(instance, schema, root_schema=None, path="$"):
    if root_schema is None:
        root_schema = schema
    errors = []

    if "$ref" in schema:
        target = resolve_ref(root_schema, schema["$ref"])
        errors.extend(validate(instance, target, root_schema, path))

    if "type" in schema:
        if not check_type(instance, schema["type"]):
            errors.append(f"{path}: expected type {schema['type']}, got {type(instance).__name__}")
            return errors

    if "const" in schema:
        if not equal_strict(instance, schema["const"]):
            errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")

    if "enum" in schema:
        if not any(equal_strict(instance, opt) for opt in schema["enum"]):
            errors.append(f"{path}: value {instance!r} not in enum {schema['enum']!r}")

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: string length {len(instance)} < minLength {schema['minLength']}")
        if "pattern" in schema and re.search(schema["pattern"], instance) is None:
            errors.append(f"{path}: string {instance!r} does not match pattern {schema['pattern']!r}")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: value {instance} < minimum {schema['minimum']}")

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: array length {len(instance)} < minItems {schema['minItems']}")
        if "items" in schema:
            for idx, item in enumerate(instance):
                errors.extend(validate(item, schema["items"], root_schema, f"{path}[{idx}]"))

    if isinstance(instance, dict):
        if "required" in schema:
            for req in schema["required"]:
                if req not in instance:
                    errors.append(f"{path}: missing required member {req!r}")
        props = schema.get("properties", {})
        for k, v in instance.items():
            if k in props:
                errors.extend(validate(v, props[k], root_schema, f"{path}.{k}"))
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}: unexpected member {k!r}")

    return errors


def check_file(schema_path, instance_path):
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    instance = json.loads(instance_path.read_text(encoding="utf-8"))
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        return [f"{schema_path.name}: missing JSON Schema 2020-12 $schema declaration"]
    return validate(instance, schema)


def main():
    pairs = [
        (SUITE_DIR / "independence-declaration.schema.json",
         SUITE_DIR / "examples" / "independence-declaration.example.json"),
        (SUITE_DIR / "implementation-capabilities.schema.json",
         SUITE_DIR / "examples" / "implementation-capabilities.example.json"),
        (SUITE_DIR / "examination-result.schema.json",
         SUITE_DIR / "examples" / "examination-result.example.json"),
    ]
    failed = False
    for schema_path, example_path in pairs:
        errs = check_file(schema_path, example_path)
        if errs:
            failed = True
            print(f"FAIL {example_path.name} against {schema_path.name}:")
            for e in errs:
                print(f"  - {e}")
        else:
            print(f"OK   {example_path.name} matches {schema_path.name}")

    # Negative sanity check on the checker itself: missing required key, invalid enum, and missing tool_digest must fail.
    ind_schema = json.loads((SUITE_DIR / "independence-declaration.schema.json").read_text(encoding="utf-8"))
    bad_ind = json.loads((SUITE_DIR / "examples" / "independence-declaration.example.json").read_text(encoding="utf-8"))
    bad_ind["dimensions"]["source"]["status"] = "invalid_status"
    del bad_ind["limits"]
    neg_errs = validate(bad_ind, ind_schema)
    res_schema = json.loads((SUITE_DIR / "examination-result.schema.json").read_text(encoding="utf-8"))
    bad_res = json.loads((SUITE_DIR / "examples" / "examination-result.example.json").read_text(encoding="utf-8"))
    del bad_res["examiner"]["tool_digest"]
    res_errs = validate(bad_res, res_schema)
    bad_res2 = json.loads((SUITE_DIR / "examples" / "examination-result.example.json").read_text(encoding="utf-8"))
    bad_res2["examiner"]["tool_digest"] = "not-a-digest"
    res_errs2 = validate(bad_res2, res_schema)
    if len(neg_errs) < 2 or not res_errs or not res_errs2:
        failed = True
        print("FAIL checker negative self-test did not catch planted schema errors")
    else:
        print(f"OK   checker negative self-test caught {len(neg_errs) + len(res_errs) + len(res_errs2)} planted schema errors")

    # Optional extra file passed on CLI: check_schemas.py <schema.json> <instance.json>
    if len(sys.argv) == 3:
        errs = check_file(Path(sys.argv[1]), Path(sys.argv[2]))
        if errs:
            failed = True
            print(f"FAIL {sys.argv[2]} against {sys.argv[1]}:")
            for e in errs:
                print(f"  - {e}")
        else:
            print(f"OK   {sys.argv[2]} matches {sys.argv[1]}")

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
