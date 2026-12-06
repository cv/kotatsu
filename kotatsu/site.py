"""Build the static project site into out/site/.

    uv run python -m kotatsu.site            # build once
    uv run python -m kotatsu.site --dev      # build, serve on :8765, rebuild on change

The page (web/) is plain HTML/JS with no build step and no npm; pinned jsdelivr libraries (three, lil-gui,
marked) load via an import map. This module exports out/site/data.json (geometry, stats, parameters, test
results, docs, and README.md's story split into tabs at <!-- page: id Title --> markers, stripping
<!-- github-only --> blocks) and tags local .js/.css URLs with ?v=<hash> for the CDN.
  - 2-D pan/zoom: web/viewer2d.js.
  - 3-D assembly slider: kotatsu/assembly.py computes steps/paths; JS interpolates.
  - 3-D textures & scenes: web/textures.js, web/ambiance.js; kotatsu/scenes.py + sleeper.py + room.py
    pose people/props and drape the quilt; JS only draws.
"""
from __future__ import annotations

import argparse
import sys
import datetime as dt
import functools
import http.server
import json
import hashlib
import re
import shutil
import subprocess
import threading
import time
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path

from shapely.geometry import Polygon

from . import assembly, build as cutbuild, comfort, cutlist, frame, nest, params, room, stiffness, top, compare, heights
from .params import ROOT

WEB = ROOT / "web"
OUT = ROOT / "out" / "site"
DOCS = ["PLAN.md", "docs/quote.md", "docs/heater.md", "docs/futon.md", "docs/research.md", "docs/fea.md", "AGENTS.md"]
# out/fea.json and out/heights/index.json too: `make fea` and `make heights` rewrite them, and the site copies them at
# build time (a stale copy misplaces the heat maps, or flags the height slider as stale)
WATCH = ["params.toml", "kotatsu", "web", "docs", "PLAN.md", "AGENTS.md", "README.md", "out/fea.json", "out/heights/index.json"]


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


def tables_data(p) -> list[dict]:
    out = []
    best = cutbuild.cached_layouts(p).get(1, {}).get("best mix")
    for tp in params.tables(p):
        tb = top.build(tp)
        fd = frame_data(tp)
        out.append({"name": tp.table_name, "label": tp.table_label,
                    "top": {"length": tp.top.length, "width": tp.top.width, "boards": [rings(b) for b in tb.boards]},
                    "frame": fd, "summary": table_summary(tp, fd, best), "room3d": room.room3d(tp),
                    "clear": heights.clearances(tp), "clips": heights.clips(tp),
                    **({"compare": cmp} if not out and (cmp := compare.data(tp)) else {})})   # v1 next to it (the first table only)
    return out


def sheets_data(p) -> dict:
    group = {c.name: c.group for c in cutlist.cut_list_all(p)}
    out = {}
    for k, opts in cutbuild.cached_layouts(p).items():
        out[str(k)] = {}
        for name, n in sorted(opts.items(), key=lambda kv: nest.material_m2(kv[1])):
            out[str(k)][name] = {
                "margin": n.margin, "gap": round(n.gap, 2), "count": len(n.sheets),
                "util": round(n.utilisation, 3), "material_m2": round(nest.material_m2(n), 2),
                "sizes": [nest.sheet_name((s.w, s.h)) for s in n.sheets],
                "sheets": [{"w": sh.w, "h": sh.h, "parts": [
                    {"name": pl.name, "group": group[pl.name], "angle": pl.angle, "shape": rings(pl.shape)}
                    for pl in sh.placed]} for sh in n.sheets],
            }
    return out


def git_rev() -> str:
    try:
        r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True)
        d = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True)
        return r.stdout.strip() + ("+dirty" if d.stdout.strip() else "")
    except OSError:
        return "?"


def run_tests() -> dict:
    r = subprocess.run(["uv", "run", "pytest", "-q", "-n", "auto", "--tb=line", "-p", "no:cacheprovider"],
                       cwd=ROOT, capture_output=True, text=True)
    lines = [l for l in r.stdout.strip().splitlines() if l.strip()]
    return {"ok": r.returncode == 0, "summary": lines[-1] if lines else "", "failures":
            [l for l in lines if "Error" in l or "FAILED" in l][:20]}


def read_junit(path: Path) -> dict:
    """Read a pytest --junitxml report into the same {ok, summary, failures} dict as run_tests()."""
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.findall("testsuite"))
    tests = sum(int(x.attrib.get("tests", 0)) for x in suites)
    fails = sum(int(x.attrib.get("failures", 0)) + int(x.attrib.get("errors", 0)) for x in suites)
    skipped = sum(int(x.attrib.get("skipped", 0)) for x in suites)
    passed = tests - fails - skipped
    sec = sum(float(x.attrib.get("time", 0.0)) for x in suites)
    bad = []
    for tc in root.iter("testcase"):
        el = tc.find("failure")
        if el is None:
            el = tc.find("error")
        if el is not None:
            bad.append(f"FAILED {tc.attrib.get('classname', '')}::{tc.attrib.get('name', '')}: {el.attrib.get('message', '')}"[:180])
    parts = [f"{passed} passed"]
    if fails:
        parts.insert(0, f"{fails} failed")
    if skipped:
        parts.append(f"{skipped} skipped")
    return {"ok": fails == 0, "summary": f"{', '.join(parts)} in {sec:.2f}s", "failures": bad[:20]}


_PAGE = re.compile(r"^<!-- page: ([a-z0-9-]+)(?: (.+?))? -->[ \t]*$", re.M)
_GITHUB_ONLY = re.compile(r"<!-- github-only -->.*?<!-- /github-only -->", re.S)


def story(text: str | None = None) -> list[dict]:
    """The README's story (between the <!-- story --> markers), split into the site's story pages.

    `<!-- page: id Title -->` starts (or, without a title, goes back to) a page; a page can collect
    several stretches of the README, kept in README order. `<!-- github-only -->` blocks are dropped
    (e.g. a link to the site itself), and image paths point at the site's img/ folder.
    Returns [{"id", "title", "md"}] in order of each page's first marker."""
    if text is None:
        text = (ROOT / "README.md").read_text()
    a, b = text.find("<!-- story -->"), text.find("<!-- /story -->")
    if a < 0 or b < 0:
        return []
    body = _GITHUB_ONLY.sub("", text[a + len("<!-- story -->"):b]).replace("](docs/img/", "](img/")
    marks = list(_PAGE.finditer(body))
    if not marks:
        return [{"id": "overview", "title": "Overview", "md": body}]
    pages: dict[str, dict] = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        page = pages.setdefault(m[1], {"id": m[1], "title": m[2] or m[1].capitalize(), "md": ""})
        if m[2]:
            page["title"] = m[2]
        page["md"] += body[m.end():end].strip() + "\n\n"
    return list(pages.values())


_LOCAL_REF = re.compile(r'''((?:from|import\s*\(?|new\s+URL\()\s*["']\./|(?:href|src)=["'])([\w./-]+\.(?:js|css))(["'])''')


def copy_web() -> str:
    """Copy web/ into the site, tagging every local .js/.css reference with ?v=<hash of all of web/>.

    The public site sits behind a CDN that tells browsers to keep scripts for hours, while the HTML
    expires in minutes. With versioned URLs, a fresh page always loads matching, fresh scripts."""
    files = sorted(f for f in WEB.iterdir() if f.is_file())
    h = hashlib.sha1()
    for f in files:
        h.update(f.name.encode()); h.update(f.read_bytes())
    v = h.hexdigest()[:10]
    for f in files:
        if f.suffix in (".js", ".html", ".css"):
            text = _LOCAL_REF.sub(lambda m: f"{m[1]}{m[2]}?v={v}{m[3]}", f.read_text())
            (OUT / f.name).write_text(text)
        else:
            shutil.copy2(f, OUT / f.name)
    return v


def build(with_tests: bool = True, dev_mode: bool = False, tests_from: Path | None = None) -> None:
    p = params.load()
    with open(ROOT / "params.toml", "rb") as f:
        raw = tomllib.load(f)
    data = {
        "generated": dt.datetime.now().isoformat(timespec="seconds"),
        "dev": dev_mode,
        "git": git_rev(),
        "pages": story(),
        "params": raw,
        "thickness": p.material.t_nominal,
        "tables": tables_data(p),
        "room": room.room_data(p),
        "sheets": sheets_data(p),
        "tests": read_junit(tests_from) if tests_from is not None else (run_tests() if with_tests else None),
        "docs": {d: (ROOT / d).read_text() for d in DOCS if (ROOT / d).exists()},
    }
    OUT.mkdir(parents=True, exist_ok=True)
    copy_web()
    from . import fea_view                               # FEA heat maps: cached, refreshed by `make fea`
    fv = fea_view.load_cached()
    if fv is not None:
        (OUT / "fea.json").write_text(json.dumps(fv, separators=(",", ":")))
        data["fea"] = {"key": fv["key"], "built": fv["built"], "stale": fv["stale"], "cases": len(fv["cases"])}
    else:
        data["fea"] = None
    from . import heights                                # the height slider's variants: cached, refreshed by `make heights`
    hi = heights.load_index()
    if hi is not None:
        shutil.rmtree(OUT / "heights", ignore_errors=True)   # no files left over from an older span or step
        (OUT / "heights").mkdir(exist_ok=True)
        for f in heights.OUT.glob("*.json"):
            shutil.copy2(f, OUT / "heights" / f.name)
    data["heights"] = hi
    (OUT / "img").mkdir(exist_ok=True)
    for f in (ROOT / "docs" / "img").glob("*.*"):
        if f.suffix not in (".png", ".jpg"):
            continue
        shutil.copy2(f, OUT / "img" / f.name)
    tmp = OUT / "data.json.tmp"
    tmp.write_text(json.dumps(data, separators=(",", ":")))
    tmp.replace(OUT / "data.json")
    print(f"[site] built {data['generated']} ({data['git']}) tests: "
          f"{(data['tests'] or {}).get('summary', 'skipped')}")


def _mtime() -> float:
    m = 0.0
    for w in WATCH:
        path = ROOT / w
        files = [path] if path.is_file() else [f for f in path.rglob("*") if f.is_file()]
        for f in files:
            if "__pycache__" not in f.parts:
                m = max(m, f.stat().st_mtime)
    return m


def _lan_ip() -> str:
    """This machine's LAN address (for printing a URL a phone can open)."""
    import socket
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as so:
            so.connect(("192.0.2.1", 9))      # TEST-NET address: no packet is sent for UDP connect
            return so.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def dev(port: int, host: str = "0.0.0.0") -> None:
    build(with_tests=False, dev_mode=True)
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):  # no access log spam
            pass

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

    handler = functools.partial(Quiet, directory=str(OUT))
    srv = http.server.ThreadingHTTPServer((host, port), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    shown = _lan_ip() if host in ("0.0.0.0", "") else host
    print(f"[site] http://{shown}:{port}/  (listening on {host}; watching for changes, Ctrl-C to stop)")
    last = _mtime()
    while True:
        time.sleep(1.0)
        m = _mtime()
        if m != last:
            last = m
            # fresh interpreter per build, so edits to any module (incl. this one) take effect
            res = subprocess.run([sys.executable, "-m", "kotatsu.site", "--no-tests", "--dev-mode"], cwd=ROOT)
            if res.returncode:
                print(f"[site] build failed (exit {res.returncode}); still serving the last good build")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="0.0.0.0", help="bind address (0.0.0.0 = reachable from the LAN, e.g. a phone)")
    ap.add_argument("--no-tests", action="store_true")
    ap.add_argument("--tests-from", type=Path, default=None, help="read test results from a pytest JUnit XML report")
    ap.add_argument("--dev-mode", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    dev(a.port, a.host) if a.dev else build(with_tests=not a.no_tests, dev_mode=a.dev_mode, tests_from=a.tests_from)
