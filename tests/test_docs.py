"""Guard against documentation drift: check headline figures in README.md, PLAN.md and docs/ against the live code."""
import re

import pytest

from kotatsu import comfort, frame, heights, loads, params, price, stiffness, storage
from kotatsu.params import ROOT


def _extract(file: str, pattern: str) -> float:
    text = (ROOT / file).read_text()
    m = re.search(pattern, text)
    assert m, f"{file}: pattern not found: {pattern}"
    return float(m.group(1))


def test_current_design_figures_match_code(P):
    L = frame.layout(P)
    c = heights.clearances(P)
    cs = comfort.summary(P)
    sw = stiffness.summary(P)
    tw = stiffness.twist(P)
    da = loads.deck_arms(P)
    pe = price.estimate(P)
    rho = P.material.density_kg_m3 * P.material.t_nominal / 1e9
    kg = sum(g.area * rho * q for _, g, q in price.parts(P))
    n_parts = sum(q for _, _, q in price.parts(P))
    st = storage.layout(P)
    st_layers = sum(1 for v in st.values() if v)
    st_mm = storage.stack_mm(P)

    checks = [
        # PLAN.md — current specification & measurements
        ("PLAN.md", r"\| Clear height under the heater \| 286 mm \| \*\*(\d+) mm\*\*", c["heater underside"], 0.5),
        ("PLAN.md", r"\| Parts, weight, cutting \| [^|]+ \| \*\*(\d+),", n_parts, 0),
        ("PLAN.md", r"\| Parts, weight, cutting \| [^|]+ \| \*\*\d+, ([\d.]+) kg", kg, 0.1),
        ("PLAN.md", r"\| Parts, weight, cutting \| [^|]+ \| \*\*\d+, [\d.]+ kg, ([\d.]+) m\*\*", pe["cut_m"], 0.1),
        ("PLAN.md", r"\| Height \| \*\*([\d.]+) cm\*\*", c["table surface"] / 10, 0.05),
        ("PLAN.md", r"Leg plates \(4, 199 × (\d+) mm\)", L.H, 0.5),
        ("PLAN.md", r"\| Table surface [^|]+ \| (\d+) mm", c["table surface"], 0.5),
        ("PLAN.md", r"\| Clear height at mid-side \(deck underside\) \| (\d+) mm", c["deck underside"], 0.5),
        ("PLAN.md", r"\| Clear height under the heater \| (\d+) mm \(v1", c["heater underside"], 0.5),
        ("PLAN.md", r"reach under top / room under deck \| (\d+) mm", cs["reach"], 0.6),
        ("PLAN.md", r"reach under top / room under deck \| \d+ mm / \+([\d.]+) mm", c["cross-legged knees under the deck"], 0.1),
        ("PLAN.md", r"room above thighs / feet under heater \| \+(\d+) mm", c["legs out on the zaisu, thighs"], 0.5),
        ("PLAN.md", r"room above thighs / feet under heater \| \+\d+ mm / \+(\d+) mm", c["legs out, feet under the heater"], 0.5),
        ("PLAN.md", r"Room between the legs at knee height / legs forward [^|]+ \| (\d+) /", cs["shin_w"], 0.6),
        ("PLAN.md", r"Room between the legs at knee height / legs forward [^|]+ \| \d+ / (\d+) mm", c["room between the legs"], 0.6),
        ("PLAN.md", r"\| ([\d.]+) mm at 50 N", sw["x"]["sway_mm"]["50"], 0.02),
        ("PLAN.md", r"at 50 N, ([\d.]+) at 100 N", sw["x"]["sway_mm"]["100"], 0.02),
        ("PLAN.md", r"at 100 N, ([\d.]+) at 200 N", sw["x"]["sway_mm"]["200"], 0.02),
        ("PLAN.md", r"\| ([\d.]+) mm; crosspiece joints open at ~(\d+) N", tw["corner_mm"], 0.06),
        ("PLAN.md", r"crosspiece joints open at ~(\d+) N", tw["opens_at_corner_N"], 2),
        ("PLAN.md", r"lifts the loose top's far side \| (\d+) N /", cs["tip_edge_n"], 10),
        ("PLAN.md", r"lifts the loose top's far side \| \d+ N / (\d+) N", cs["top_lift_edge_n"], 5),
        ("PLAN.md", r"Lumped arm cantilever check [^:]+: ([\d.]+) MPa", da["stress_MPa"], 0.1),
        ("PLAN.md", r"Lumped arm cantilever check [^:]+: [\d.]+ MPa, ([\d.]+) %", da["use_of_strength_%"], 0.2),
        ("PLAN.md", r"stresses the legs to ([\d.]+) MPa", sw["stress"]["leg_MPa"], 0.1),
        ("PLAN.md", r"a stack \*\*(\d+) mm\*\* tall", st_mm, 0.6),
        # README.md — Home, Version 2 & Make your own
        ("README.md", r"\| Clear height under the heater \| 286 mm \| (\d+) mm \|", c["heater underside"], 0.5),
        ("README.md", r"\| Weight \| [^|]+ \| ([\d.]+) kg \|", kg, 0.1),
        ("README.md", r"\| Height \| ([\d.]+) cm with the quilt", c["table surface"] / 10, 0.05),
        ("README.md", r"predicts the current \$310\.80 quote at \$([\d.]+)", pe["subtotal"], 0.05),
        ("README.md", r"about \*\*(\d+) mm\*\* high", st_mm, 0.6),
        # docs/fea.md — lumped models next to FEA
        ("docs/fea.md", r"cantilever arm: ([\d.]+) MPa", da["stress_MPa"], 0.1),
        ("docs/fea.md", r"spring model: ([\d.]+) MPa", sw["stress"]["leg_MPa"], 0.1),
        ("docs/fea.md", r"spring model: [\d.]+ MPa, ([\d.]+) mm sway", sw["x"]["sway_mm"]["200"], 0.02),
        # docs/quote.md — price model prediction
        ("docs/quote.md", r"my price model said \+\$[\d.]+ and \$([\d.]+) in all", pe["subtotal"], 0.05),
        # docs/futon.md — heater clearance
        ("docs/futon.md", r"\((\d+) mm heater underside", c["heater underside"], 0.5),
    ]
    assert st_layers == 3 and "three layers" in (ROOT / "PLAN.md").read_text() and "three layers" in (ROOT / "README.md").read_text()
    for file, pat, expect, tol in checks:
        got = _extract(file, pat)
        assert got == pytest.approx(expect, abs=tol), f"{file}: {pat!r} got {got}, code says {expect}"


def test_no_broken_relative_doc_links():
    """Every relative .md link in PLAN.md and docs/*.md resolves to a file that exists."""
    files = [ROOT / "PLAN.md", *sorted((ROOT / "docs").glob("*.md"))]
    for f in files:
        text = f.read_text()
        for target in re.findall(r"\]\(([^)#]+\.md)(?:#[^)]*)?\)", text):
            if target.startswith(("http://", "https://")):
                continue
            assert (ROOT / target).is_file() or (f.parent / target).is_file(), f"{f.name}: broken link {target}"
