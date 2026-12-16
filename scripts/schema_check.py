"""A small JSON Schema checker (the subset used in schema/*.schema.json), standard library only:
type, required, properties, additionalProperties, items, enum, pattern, minItems, maxItems,
minimum, maximum and local $ref (#/$defs/...)."""
import json, re
from pathlib import Path

SCHEMAS = Path(__file__).resolve().parent.parent / "schema"
TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "number": (int, float), "integer": int}


def check(value, schema, root=None, path="$"):
    root = root or schema
    if "$ref" in schema:
        node = root
        for part in schema["$ref"].lstrip("#/").split("/"):
            node = node[part]
        return check(value, node, root, path)
    errs = []
    t = schema.get("type")
    if t:
        ok = isinstance(value, TYPES[t]) and not (t in ("integer", "number") and isinstance(value, bool))
        if not ok:
            return [f"{path}: expected {t}, got {type(value).__name__}"]
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{path}: {value!r} is not one of {schema['enum']}")
    if isinstance(value, str) and "pattern" in schema and not re.search(schema["pattern"], value):
        errs.append(f"{path}: {value!r} does not match {schema['pattern']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errs.append(f"{path}: {value} is below {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errs.append(f"{path}: {value} is above {schema['maximum']}")
    if isinstance(value, dict):
        for k in schema.get("required", []):
            if k not in value:
                errs.append(f"{path}: missing '{k}'")
        props, extra = schema.get("properties", {}), schema.get("additionalProperties", True)
        for k, v in value.items():
            if k in props:
                errs += check(v, props[k], root, f"{path}.{k}")
            elif extra is False:
                errs.append(f"{path}: unexpected field '{k}'")
            elif isinstance(extra, dict):
                errs += check(v, extra, root, f"{path}.{k}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errs.append(f"{path}: needs at least {schema['minItems']} item(s)")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errs.append(f"{path}: at most {schema['maxItems']} item(s)")
        if "items" in schema:
            for i, v in enumerate(value):
                label = f"{path}[{v['id']}]" if isinstance(v, dict) and "id" in v else f"{path}[{i}]"
                errs += check(v, schema["items"], root, label)
    return errs


def check_file(file, name):
    """Checks a JSON file against schema/<name>.schema.json; returns error strings."""
    if not file.exists():
        return []
    schema = json.loads((SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8"))
    rel = file.relative_to(SCHEMAS.parent) if file.is_relative_to(SCHEMAS.parent) else file
    return [f"{rel}: {e}" for e in check(json.loads(file.read_text(encoding="utf-8")), schema)]
