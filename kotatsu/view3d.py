"""3-D view export glue: polygon rings, frame parts with placements/assembly moves, and table summary.

Separated from kotatsu/site.py so compare.py and heights.py can export frame geometry without pulling in
the website builder or creating import cycles.
"""
from __future__ import annotations

from shapely.geometry import Polygon

from . import assembly, comfort, frame, nest, stiffness, top


def rings(poly: Polygon, nd: int = 2) -> dict:
    r = lambda cs: [[round(x, nd), round(y, nd)] for x, y in list(cs)[:-1]]
    return {"ext": r(poly.exterior.coords), "holes": [r(h.coords) for h in poly.interiors]}


def _cut_len(polys) -> float:
    return sum(p.exterior.length + sum(h.length for h in p.interiors) for p in polys)


def frame_data(p) -> dict:
    """Frame parts (flat shapes) + their 3-D placements, for the Frame and 3-D tabs."""
    L = frame.layout(p)
    t, kg_m3 = p.material.t_nominal, p.material.density_kg_m3
    plist, placed = [], []
    for pt in frame.parts(p):
        g = pt.shape
        x0, y0, x1, y1 = g.bounds
        plist.append({"name": pt.name, "kind": pt.kind, "qty": pt.qty, "spares": pt.spares, "grain": pt.grain,
                      "shape": rings(g), "bounds": [x0, y0, x1, y1],
                      "size": [round(x1 - x0, 1), round(y1 - y0, 1)],
                      "kg": round(g.area / 1e6 * t / 1000 * kg_m3, 2),
                      "cut_m": round((g.exterior.length + sum(h.length for h in g.interiors)) / 1000, 2)})
        for k, pl in enumerate(pt.placements):
            ox, oy, oz = pl.origin
            sm = -1 if pl.mirror_u else 1
            if pl.axis == "x":
                c = (ox + sm * (x0 + x1) / 2, oy + t / 2, oz + (y0 + y1) / 2)
            elif pl.axis == "y":
                c = (ox + t / 2, oy + sm * (x0 + x1) / 2, oz + (y0 + y1) / 2)
            elif pl.axis == "m":                         # a full matrix (the diagonal legs)
                M, (u, v, w) = pl.matrix, ((x0 + x1) / 2, (y0 + y1) / 2, t / 2)
                c = tuple(M[4 * i] * u + M[4 * i + 1] * v + M[4 * i + 2] * w + M[4 * i + 3] for i in range(3))
            else:
                c = ((x0 + x1) / 2, (y0 + y1) / 2, oz)
            placed.append({"part": pt.name, "kind": pt.kind, "axis": pl.axis, "origin": [ox, oy, oz],
                           "mirror": pl.mirror_u, "moves": assembly.part_moves(p, pt, pl, c, k),
                           **({"matrix": [round(x, 5) for x in pl.matrix]} if pl.matrix else {})})
    size, centre = frame.heater_box(p)
    total_kg = sum(x["kg"] * x["qty"] for x in plist)
    return {"thickness": t, "height": L.H, "futon_gap": p.room.futon_gap, "parts": plist, "placed": placed,
            "heater": {"size": list(size), "center": list(centre)}, "total_kg": round(total_kg, 1),
            "assembly": assembly.extras(p)}


def table_summary(tp, fd: dict, plan) -> dict:
    """Side-by-side numbers for the Overview comparison."""
    t, rho = tp.material.t_nominal, tp.material.density_kg_m3
    tb = top.build(tp)
    top_kg = tb.outline.area / 1e6 * t / 1000 * rho
    parts = frame.parts(tp)
    cut = _cut_len([tb.outline]) + sum(_cut_len([pt.shape]) * pt.qty for pt in parts)
    (sx, sy, sz), (_, _, hz) = frame.heater_box(tp)
    k = comfort.summary(tp)
    return {
        "pieces": 1 + sum(pt.qty for pt in parts),
        "wedges": sum(pt.qty for pt in parts if pt.kind == "wedge"),
        "frame_kg": fd["total_kg"], "total_kg": round(fd["total_kg"] + top_kg, 1),
        "cut_m": round(cut / 1000, 1),
        "side_clear": k["side_clear"], "knee_reach": k["reach"], "shin_w": k["shin_w"],
        "heater_clear": round(hz - sz / 2), "tip_n": k["tip_n"], "tip_edge_n": k["tip_edge_n"],
        "top_lift_n": k["top_lift_n"], "top_lift_edge_n": k["top_lift_edge_n"],
        "tip_inset": k["tip_inset"],
        "wobble": stiffness.summary(tp),
        "min": {**({"tip_n": k["tip_min_n"]} if k["tip_min_n"] > 0 else {}),
                "knee_reach": k["reach_min"], "side_clear": tp.comfort.knee_h + tp.comfort.knee_margin},
        "sheets": [nest.sheet_name((s.w, s.h)) for s in plan.sheets] if plan else [],
        "plywood_m2": round(nest.material_m2(plan), 2) if plan else None,
        "util": round(plan.utilisation, 3) if plan else None,
    }
