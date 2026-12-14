"""Check dictionary YAML from the repository root with Python 3 and PyYAML."""

import json
from collections import defaultdict
from jsonschema import Draft202012Validator
from pathlib import Path

import yaml
from yaml.constructor import ConstructorError


class DictionaryLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        seen = set()
        for key, _ in node.value:
            if not isinstance(key, yaml.ScalarNode) or key.value in seen:
                raise ConstructorError(
                    "while reading a dictionary", node.start_mark,
                    f"invalid or duplicate key {key.value!r}", key.start_mark,
                )
            seen.add(key.value)
        return super().construct_mapping(node, deep=deep)


SCHEMA = json.loads(Path("dictionary.schema.json").read_text(encoding="utf-8"))
Draft202012Validator.check_schema(SCHEMA)
validator = Draft202012Validator(SCHEMA)


def check(data, path, seen):
    error = next(validator.iter_errors(data), None)
    if error:
        raise ValueError(f"{error.json_path}: {error.message[:300]}")
    for i, entry in enumerate(data["entries"]):
        sensitive = entry.get("case_sensitive", False)
        for term in [entry["surface"], *entry.get("aliases", [])]:
            group = seen[term.casefold()]
            for other, exact, reading, origin, index in group:
                if sensitive and exact and term != other:
                    continue
                if path == origin:
                    raise ValueError(f"entries[{i}] {term!r} overlaps entries[{index}] {other!r}")
                if reading != entry["reading"]:
                    print(f"Conflicting readings for {term!r} in {origin} and {path}")
            group.append((term, sensitive, entry["reading"], path, i))


def paths(root):
    return sorted(p for p in root.rglob("*") if p.suffix.lower() in {".yaml", ".yml"})


if __name__ == "__main__":
    files = paths(Path("dictionaries"))
    if not files:
        raise SystemExit("No dictionary YAML files found")
    seen = defaultdict(list)
    failed = False
    for path in files:
        try:
            if path.is_symlink():
                raise ValueError("symlink not allowed")
            with path.open(encoding="utf-8") as stream:
                data = yaml.load(stream, Loader=DictionaryLoader)
            check(data, path, seen)
            print(f"{path}: {len(data['entries'])} entries")
        except (OSError, ValueError, yaml.YAMLError) as error:
            print(f"{path}: {error}")
            failed = True
    raise SystemExit(int(failed))
