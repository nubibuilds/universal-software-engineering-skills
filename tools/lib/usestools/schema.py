"""Minimal JSON Schema (draft 2020-12 subset) evaluator for USES registry files.

Supported keywords: type, enum, const, pattern, minLength, maxLength, minimum,
maximum, required, properties, additionalProperties, items, minItems,
uniqueItems, $ref (local '#/$defs/...'), allOf, anyOf, if/then/else.
Unsupported keywords raise an error so schemas cannot silently go unchecked.
"""
from __future__ import annotations

import json
import re

_SUPPORTED = {
    "$schema", "$id", "title", "description", "$defs", "type", "enum", "const", "pattern",
    "minLength", "maxLength", "minimum", "maximum", "required", "properties",
    "additionalProperties", "items", "minItems", "uniqueItems", "$ref", "allOf", "anyOf",
    "if", "then", "else",
}
_TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
}


class SchemaError(Exception):
    pass


def validate(instance, schema: dict) -> list[str]:
    """Return a list of 'path: message' errors (empty when valid)."""
    errors: list[str] = []
    _check(instance, schema, schema, "$", errors)
    return errors


def _resolve(ref: str, root: dict) -> dict:
    if not ref.startswith("#/"):
        raise SchemaError(f"only local $ref is supported: {ref}")
    node = root
    for part in ref[2:].split("/"):
        if not isinstance(node, dict) or part not in node:
            raise SchemaError(f"$ref '{ref}' does not resolve")
        node = node[part]
    return node


def check_schema(s: dict) -> list[str]:
    """Check that a schema is well-formed for this evaluator, independent of any instance.

    Catches what instance validation can miss: invalid regular expressions, dangling
    $ref targets, unknown types, and malformed keyword values in branches no instance reaches.
    Patterns are compiled with Python `re`, which differs from ECMA-262 in rare constructs.
    """
    errors: list[str] = []
    _walk(s, s, "$", errors)
    return errors


def _walk(s, root: dict, path: str, errors: list[str]) -> None:
    if not isinstance(s, dict):
        errors.append(f"{path}: subschema must be an object")
        return
    unknown = set(s) - _SUPPORTED
    if unknown:
        errors.append(f"{path}: unsupported schema keywords {sorted(unknown)}")
    if "type" in s:
        types = s["type"] if isinstance(s["type"], list) else [s["type"]]
        for t in types:
            if t not in _TYPES:
                errors.append(f"{path}.type: unknown type {json.dumps(t)}")
    if "pattern" in s:
        try:
            re.compile(s["pattern"])
        except (re.error, TypeError) as e:
            errors.append(f"{path}.pattern: invalid regular expression: {e}")
    if "$ref" in s:
        try:
            _resolve(s["$ref"], root)
        except SchemaError as e:
            errors.append(f"{path}.$ref: {e}")
    if "required" in s and not (isinstance(s["required"], list) and all(isinstance(k, str) for k in s["required"])):
        errors.append(f"{path}.required: must be a list of strings")
    if "enum" in s and not (isinstance(s["enum"], list) and s["enum"]):
        errors.append(f"{path}.enum: must be a non-empty list")
    for k in ("minLength", "maxLength", "minItems"):
        if k in s and not (isinstance(s[k], int) and not isinstance(s[k], bool) and s[k] >= 0):
            errors.append(f"{path}.{k}: must be a non-negative integer")
    for k in ("minimum", "maximum"):
        if k in s and not (isinstance(s[k], (int, float)) and not isinstance(s[k], bool)):
            errors.append(f"{path}.{k}: must be a number")
    if "uniqueItems" in s and not isinstance(s["uniqueItems"], bool):
        errors.append(f"{path}.uniqueItems: must be a boolean")
    for k in ("properties", "$defs"):
        if k in s:
            if not isinstance(s[k], dict):
                errors.append(f"{path}.{k}: must be an object")
            else:
                for name, sub in s[k].items():
                    _walk(sub, root, f"{path}.{k}.{name}", errors)
    for k in ("items", "if", "then", "else"):
        if k in s:
            _walk(s[k], root, f"{path}.{k}", errors)
    if "additionalProperties" in s and not isinstance(s["additionalProperties"], bool):
        _walk(s["additionalProperties"], root, f"{path}.additionalProperties", errors)
    for k in ("allOf", "anyOf"):
        if k in s:
            if not isinstance(s[k], list) or not s[k]:
                errors.append(f"{path}.{k}: must be a non-empty list")
            else:
                for i, sub in enumerate(s[k]):
                    _walk(sub, root, f"{path}.{k}[{i}]", errors)


def _check(v, s: dict, root: dict, path: str, errors: list[str]) -> None:
    unknown = set(s) - _SUPPORTED
    if unknown:
        raise SchemaError(f"unsupported schema keywords at {path}: {sorted(unknown)}")
    if "$ref" in s:
        _check(v, _resolve(s["$ref"], root), root, path, errors)
    if "type" in s:
        types = s["type"] if isinstance(s["type"], list) else [s["type"]]
        if not any(_TYPES[t](v) for t in types):
            errors.append(f"{path}: expected type {'/'.join(types)}, got {type(v).__name__}")
            return
    if "const" in s and v != s["const"]:
        errors.append(f"{path}: must equal {json.dumps(s['const'])}")
    if "enum" in s and v not in s["enum"]:
        errors.append(f"{path}: {json.dumps(v)} is not one of {s['enum']}")
    if isinstance(v, str):
        if "minLength" in s and len(v) < s["minLength"]:
            errors.append(f"{path}: shorter than {s['minLength']} characters")
        if "maxLength" in s and len(v) > s["maxLength"]:
            errors.append(f"{path}: longer than {s['maxLength']} characters ({len(v)})")
        if "pattern" in s and not re.search(s["pattern"], v):
            errors.append(f"{path}: {json.dumps(v)} does not match pattern {s['pattern']}")
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if "minimum" in s and v < s["minimum"]:
            errors.append(f"{path}: below minimum {s['minimum']}")
        if "maximum" in s and v > s["maximum"]:
            errors.append(f"{path}: above maximum {s['maximum']}")
    if isinstance(v, dict):
        for key in s.get("required", []):
            if key not in v:
                errors.append(f"{path}: missing required property '{key}'")
        props = s.get("properties", {})
        for key, val in v.items():
            if key in props:
                _check(val, props[key], root, f"{path}.{key}", errors)
            elif "additionalProperties" in s:
                ap = s["additionalProperties"]
                if ap is False:
                    errors.append(f"{path}: unexpected property '{key}'")
                elif isinstance(ap, dict):
                    _check(val, ap, root, f"{path}.{key}", errors)
    if isinstance(v, list):
        if "minItems" in s and len(v) < s["minItems"]:
            errors.append(f"{path}: fewer than {s['minItems']} items")
        if s.get("uniqueItems"):
            seen = [json.dumps(x, sort_keys=True) for x in v]
            if len(seen) != len(set(seen)):
                errors.append(f"{path}: items are not unique")
        if "items" in s:
            for i, item in enumerate(v):
                _check(item, s["items"], root, f"{path}[{i}]", errors)
    for sub in s.get("allOf", []):
        _check(v, sub, root, path, errors)
    if "anyOf" in s:
        if not any(not _collect(v, sub, root, path) for sub in s["anyOf"]):
            errors.append(f"{path}: does not match any allowed shape")
    if "if" in s:
        if not _collect(v, s["if"], root, path):
            if "then" in s:
                _check(v, s["then"], root, path, errors)
        elif "else" in s:
            _check(v, s["else"], root, path, errors)


def _collect(v, s, root, path) -> list[str]:
    errs: list[str] = []
    _check(v, s, root, path, errs)
    return errs
