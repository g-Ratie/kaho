"""Compare the PR merge tree with its first parent (the base branch)."""

import html
import json
import os
import subprocess
from pathlib import Path

import yaml

from validate import paths


def snapshot(files):
    result = {}
    for path, source in files:
        for entry in yaml.safe_load(source)["entries"]:
            key = (str(path), entry["surface"])
            result[key] = json.dumps(
                {k: v for k, v in entry.items() if k != "surface"},
                ensure_ascii=False, sort_keys=True,
            )
    return result


def conflicts(rows):
    groups = {}
    found = set()
    for (path, surface), raw in rows.items():
        entry = json.loads(raw)
        exact = entry.get("case_sensitive", False)
        for term in [surface, *entry.get("aliases", [])]:
            group = groups.setdefault(term.casefold(), [])
            for other, sensitive, origin, reading in group:
                if origin != path and reading != entry["reading"] and (term == other or not (exact and sensitive)):
                    found.add((term.casefold(), tuple(sorted([(path, entry["reading"]), (origin, reading)]))))
            group.append((term, exact, path, entry["reading"]))
    return found


def report(old, new):
    added = new.keys() - old.keys()
    removed = old.keys() - new.keys()
    edited = {k for k in old.keys() & new.keys() if old[k] != new[k]}
    lines = [f"## 辞書の差分（追加 {len(added)} / 修正 {len(edited)} / 削除 {len(removed)}）"]
    for term, pair in sorted(conflicts(new) - conflicts(old)):
        print(f"::warning::New dictionary conflict for {term!r}: {pair!r}")
    if len(removed) >= 10:
        print("::warning::10 or more dictionary entries removed")
        lines.append("削除が10件以上あります。ファイル移動や表記変更も確認してください。")
    keys = sorted(added | removed | edited)
    if keys:
        lines.extend(["", "| 辞書 | 表記 | 変更前 | 変更後 |", "|---|---|---|---|"])
    for key in keys[:100]:
        fields = [*key, old.get(key, "—"), new.get(key, "—")]
        cells = [html.escape(s[:300]).replace("|", "&#124;").replace(chr(96), "&#96;")
                 for s in fields]
        lines.append("| " + " | ".join(cells) + " |")
    if len(keys) > 100:
        lines.append("\n先頭100件を表示しています。")
    return "\n".join(lines)


def git(*args):
    return subprocess.check_output(["git", *args]).decode("utf-8")


if __name__ == "__main__":
    names = git("ls-tree", "-rz", "--name-only", "HEAD^1", "--", "dictionaries").split("\0")
    old = snapshot((name, git("show", "HEAD^1:" + name)) for name in names
                   if name.lower().endswith((".yaml", ".yml")))
    new = snapshot((p, p.read_text(encoding="utf-8")) for p in paths(Path("dictionaries")))
    Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text(report(old, new), encoding="utf-8")
