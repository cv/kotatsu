# v2: the design on main

This is the specification for **v2**, the design on `main` (quoted at **$381.95 before tax** on uMake in December
2026 after a shop rate increase, saved in my account, not ordered yet; $303.43 at November rates). v1 was ordered (git tag `v1-ordered`), assembled and is in use. The story of how it got here is
in the README; assembly and finishing live in [docs/build.md](docs/build.md), finite-element checks in
[docs/fea.md](docs/fea.md), and uMake quotes in [docs/quote.md](docs/quote.md). Every number below comes from
`params.toml`, and anything unconfirmed is marked **TODO-verify**.

## What v2 changes

| | v1 (as ordered) | v2 |
|---|---|---|
| Plywood | 18 mm (uMake's "19mm") | **15 mm throughout** |
| Heater | hangs under the deck from 2 cheeks, 4 cheek wedges | **sits in a well in the deck**, in a gravity cradle |
| Clear height under the heater | 286 mm | **307 mm** |
| Deck | H-shaped (four notches) | **X-shaped**: corner pads, heater ring, 45° arms |
| Legs | 8 plates in four "+" legs, 8 tenons, 8 wedges | **four diagonal legs**: one plate a corner, a crosspiece in its head, one tenon and wedge each |
| Wedges | 12 + 2 spares | **4 + 2 spares** |
| Top | square, R20 corners (re-rounded by hand) | **squircle** (n = 8), cut in the file; feet and deck rounder to match |
| Parts, weight, cutting | 26, 15.9 kg (16.6 in uMake's cart), 25.5 m | **18, 10.6 kg, 16.9 m** |
| Chairs | none | a bought adjustable zaisu (~$70). Plywood zaisu archived at `zaisu-archive` |

## Decisions

| Topic | Decision |
|---|---|
| Table | One **86 × 86 cm squircle** kotatsu. The top is one piece and sits loose on the frame with the quilt in between |
| Top finish | uMake Baltic birch, finished by hand with iron-on birch edge banding and Osmo Polyx-Oil 3043 Clear Satin ([docs/build.md](docs/build.md)). Solid wood, stone, copper and glass tops were researched and dropped (`show-top-archive`, [docs/research.md](docs/research.md)) |
| Frame | A **yagura**: four diagonal legs (one plate a corner, on the diagonal; "+" legs archived at `plus-legs-archive`) under an X-shaped deck. No aprons, so knees get the room |
| Material | **15 mm Baltic birch for everything**, wedges included (order uMake's "15mm" menu entry, not "16mm"). Joints accept 14.1–15.7 mm (interpolated, TODO-verify on arrival) |
| Heater | **PaletteLife 120 V 400 W**, 29 × 29 × 5 cm, the same unit as v1, screwed in at the sides ([docs/heater.md](docs/heater.md)). Its control panel clears the deck's underside by 5 mm so the knob and plug stick out under the ring (panel height read off a photo, TODO-verify). Screws sit 10–15 mm from its top, so the cheeks are short |
| Height | **40.7 cm** (v1's height): 388 mm frame + ~4 mm pinched quilt + 15 mm top |
| Futon & seats | An oversized king quilt (120 × 120 in, folded and tucked to cover about half the cushions) on an 8 ft round rug ([docs/futon.md](docs/futon.md)), a planned seating set (one long 25 × 75 × 4 in shikibuton under the table plus two 24 × 24 × 4 in cushions, TODO-verify), and a bought zaisu (~90 mm sat on). On the zaisu I sit **legs forward** |
| Budget | Under CAD $1200 all in |

## The parts

- **Leg plates (4, 189 × 388 mm), one on each corner's diagonal**, outer end at the frame corner.
  - Under the deck each plate is 160 mm wide along the diagonal with a swapped head: the corner post (22 mm flat
    top), a 22 mm bearing shoulder, the 50 mm tenon directly over the leg column, the 16 mm head slot centred
    124 mm in from the corner, and a 28 mm inner shoulder. Below the haunch (full width down to 308 mm, then an
    S-curve 50 mm long) it narrows to 52 mm, and from 200 mm tapers softly to 46 mm at the floor (R12 foot
    corners). Below 293 mm the lower leg sweeps outward 30 mm at the floor (`yagura.leg_kick`), so the feet
    stand ~24 mm past the top's edge.
  - **Crosspieces (4, 110 × 21.5 mm, underside arched to 14 mm at the ends)** drop into each plate's 20 mm
    round-bottomed head slot, tucked inboard under the deck. Cut 1.5 mm taller than the nominal slot so even
    14.1 mm stock reaches the deck after settling into the round seat; sand the top edge flush with the shoulders
    at fit-up. The deck bears on both, giving a 110 mm base against twisting.
  - Each head-slot wall has one crush rib 0.95 mm proud (16.0 mm slot, 14.1 mm at the bumps) so the crosspiece
    fits without play across 14.1–15.7 mm stock (sand up to 0.8 mm a side at 15.7 mm).
  - Above the deck each post's outer edge sweeps in gently from the floor to 14 mm in at the top, keeping the
    post 18+ mm inside the squircle top's diagonal edge.
  - Foot relief: a 1.5 mm shallow arc underneath so each leg stands on its two ends.
- **X deck (1, 752 × 752 mm).** Four 40 mm diagonal arms join a balanced heater ring (48 mm beside the cheeks,
  25 mm past their ears) to flowing-waist corner pads (`pad_waist_r = 44 mm`, `pad_fillet_r = 95 mm`, R18 outer
  and far corners) round each mortise, lying wedge and crosspiece, with R180 ring fillets. Openings at mid-side
  stay 219 mm deep from the top's edge.
  - Lumped arm cantilever check (`loads.deck_arms`, 300 N hand + heater, 97 mm free at 45°): 6.0 MPa, 20.0 % of
    strength, 0.6 mm sag. Finite elements ([docs/fea.md](docs/fea.md)): 57 % tight, 69 % slack.
- **Wedges (6: 4 + 2 spares, 60 × 18 mm, 1:8 taper)**, cut from the same 15 mm sheet (`yagura.wedge_stock` and
  `order_wedges` can switch to v1's thicker leftovers, which saves only $4.72). They lie across each arm and
  clamp the deck across 14.1–15.7 mm stock.
- **Heater cheeks (2, 360 × 46 mm).** The heater screws between their inner faces (294 mm apart). The pair drops
  into the deck's well, held by 30 mm ears resting on the deck top, and lifts out for summer. The cheeks cover
  the screw line plus 12.5 mm below it and rise 16 mm above the deck; the heater's top sits 5 mm below the deck
  top, leaving 21 mm of air under the cheek tops.
- **Top (1, 860 × 860 mm), a squircle** (`|x/a|⁸ + |y/a|⁸ = 1`). Corner posts sit 20 mm inside its edge.

Total: **18 parts, 10.6 kg, 16.9 m of cutting**, fitting on one 48 × 96" sheet.

## How it measures up

| Measure | Value |
|---|---|
| Table surface (388 mm frame + 4 mm quilt + 15 mm top) | 407 mm (v1: 407) |
| Clear height at mid-side (deck underside) | 347 mm (v1: 341) |
| Clear height under the heater | 307 mm (v1: 286) |
| Cross-legged knee zone (76 × 32 cm, bare floor): reach under top / room under deck | 38 mm / +29.5 mm |
| Legs forward on the zaisu (90 mm sat on): room above thighs / feet under heater | +123 mm / +72 mm (typical 160 mm thigh, TODO-verify) |
| Room between the legs at knee height / legs forward (to 275 mm) | 544 / 670 mm |
| Sway under a sideways push (spring model; FEA at 200 N: 2.6 mm) | 0.48 mm at 50 N, 0.73 at 100 N, 1.31 at 200 N (v1: 0.53 / 0.93 / 2.21) |
| Twist: 115 N pushed along an edge at a top corner (best-case spring model) | 1.6 mm; crosspiece joints open at ~247 N |
| Play in each tenon, and extra wobble per 0.1 mm a wedge loosens | 0.4 mm, about 1 mm |
| Push 50 mm in from the edge (EN 12521) that tips the table / lifts the top | never, in the model |
| Push right at the edge that tips the table / lifts the loose top's far side | 4049 N / 637 N (v1: 1700 / 770) |

- **Strength:** in the spring model, a 200 N sideways push stresses the legs to 3.0 MPa (wedge bridge 1.6 MPa);
  for finite-element results on the top, deck and legs, see [docs/fea.md](docs/fea.md) (headlines: top 17 %
  everyday / 41 % edge-sitting; deck 57 % tight / 69 % slack; legs 51 % shove / 2.6 mm sway, 33 % shove + top
  load, 17 % top load alone). Rough handbook strengths (TODO-verify).
- **Top grillage (`kotatsu/loads.py`, 15 mm nominal):** napping 9–10 % (1.6–1.7 mm sag), slump + cat jump 15 %
  (2.7 mm), cat landing on corner 2 % (0.1 mm), everything at one edge 13 % (2.2 mm), beyond-normal 80 kg adult
  sitting hard on an edge 37 % (6.7 mm). No corner lifts in any case.

## Budget (CAD)

| Item | Cost |
|---|---|
| Heater (PaletteLife, amazon.ca, delivered) | $258 |
| uMake: 18 parts at 15mm, **quoted $381.95 + ~$45.83 tax** (2026-12, saved, not ordered, [docs/quote.md](docs/quote.md)); ~$492 with tax if finalization still adds ~15 % like v1 | $428–492 |
| Quilt: oversized king quilt, 120 × 120 in | about $200 |
| Sandpaper, birch edge banding and finishing oil | $30–50 |
| Zaisu (bought, adjustable, ~$70 + tax) | $78 |
| **Total** | **about $995–1080** |

## Off-season storage

Everything packs flat inside the top's 860 × 860 mm footprint in **two layers** (the top, and the deck with all
17 remaining parts nested around it and the two cheeks tucked diagonally inside the empty heater well), a stack **31 mm** tall (`kotatsu/storage.py`).

## Ideas tried (summary)

Short record of alternatives prototyped and not taken (full archives are git tags below):
- **Heater turned 45°:** diamond ring corners unsupported; hand there used 146–233 % of strength, mid-side
  opening shrank 187 → 107 mm. Rejected.
- **Bracket-shaped leg haunch:** a wing past 170 mm widened the plate's box (+$5), lost 44–115 mm of room at
  knee height, and raised slot-root stress to 93–116 %. Kept the S-curve.
- **Adversarial savings review:** no substantial saving survived the checks (smaller frame loses 60–80 mm leg
  room and fails top-lift; 12 mm top sags 14.8 mm at 58 %; 12 mm deck 94 % tight; solid deck saves ~$4 but adds
  3.8 kg and removes mid-side knee openings). The table is at uMake's price floor ([docs/quote.md](docs/quote.md)).
- **Design-space search (`make optimize`, diagonal legs, 256 samples / 32 FEA runs):** the current design
  ($305.56 model, legs 69.9 mm average width, 3.6 mm sway, 77 % strength) sits right on the Pareto front.
  The slimmest passing variant shaves 0.9 mm off average leg width (69.0 mm) at 83 % strength for $0.01 less;
  the cheapest saves $0.30 ($305.26) at the cost of 10 % wider legs (77.2 mm). Nothing worthwhile is left on the table.
- **Face veneer on the top:** dropped as too pricey (~$120–240 for a 4 × 8 sheet); iron-on birch edge banding
  (~$26) was kept ([docs/build.md](docs/build.md)).

## Still open

1. **The 15 mm sheet.** Order uMake's "15mm" Baltic birch. Its real thickness range is assumed at 14.1–15.7 mm
   (**TODO-verify** when it arrives; Windsor Plywood's 15 mm B/B measures 15.0 ± 0.1 mm).
2. **Heater details (check on the v1 unit).** Verify the control panel's real height (`[heater] panel_h`, 35 mm
   from a photo: **TODO-verify**), the exact width across the screw tabs (**TODO-verify**), and look for a cUL /
   cETL / CSA mark on the rating label (**TODO-verify**). (Screw length and 40 °C top temperature are already
   verified in [docs/heater.md](docs/heater.md).)
3. **Crosspiece fit-up and twist.** Sand each crosspiece's top edge flush with the shoulders and twist the frame
   by hand at fit-up and after it settles. The spring twist model (1.6 mm at 115 N, opening at ~247 N) assumes
   the crosspiece gets the wedge's full 300 N clamp; half that would still hold past the 115 N check (~123 N).
4. **Shipping box & finalization.** Check in the cart that the 860 mm top still ships free in the 91 cm box
   before confirming, and note v1's +$52.50 finalization difference ([docs/quote.md](docs/quote.md)).
5. **Body and seating measurements.** Measure seated thigh height and toe height (bare floor, legs forward) and
   confirm the planned seating set's sizes and squash (**TODO-verify**).
6. **Material strengths.** Handbook birch values (`E_par`, `f_m`, 45° bending) are rough (**TODO-verify**).

## Earlier designs (git tags)

- `v1-ordered`: v1 as ordered and built (18 mm birch, "+" legs, H deck, wedged cheeks, R20 top).
- `plus-legs-archive`: v2's first "+" legs ($328.02 quoted; diagonal legs are $17.22 less, 1.0 kg lighter,
  stiffer in FEA).
- `zaisu-archive`: two plywood zaisu chairs with their FEA (dropped at +$173 for a $70 bought chair).
- `show-top-archive`: solid wood / stone / copper / glass top quote pack.
- `tables-archive`: multi-table `[[tables]]` and four-pillow `zabuton` code paths.
- `seams-archive`, `frame-variants-archive`, `options-archive`: early v1 explorations (120 × 80 seams, Ø 90
  round top, deck windows, slab sides, linking modules).
