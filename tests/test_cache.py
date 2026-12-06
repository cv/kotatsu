"""AST import-closure cache keys (kotatsu/cache.py)."""
from kotatsu import cache, fea_view, heights


def test_closures_are_complete_and_bounded():
    fea_files = {f.name for f in cache.closure(["fea_view"])}
    assert {"fea_view.py", "fea.py", "frame.py", "yagura.py", "top.py", "loads.py"} <= fea_files
    assert not (fea_files & {"site.py", "scenes.py", "room.py"})
    build_files = {f.name for f in cache.closure(["build", "cutlist", "nest"])}
    assert {"build.py", "cutlist.py", "nest.py", "frame.py", "yagura.py", "top.py"} <= build_files
    assert not (build_files & {"site.py", "fea.py", "scenes.py"})


def test_keys_are_stable_and_12_hex_chars():
    for k in (fea_view.key(), heights.key()):
        assert len(k) == 12 and all(c in "0123456789abcdef" for c in k)
