"""Shared session-scoped fixtures so test collection does no heavy work and tests reuse scenes/room3d."""
import pytest
from shapely.affinity import translate
from shapely.geometry import box

from kotatsu import compare, frame, params, room, scenes, sleeper, yagura


@pytest.fixture(scope="session")
def P():
    return params.tables(params.load())[0]


@pytest.fixture(scope="session")
def L(P):
    return frame.layout(P)


@pytest.fixture(scope="session")
def PARTS(P):
    return frame.parts(P)


@pytest.fixture(scope="session")
def SC(P):
    if P.room.seats != "set":
        pytest.skip("the scenes use the seating set")
    return scenes.scenes(P)


@pytest.fixture(scope="session")
def SLEEPER(P):
    if P.room.seats != "set":
        pytest.skip("the napper lies on the seating set's shikibuton")
    return sleeper.pose(P)


@pytest.fixture(scope="session")
def ROOM3D(P, SC):
    return room.room3d(P, sc_data=SC)


@pytest.fixture(scope="session")
def V1_CMP(P):
    d = compare.data(P)
    if d is None:
        pytest.skip("no v1-ordered tag in this checkout")
    return d


@pytest.fixture(scope="session")
def SCENE_SOLIDS(P, L):
    (hx, hy, hz), (hcx, hcy, hcz) = frame.heater_box(P)
    heater = box(hcx - L.cx - hx / 2, hcy - L.cy - hy / 2, hcx - L.cx + hx / 2, hcy - L.cy + hy / 2)
    deck = translate(yagura.deck(P), -L.cx, -L.cy)
    return heater, hcz - hz / 2, deck
