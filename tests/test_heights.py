"""The 3-D view's height slider (kotatsu/heights.py)."""
import pytest

from kotatsu import frame, heights, params

P = params.load()


def test_a_taller_frame_moves_everything_overhead_up():
    base, up = heights.clearances(P), heights.clearances(heights.variant(P, 50))
    for k in ("table surface", "top underside", "deck underside", "heater underside"):
        assert up[k] - base[k] == 50, k
    assert frame.layout(heights.variant(P, 50)).H == frame.layout(P).H + 50


def test_the_slider_covers_its_span_in_millimetres():
    o = heights.offsets()
    assert o[0] == -heights.SPAN and o[-1] == heights.SPAN and 0 in o and heights.STEP == 1


@pytest.mark.slow
def test_both_ends_of_the_slider_build_and_far_beyond_is_reported():
    for dz in (-heights.SPAN, heights.SPAN):
        d = heights.export(P, dz)
        assert "error" not in d, (dz, d.get("error"))
        assert not d["frame"]["parts_delta"] or d["frame"]["parts"], "a height file carries the parts that changed"
    low = heights.export(P, -300)
    assert "error" in low and low["error"].startswith("too low")


def test_cache_key_excludes_site_and_fea():
    from kotatsu import cache
    names = {f.name for f in cache.closure(["heights"])}
    assert {"heights.py", "view3d.py", "frame.py", "yagura.py", "scenes.py", "room.py", "compare.py"} <= names
    assert not (names & {"site.py", "fea.py", "fea_view.py", "optimize.py"})


def test_non_design_bugs_are_not_swallowed(monkeypatch):
    import pytest
    from kotatsu import view3d
    monkeypatch.setattr(view3d, "frame_data", lambda q: (_ for _ in ()).throw(KeyError("boom")))
    with pytest.raises(KeyError, match="boom"):
        heights.export(P, 0)


def test_variant_is_deep_copy_and_every_floor_key_is_declared():
    q = heights.variant(P, 20)
    q.room.rug_d = 9999.0
    assert P.room.rug_d != 9999.0, "mutating a variant must not leak into base params"
    moved = set(P.heights.moves_with_floor)
    for sec in ("frame", "yagura"):
        for k in vars(getattr(P, sec)):
            if k.endswith("_top") or k.endswith("_z"):
                assert f"{sec}.{k}" in moved, f"{sec}.{k} looks floor-referenced; add to [heights].moves_with_floor"
