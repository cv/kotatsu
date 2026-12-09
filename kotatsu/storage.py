"""Off-season storage (owner idea 8): everything packs flat inside the top's footprint.

Layer 1: the top. Layer 2: the deck, with whatever fits in its openings. Then as many loose layers as the
rest needs.
Packed greedily on a 3 mm grid (largest part first), then checked exactly.
One sheet thick per layer, inside the top's footprint. Centred plan coordinates (mm).
Run: uv run python -m kotatsu.storage  (writes out/preview/storage.png)
"""
from __future__ import annotations

from shapely.affinity import rotate, scale, translate
from shapely.geometry import box

from . import frame, params, top
from .params import ROOT

GAP = 3.0
TURNS = (0, 90, 180, 270)          # rotations tried for each part (degrees) ...
FLIP = True                        # ... and flipped over too: in storage a part can lie either face up


def _centred(g):
    x0, y0, x1, y1 = g.bounds
    return translate(g, -(x0 + x1) / 2, -(y0 + y1) / 2)


def _pack(items, layers, side, res=3.0, order=None):
    """Greedy raster packing (largest first, lowest-then-leftmost spot) into the given layers.
    layers: {name: [obstacle polygons]}; returns {name: [placed polygons]} (obstacles included)."""
    import numpy as np
    from .nest import _fft_free, _mask
    n = int(side * 2 // res)
    grow = GAP / 2 + 0.75 * res
    occ, out = {}, {}
    for name, obs in layers.items():
        o = np.zeros((n, n), bool)
        for g in obs:
            m = _mask(g, res, grow)
            x0, y0 = g.buffer(grow, quad_segs=8).bounds[:2]
            i0, j0 = int(round((y0 + side) / res)), int(round((x0 + side) / res))
            o[max(i0, 0):i0 + m.shape[0], max(j0, 0):j0 + m.shape[1]] |= m[max(-i0, 0):n - i0, max(-j0, 0):n - j0]
        occ[name], out[name] = o, list(obs)
    for label, g in (order(items) if order else sorted(items, key=lambda it: -it[1].area)):
        done = False
        for name in layers:
            best = None
            for ang, flip in [(a, f) for a in TURNS for f in ((False, True) if FLIP else (False,))]:
                gr = rotate(scale(g, -1, 1, origin=(0, 0)) if flip else g, ang, origin=(0, 0))
                gr = translate(gr, -gr.bounds[0], -gr.bounds[1])
                m = _mask(gr, res, grow)
                free = _fft_free(occ[name], m)
                if free.size == 0 or not free.any():
                    continue
                ii, jj = np.nonzero(free)
                k = np.lexsort((jj, ii))[0]
                cand = (ii[k], jj[k], ang, gr, m)
                if best is None or (cand[0], cand[1]) < (best[0], best[1]):
                    best = cand
            if best is None:
                continue
            i, j, ang, gr, m = best
            gx = gr.buffer(grow, quad_segs=8).bounds
            placed = translate(gr, -side + j * res - gx[0], -side + i * res - gx[1])
            occ[name][i:i + m.shape[0], j:j + m.shape[1]] |= m
            out[name].append(placed)
            done = True
            break
        if not done:                                   # open a new loose layer and put it there
            name = f"layer {len(layers) + 2}"
            layers[name] = []
            occ[name], out[name] = np.zeros((n, n), bool), []
            gr = translate(g, -g.bounds[0], -g.bounds[1])
            m = _mask(gr, res, grow)
            free = _fft_free(occ[name], m)
            if free.size == 0 or not free.any():
                raise ValueError(f"{label} doesn't fit in the top's footprint at all")
            ii, jj = np.nonzero(free)
            k = np.lexsort((jj, ii))[0]
            i, j = ii[k], jj[k]
            gx = gr.buffer(grow, quad_segs=8).bounds
            out[name].append(translate(gr, -side + j * res - gx[0], -side + i * res - gx[1]))
            occ[name][i:i + m.shape[0], j:j + m.shape[1]] |= m
    return out


@params.memo(16)
def _well_pair(p, deck, cheek) -> list | None:
    """Try placing both heater cheeks side by side, ears facing inward, diagonally inside the deck's empty heater
    well. Returns the two placed shapes (centred coords) if they clear the deck and each other by GAP, else None."""
    g = translate(cheek, -cheek.bounds[0], -cheek.bounds[1])
    w, h = g.bounds[2], g.bounds[3]
    # Put the long flat ear edges back-to-back along the diagonal (near y = 0) and the shorter bodies toward the well corners
    a = translate(scale(g, 1, -1, origin=(0, 0)), -w / 2, h + GAP / 2)
    b = translate(g, -w / 2, -h - GAP / 2)
    for ang in (45, 42, 48, 40, 50, 38, 52):
        pa, pb = rotate(a, ang, origin=(0, 0)), rotate(b, ang, origin=(0, 0))
        if pa.distance(pb) >= GAP - 0.1 and pa.distance(deck) >= GAP and pb.distance(deck) >= GAP:
            return [pa, pb]
    return None


def layout(p) -> dict[str, list]:
    """{layer name: placed parts}: the top, the deck with parts in its openings (both heater cheeks nested
    diagonally inside the empty heater well when they fit), then extra layers only if needed (spares included)."""
    parts = {pt.name: pt for pt in frame.parts(p)}
    deck = _centred(parts["deck"].shape)
    side = p.top.length / 2
    obs = [deck]
    skip_cheeks = False
    if "heater cheek" in parts and parts["heater cheek"].qty == 2:
        pair = _well_pair(p, deck, parts["heater cheek"].shape)
        if pair is not None:
            obs += pair
            skip_cheeks = True
    items = []
    for name, pt in parts.items():
        if name == "deck" or (skip_cheeks and name == "heater cheek"):
            continue
        g = translate(pt.shape, -pt.shape.bounds[0], -pt.shape.bounds[1])
        items += [(name, g)] * pt.qty                    # (qty includes the spares)
    packed = _pack(items, {"deck layer": obs}, side)
    return {"top": [_centred(top.build(p).outline)], **packed}


def stack_mm(p) -> float:
    """How tall the stack is: a sheet per layer that has parts in it (thickest stock)."""
    return sum(1 for v in layout(p).values() if v) * p.material.t_max


def check(p) -> list[str]:
    """Problems with the layout: overlaps, or anything outside the top's footprint."""
    L = layout(p)
    out = []
    lim = box(-p.top.length / 2, -p.top.width / 2, p.top.length / 2, p.top.width / 2)
    for name, gs in L.items():
        for i, a in enumerate(gs):
            if not a.within(lim.buffer(0.5)):
                out.append(f"{name} #{i} outside the footprint")
            for j in range(i + 1, len(gs)):
                if a.distance(gs[j]) < GAP - 0.1:
                    out.append(f"{name} #{i} touches #{j}")
    return out


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from . import params
    p = params.load()
    L = {k: v for k, v in layout(p).items() if v}     # (empty layers left out of the picture)
    fig, axs = plt.subplots(1, len(L), figsize=(5 * len(L), 5.4))
    for ax, (name, gs) in zip(axs, L.items()):
        s = p.top.length / 2
        ax.add_patch(plt.Rectangle((-s, -s), 2 * s, 2 * s, fill=False, ls="--", ec="#b5793f"))
        for g in gs:
            x, y = g.exterior.xy; ax.fill(x, y, fc="#ecd9b4", ec="#2b2118", lw=0.6)
            for h in g.interiors:
                x, y = h.xy; ax.fill(x, y, fc="white", ec="#2b2118", lw=0.5)
        ax.set_xlim(-s - 10, s + 10); ax.set_ylim(-s - 10, s + 10); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(name)
    fig.suptitle(f"Off-season storage: {len(L)} flat layers inside the top's {p.top.length:.0f} × {p.top.width:.0f} footprint "
                 f"(a stack about {stack_mm(p):.0f} mm tall)")
    fig.tight_layout()
    out = ROOT / "out" / "preview" / "storage.png"
    fig.savefig(out, dpi=85)
    print(out, check(p))


if __name__ == "__main__":
    main()
