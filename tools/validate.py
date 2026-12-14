"""Check dictionary YAML from the repository root with Python 3 and PyYAML."""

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


def validate(path):
    with path.open(encoding="utf-8") as stream:
        data = yaml.load(stream, Loader=DictionaryLoader)
    entries = data.get("entries") if isinstance(data, dict) else None
    if not isinstance(entries, list) or not entries:
        raise ValueError("expected a non-empty entries list")
    for index, entry in enumerate(entries):
        for field in ("surface", "reading"):
            value = entry.get(field) if isinstance(entry, dict) else None
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"entries[{index}].{field} must be a non-empty string")
        if "case_sensitive" in entry and not isinstance(entry["case_sensitive"], bool):
            raise ValueError(f"entries[{index}].case_sensitive must be a boolean")
        if "aliases" in entry:
            aliases = entry["aliases"]
            if not isinstance(aliases, list) or any(
                not isinstance(alias, str) or not alias.strip() for alias in aliases
            ):
                raise ValueError(f"entries[{index}].aliases must be a list of non-empty strings")
    print(f"{path}: {len(entries)} entries")


if __name__ == "__main__":
    paths = sorted(p for p in Path("dictionaries").rglob("*")
                   if p.suffix.lower() in {".yaml", ".yml"})
    if not paths:
        raise SystemExit("No dictionary YAML files found")
    failed = False
    for path in paths:
        try:
            validate(path)
        except (OSError, ValueError, yaml.YAMLError) as error:
            print(f"{path}: {error}")
            failed = True
    raise SystemExit(int(failed))
