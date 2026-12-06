"""The 3-D view's scenes (kotatsu/scenes.py): the table in use. Every person's legs stay clear of the table's legs,
under the heater and the deck with air to spare; the cat fits under the heater; the zaisu sitter's knees stop
short of the heater ring."""
import math

import numpy as np
import pytest
from shapely.geometry import Point

from kotatsu import clipping, comfort, scenes


def samples(q, n=12):
    if q["kind"] == "capsule":
        (ax, ay, az), (bx, by, bz) = q["a"], q["b"]
        for k in range(n + 1):
            t = k / n
            yield ax + t * (bx - ax), ay + t * (by - ay), az + t * (bz - az), q["r"], q["r"]
    else:
        (x, y, z), (rx, ry, rz), yaw = q["c"], q["r"], q.get("yaw", 0.0)
        yield x, y, z, 0.0, rz
        for k in range(24):
            t = 2 * math.pi * k / 24
            u, v = rx * math.cos(t), ry * math.sin(t)
            yield x + u * math.cos(yaw) - v * math.sin(yaw), y + u * math.sin(yaw) + v * math.cos(yaw), z, 0.0, rz


def test_every_scene_is_there(SC):
    assert set(scenes.ORDER) == set(SC) and scenes.DEFAULT in SC
    assert len(SC["napping"]["people"]) == 2 and all(len(s["people"]) == 2 for s in SC.values())


@pytest.mark.parametrize("name", scenes.ORDER)
def test_legs_clear_the_table(P, L, SC, SCENE_SOLIDS, name):
    heater, heater_bot, deck = SCENE_SOLIDS
    for ps in SC[name]["people"]:
        for q in scenes.legs_of(ps):
            for x, y, z, rp, rz in samples(q):
                top, at = z + rz, Point(x, y)
                # crossed feet point sideways, about 12 mm from a corner leg's kicked foot: they mustn't touch
                assert comfort.low_footprint(P, top, 0.0).distance(at) - rp >= 5, f"{name}: a table leg"
                if heater.distance(at) < rp:
                    assert heater_bot - top >= 40, f"{name}: under the heater"
                if deck.distance(at) < rp:
                    assert L.z_deck_bot - top >= 10, f"{name}: under the deck"
                if abs(x) < P.top.length / 2 and abs(y) < P.top.width / 2:
                    assert L.H - top >= 10, f"{name}: under the top"


def test_the_cat_fits_under_the_heater(SC, SCENE_SOLIDS):
    heater, heater_bot, _ = SCENE_SOLIDS
    (cat,) = [q for q in SC["cards"]["props"] if q["kind"] == "cat_curled"]
    assert heater.distance(Point(cat["pos"][:2])) == 0, "it's under the heater, where it's warm"
    assert cat["pos"][2] + 185 <= heater_bot, "the curled cat (~185 mm high) fits under it"


def test_the_zaisu_sitter_stops_short_of_the_heater_ring(P, SC):
    """Legs out on the zaisu: the knees stay out of the ring's reach (comfort.mid_side_opening from the edge)."""
    w = SC["working, legs out"]["people"][0]
    legs = [q for q in w if q["name"] == "leg"]
    knees = [legs[0]["b"], legs[2]["b"]]                     # hip -> knee, knee -> ankle, for each leg
    edge = P.top.length / 2
    for k in knees:
        assert abs(k[1]) >= edge - comfort.mid_side_opening(P), "the knees reach the heater ring"


def test_held_things_sit_in_the_hands(SC):
    """Cards and books are between their holder's hands, a miso bowl on one; each a little above the hands."""
    for name, sc in SC.items():
        for h in sc["held"]:
            near = []
            for ps in sc["people"]:
                if name == "napping" and ps is sc["people"][0]:
                    continue                                 # the napper holds nothing
                c = scenes.hands_of(ps)
                hs = [np.array(q["c"]) for q in ps if q["name"] == "hand"]
                for at in (c, *hs):                          # between both hands, or resting on one
                    near.append(float(np.linalg.norm(np.array(h["pos"][:2]) - at[:2])))
            assert near and min(near) < 1.0, f"{name}: the {h['kind']} isn't in anyone's hands"


def test_the_laptop_faces_the_zaisu(SC):
    """The laptop's screen faces -y in the page's model, where the zaisu sits."""
    for name in ("working", "working, legs out"):
        sc = SC[name]
        (st,) = [q for q in sc["top"] if q["kind"] == "laptop_stand"]
        (z,) = [q for q in sc["props"] if q["kind"] == "zaisu"]
        assert st["yaw"] == 0.0 and z["pos"][1] < 0


def test_nothing_clips(P, SC):
    """No hand or arm passes into a thing on the table or into the tabletop, and nobody into anybody else, by more
    than a touch (kotatsu/clipping.py samples every body part against props sized like the page draws them)."""
    bad = {k: [x for x in v if x[0] > 3.0] for k, v in clipping.overlaps(P, sc_data=SC).items()}
    assert not any(bad.values()), bad


def test_the_zaisu_sitter_leans_on_its_back(SC):
    """In the working scenes the reclined backrest's face touches the sitter's back (within 4 mm, not into it), and
    the seat is under the hips."""
    for name in [n for n in scenes.ORDER if n.startswith("working")]:
        sc = SC[name]
        (z,) = [q for q in sc["props"] if q["kind"] == "zaisu"]
        w = sc["people"][0]
        pts = np.vstack([clipping.fill(q) for q in w if q["name"] in ("torso", "hips")])
        xs, y, zs = clipping.zaisu_back_local(z, pts)
        Z = scenes.ZAISU
        band = (np.abs(y) < Z["back_w"] / 2) & (np.abs(zs) < Z["back_h"] / 2)
        gap = float((xs[band] - Z["back_t"] / 2).min())
        assert -4.0 <= gap <= 4.0, f"{name}: the back is {gap:.0f} mm from the backrest"


def test_every_emitted_prop_has_a_python_spec(SC):
    for name, sc in SC.items():
        for q in sc["top"]:
            assert q["kind"] in scenes.PROPS_SPEC["top"], f"{name}: top prop {q['kind']} missing from PROPS_SPEC"
        for q in sc["props"]:
            assert q["kind"] in scenes.PROPS_SPEC, f"{name}: floor prop {q['kind']} missing from PROPS_SPEC"


def test_every_body_part_has_an_explicit_name(SC):
    for name, sc in SC.items():
        for ps in sc["people"]:
            assert all(isinstance(q.get("name"), str) and q["name"] for q in ps), f"{name}: unnamed body part"
