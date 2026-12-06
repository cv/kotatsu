"""Content-based cache keys from each entry point's AST import closure inside kotatsu/.

One invalidation scheme for out/.cache (layouts), out/fea.json, out/heights and out/v1: walk every
relative import (top-level and function-local) reachable from the entry modules, and hash those files,
uv.lock (so library upgrades invalidate), the relevant params.toml sections, and any extra inputs
(such as the v1 git tag rev).
"""
from __future__ import annotations

import ast
import hashlib
import json
import tomllib
from pathlib import Path

from .params import ROOT

PKG = ROOT / "kotatsu"


def _local_imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(), filename=str(path))
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level >= 1:
            if node.module:
                out.add(node.module.split(".")[0])
            else:
                for alias in node.names:
                    out.add(alias.name.split(".")[0])
    return out


def closure(entries: list[str] | tuple[str, ...]) -> list[Path]:
    """Sorted list of kotatsu/*.py files reachable via relative imports from entries."""
    seen: set[str] = set()
    stack = [e.removeprefix("kotatsu.") for e in entries]
    while stack:
        mod = stack.pop()
        if mod in seen:
            continue
        p = PKG / f"{mod}.py"
        if not p.is_file():
            continue
        seen.add(mod)
        stack.extend(_local_imports(p) - seen)
    return sorted(PKG / f"{m}.py" for m in seen)


def key(entries: list[str] | tuple[str, ...], *, ignore_sections: tuple[str, ...] = (),
        extra: tuple[str, ...] = (), length: int = 12) -> str:
    """Short hex digest of code closure + uv.lock + params.toml (minus ignore_sections) + extra strings."""
    h = hashlib.sha256()
    for f in closure(entries):
        h.update(f.name.encode())
        h.update(b"\0")
        h.update(f.read_bytes())
    lock = ROOT / "uv.lock"
    if lock.is_file():
        h.update(b"uv.lock\0")
        h.update(lock.read_bytes())
    with open(ROOT / "params.toml", "rb") as fh:
        raw = {k: v for k, v in tomllib.load(fh).items() if k not in ignore_sections}
    h.update(b"params\0")
    h.update(json.dumps(raw, sort_keys=True).encode())
    for item in extra:
        h.update(b"extra\0")
        h.update(item.encode())
    return h.hexdigest()[:length]
