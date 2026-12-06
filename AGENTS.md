# AGENTS.md: working on this kotatsu

## The goal
A **kotatsu** (a low Japanese heated table) built only from **flat CNC-cut birch plywood**, ordered online
from **uMake.ca**, shipped to the owner's door, with no phone calls and no back-and-forth emails.
- **v1** was ordered and built (git tag `v1-ordered`).
- **v2** is the design on `main`, designed and quoted ($310.80 before tax, not ordered yet): an **86 × 86 cm
  squircle top** in 15 mm Baltic birch on a **yagura frame** — four diagonal legs (one plate a corner, a
  crosspiece in its head) under an X-shaped deck, with the heater in a well in the deck. `PLAN.md` has the
  details and the README tells the story. Don't let tidy-ups change the cut geometry by accident.

What this repo produces:
1. Parametric Python that builds every part from one parameter file, `params.toml`.
2. Upload-ready cut files (DXF, millimetres), one per part and one per sheet.
3. Previews, a bill of materials (`out/BOM.md`), weight and price estimates, and assembly notes.
4. A static website (`out/site`, published from `main` to GitHub Pages).

## Hard rules
- **No glue, nails, screws, bolts, dowels, inserts or other hardware in the joints.** Joints are plywood only:
  cross-laps, wedged through-tenons, tabs and slots. The one exception is the heater and the screws that come with
  it. Glue in a *finish* is the owner's call (2026-11: a veneer or edge banding on the top is allowed); it never
  holds the table together.
- **Online ordering only.** Every part must quote instantly in app.umake.ca. Nothing that needs a manual
  quote, freight or a pallet. In practice:
  - free shipping needs the whole order to pack into **one box of 91 cm or less** and weigh **under about
    20 kg** (that's what the cart does; see `docs/quote.md`);
  - bigger boxes ship as oversize parcels, priced automatically at checkout. That's allowed, but costs about $200;
  - never design a part over 60" (1524 mm) or an order over 150 lb, because that means freight and staff;
  - don't order extra processes (bending, finishing, assembly) from the shop.
- **Electrical safety.** The heater must be rated for Canadian mains (120 V, 60 Hz), ideally cUL, cETL or
  CSA listed. Never plan around a 100 V Japanese heater without a transformer. The heater maker's clearances
  and instructions override this design.
- **Focus.** Keep only the design being built in the code. Archive alternatives with a git tag first, then
  delete them. (So far: `seams-archive`, `frame-variants-archive`, `options-archive`, `zaisu-archive`, `show-top-archive`
  `plus-legs-archive` and `tables-archive`.)
- **Indigenous designs.** Don't imitate them. Use them only if they come from, or are licensed by, an
  Indigenous artist.

## Shop facts (sources in `docs/research.md`)
- uMake's laser only cuts plywood up to about 6 mm. Structural birch (v1's 18 mm, v2's 15 mm) must be
  **CNC-routed**, ordered the same way.
- The router bit can't cut a sharp inside corner: it leaves a radius of half its width (1/8" or 1/4" bits).
  Every slot or mortise that takes a square edge **needs dogbones**.
- Leave at least 5 mm between parts and a 20 mm sheet margin. No **part** smaller than the sheet's thickness.
  Closed outlines only, with no duplicate or overlapping lines.
- The shop leaves small holding tabs (about 4.8 mm wide, half the thickness deep); they get sanded off.
- **Plywood thickness varies.** The thickness range lives in `[material]` in `params.toml` (v2's "15mm":
  14.1–15.7 mm, interpolated, TODO-verify; v1's "19mm": 17.0–18.9 mm). Every joint must work across that range.
  Use wedges or crush ribs, never exact press fits.
- Birch sheets come in 48 × 96", 60 × 60" and 60 × 120".
- uMake charges material by each part's **bounding box** and cutting by the metre (`kotatsu/price.py`, `docs/quote.md`).
  Cutting is about half the cost. Cut-outs and windows save weight, never money: fewer metres of cut beats less wood.

## Do
- Keep **one source of truth**: every dimension lives in `params.toml`. Never hard-code one in geometry code.
- Work in **millimetres**. DXF files use `$INSUNITS = 4`. Keep cut lines on their own layer.
- Rebuild with one command (`make all`) and check with `make test`: closed shapes, cuttable corners, parts
  that fit the sheet, slots wide enough for the thickest sheet, joints that hold at the thinnest, weight
  and box limits.
- After any geometry change, run `tools/guard.py check`, run `make test`, and update affected figures in
  `PLAN.md`, `README.md` and `docs/` in the same commit.
- Look at the previews after changing geometry. (Image viewers can cache by file name, so use a new name.)
- **Make small, focused git commits**, one logical change each, with clear messages.
- Record decisions and open questions in `PLAN.md`, and shop facts with their sources in `docs/research.md`.
- Mark anything unconfirmed (heater sizes, live prices, real sheet thickness, material strengths) **TODO-verify**.
- Keep personal data (addresses, account or order numbers, local paths) out of the repo. It's public.

## Don't
- Don't add hardware, glue or fasteners to fix a joint. Redesign the joint.
- Don't assume the laser can cut structural plywood (> 6 mm).
- Don't commit generated files, caches or virtual environments. `out/` is rebuilt by CI.
- Don't hand-edit DXF files. Change the parameters or the generator.
- Don't guess the heater's mounting geometry. Use the measured values in `[heater]` (`docs/heater.md`).
- Don't compute geometry in the website's JavaScript. Python computes it, and JS only draws it.

## Writing
- **People act; things behave.** When a person did or decided something, say so: "I redesigned the deck as
  an X", not "the deck becomes an X"; "in the FEA I found...", not "the FEA found...". Models, tests, the FEA
  and the cart don't find, say or decide. Physical behaviour stays active: the top lifts at 640 N, the quilt drapes.
- The README is the owner's first person ("I"). PLAN and docs keep their own voice, with people as the actors.
- Prefer plain, calm sentences. The occasional twist keeps a reader going, but not every sentence needs one.

## Tools
- **Python 3.12 or newer via `uv`.** Don't use the system Python.
- `ezdxf` writes the DXFs. `shapely` does the 2-D geometry (booleans, dogbones, clearances, areas).
  `matplotlib` draws previews. `numpy` runs the sheet layout and the load models. `pytest` runs the checks.
- Analysis modules: `comfort.py` (knee room, tipping), `stiffness.py` (wobble and twist, spring models),
  `loads.py` (the top under everyday loads), `fea.py` (finite elements: top, deck, legs; `fea_view.py` writes the
  3-D view's heat maps), `price.py` (uMake's price, by bounding box), `optimize.py` (a search over the deck and
  leg knobs), `storage.py` (flat packing for summer), `looks.py` (the legs' visual weight).
- The 3-D view's people and room: `room.py` (rug, seats, the quilt's drape), `sleeper.py` (the napper),
  `scenes.py` (the scene switcher's people and props), `clipping.py` (nothing may pass through anything),
  `compare.py` (v1's ghost and the room map, built from the `v1-ordered` tag), `heights.py` (the height slider's
  101 variants, cached in `out/heights`).
- `make` targets: `all`, `test`, `dxf`, `fea`, `heights`, `site`, `dev`, `optimize`, `sync`, `clean`.
- `tools/guard.py`: `snapshot` before a change, `check` after it, to see exactly which parts and numbers moved.
- **The website.** `make dev` serves it at http://127.0.0.1:8765, rebuilds on every change, and the page
  reloads by itself. Plain HTML/JS in `web/` (no build step, no npm; pinned jsdelivr libraries via import map);
  `kotatsu/site.py` exports `out/site/data.json` and automatically tags local `.js`/`.css` URLs with `?v=<hash>`
  for the CDN (see `kotatsu/site.py`'s docstring for internals). `.github/workflows/pages.yml` builds and
  publishes to GitHub Pages on push to `main`.

## Layout
```
params.toml          every dimension and tolerance
kotatsu/             the generator: parts, joints, layout, export, checks, site
tests/               pytest checks
web/                 the website's static files
docs/                shop, heater, futon and quote research; docs/img has the README's pictures
tools/               the geometry guard and the scripts that draw the README's figures
out/                 generated DXFs, previews and site (not in git)
PLAN.md              the current design: decisions, numbers, open questions
```
