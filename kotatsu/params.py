"""Load params.toml into a plain nested dict with attribute access."""
from __future__ import annotations

from collections import OrderedDict
from functools import wraps
import tomllib
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent


def _ns(d):
    if isinstance(d, list):
        return [_ns(v) for v in d]
    if isinstance(d, dict):
        return SimpleNamespace(**{k: _ns(v) for k, v in d.items()})
    return d


def load(path: Path | str = ROOT / "params.toml") -> SimpleNamespace:
    with open(path, "rb") as f:
        return _ns(tomllib.load(f))


def _clone(ns):
    if isinstance(ns, SimpleNamespace):
        return SimpleNamespace(**{k: _clone(v) for k, v in vars(ns).items()})
    if isinstance(ns, list):
        return [_clone(v) for v in ns]
    return ns


def replace(p: SimpleNamespace, overrides: dict) -> SimpleNamespace:
    """Deep copy of p with dotted-key overrides (e.g. {"frame.height": 400.0, "material.t_nominal": 14.1})."""
    q = _clone(p)
    for dotted, val in overrides.items():
        parts = dotted.split(".")
        obj = q
        for seg in parts[:-1]:
            obj = getattr(obj, seg)
        setattr(obj, parts[-1], _clone(val))
    return q


def freeze(x):
    """Turn a params SimpleNamespace tree into a hashable nested tuple, for content-keyed memoization."""
    if isinstance(x, SimpleNamespace):
        return tuple((k, freeze(v)) for k, v in vars(x).items())
    if isinstance(x, list):
        return tuple(freeze(v) for v in x)
    if isinstance(x, dict):
        return tuple(sorted((k, freeze(v)) for k, v in x.items()))
    return x


def memo(maxsize: int = 256):
    """Memoize fn(p, *args) by the content of p (a params namespace) and its remaining hashable arguments."""
    def deco(fn):
        cache: OrderedDict = OrderedDict()

        @wraps(fn)
        def wrapper(p, *args):
            k = (freeze(p), args)
            if k in cache:
                cache.move_to_end(k)
                return cache[k]
            v = fn(p, *args)
            cache[k] = v
            if len(cache) > maxsize:
                cache.popitem(last=False)
            return v

        wrapper.cache_clear = cache.clear
        return wrapper
    return deco
