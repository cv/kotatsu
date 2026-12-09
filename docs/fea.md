# Finite-element check of the v2 table (top, X deck, leg plates)

I check the three load-bearing parts of v2 with finite elements in `kotatsu/fea.py`, to confirm or correct the
lumped models (`kotatsu/loads.py` for the top and the deck arms, `kotatsu/stiffness.py` for the legs). It reads
the real outlines (`top.build`, `yagura.deck`, `frame.parts`), so it follows `params.toml`. Every case uses
the **thinnest stock, 14.1 mm** (`material.t_min`), and reports Tsai-Hill share of strength unless noted.

## In short (current design: swapped-head diagonal legs, 160 mm heads, flowing-waist X deck, 388 mm frame)

| Part | Lumped model | FEA (14.1 mm, Tsai-Hill) | Verdict |
|---|---|---|---|
| Top, everyday / 80 kg sitter × 1.5 on an edge | grillage: 17 % / 42 %, 8.0 mm sag | **17 % / 41 %**, 9.1 mm sag | **Confirmed.** Grillage tracks FE closely. |
| X deck, 300 N hand + 3 kg heater | cantilever arm: 6.0 MPa, 20.0 %, 0.6 mm | **57 %** tight (5.3 mm sag), **69 %** slack (14.0 mm) | **Holds.** Even slack stays well under 75 %; still keep wedges tight. |
| Diagonal leg plate, 200 N sideways shove | spring model: 3.0 MPa, 1.31 mm sway | **51 %**, **2.6 mm** sway along x | **Holds with wide margin.** Shove + top load: 33 %; top load alone: 17 %. |

## Current results

### Diagonal legs (14.1 mm, grain up the leg)

One plate per corner on its diagonal with a **swapped head** (`kotatsu/yagura.py`): the corner post sits at the
outer edge, a 22 mm bearing shoulder runs outboard of the tenon so the tenon sits directly over the leg column,
and the 110 × 21.5 mm crosspiece drops into a 20 mm round-bottomed head slot tucked inboard under the deck.
Moving the slot off the load path between post and column cut the peak stress by a third and cut sway by 28 %.

| Case | Worst (Tsai-Hill) | Sway along x |
|---|---|---|
| 200 N sideways push | **51 %** (14.1 mm, thinnest stock) | **2.6 mm** |
| 200 N push + the top's worst corner load | **33 %** | **1.6 mm** |
| The top's worst corner load only (80 kg adult on an edge) | **17 %** | 0.0 mm |

How the shape evolved: a 36 mm crosspiece put the slot's bottom in the haunch (183 %); 25 mm with a round bottom
(no dogbones) brought it to 74–75 %. Thinning the lower leg to 56 / 46 mm required a 50 mm haunch drop (30 mm
crowded the slot root at 106 %). Widening the head from 140 to 170 mm roughly halved the sway (6.2 → 3.6 mm)
and brought the spring model's 50 N sway to v1's 0.54 mm.

Twisting (115 N pushed along an edge at a top corner) is checked by `stiffness.twist`, a best-case spring model
(not FE): **1.6 mm**, with the 110 mm crosspiece joints opening at **~247 N**. The model assumes each crosspiece gets
the wedge's full 300 N clamp; twist the frame by hand at fit-up to confirm.

### X deck (300 N hand on an 80 mm patch on the ring + 3 kg heater on cheek ears, 14.1 mm)

Lumped `loads.deck_arms`: 97 mm free, 82 N per arm, 6.0 MPa, **20.0 %** (against f_m,cross), 0.6 mm sag.

| Hand position | Wedges | Sag | Fillets | Arms | Ring | Pads | Max wedge force |
|---|---|---|---|---|---|---|---|
| Spread over the ring | tight | 2.7 mm | 24 % | 17 % | 14 % | 5 % | 254 N |
| Beside a cheek (mid-side) | tight | 5.3 mm | **57 %** | 39 % | 45 % | 9 % | 407 N |
| On a ring corner | tight | 3.0 mm | 47 % | 31 % | 37 % | 4 % | 516 N |
| On the ring's end, over cheek ears | tight | 4.7 mm | 39 % | 30 % | 55 % | 9 % | 406 N |
| Spread over the ring | slack | 7.9 mm | 29 % | 21 % | 27 % | 1 % | none |
| Beside a cheek (mid-side) | slack | 14.0 mm | 50 % | 34 % | **69 %** | 1 % | none |
| On a ring corner | slack | 9.3 mm | **69 %** | 51 % | 54 % | 2 % | none |
| On the ring's end | slack | 11.5 mm | 45 % | 33 % | 55 % | 1 % | none |

Widening the arms to 40 mm, the ring beside the cheeks to 48 mm, and the ring fillets to R180 balanced the deck
and dropped the slack-wedge peak from 81 % to 69 % (57 % tight). Still keep wedges tapped in.

### Top (15 mm squircle on 4 posts and 4 tenons, run at 14.1 mm)

FE stresses are along / across / twist, one plate thickness clear of the pads. The grillage (`loads.solve`) is
run at the same 14.1 mm (`loads.report` itself uses nominal 15 mm).

| Case | FE sag | FE stress (MPa) | FE use | Grillage sag | Grillage stress | Grillage use |
|---|---|---|---|---|---|---|
| Nap, cat curled mid-table, laptop | 1.6 mm | 3.2 / 1.1 / 0.3 | 9 % | 1.9 mm | 3.7 / 1.2 / 0.2 | 11 % |
| Nap, cat curled by your head | 1.7 mm | 3.4 / 1.1 / 0.3 | 10 % | 2.0 mm | 3.9 / 1.2 / 0.2 | 11 % |
| Slump × 1.5 + cat landing mid-table × 4 | 3.2 mm | 5.3 / 2.6 / 0.5 | 15 % | 3.2 mm | 5.8 / 2.3 / 0.3 | 17 % |
| Cat lands on a corner × 4 | 0.1 mm | 0.4 / 0.4 / 0.1 | 2 % | 0.1 mm | 0.9 / 0.3 / 0.1 | 3 % |
| Everything at one edge | 2.4 mm | 4.5 / 1.9 / 0.5 | 13 % | 2.7 mm | 5.1 / 1.3 / 0.3 | 15 % |
| 80 kg adult sits on an edge × 1.5 | 7.5 mm | 13.0 / 4.2 / 1.3 | **37 %** | 8.0 mm | 14.8 / 2.7 / 0.9 | 42 % |

Corner reactions agree within ~20 N (sitter: 599 / 599 / 25 / 25 N in FE vs 583 / 581 / 42 / 42 N in the
grillage). No corner lifts off; peaks sit in the open span away from the pads.

## Method and verification

- **Mesh:** Shewchuk's Triangle (`triangle`, min angle 30°) on the shapely outline with holes; support pads
  embedded in the mesh; lines snapped to 0.5 mm. Load patches integrate by exact overlap area.
- **Elements (scikit-fem):** Kirchhoff plates on **Morley** triangles (top, deck); **plane stress** on quadratic
  P2 triangles (legs), orthotropic.
- **Material (`params.toml`, rough, TODO-verify):** E = 9000 MPa along face grain, 6500 across, G = 620 MPa,
  ν = 0; f_m = 35 (along), 30 (across), f_v = 9 MPa (shear). At 45° to the grain, E45 ≈ 2130 MPa and Tsai-Hill
  strength ≈ 17 MPa (TODO-verify against a birch-plywood handbook).
- **Contacts:** rigid compression-only pads under top and deck (active-set loop); `stiffness.joint` springs on
  leg shoulders, wedge bearing (6 mm local band excluded from wedge-hole peak) and floor.
- **Textbook verification (`tests/test_fea.py`):**
  - simply supported square plate vs Navier's series: deflection within 0.2 %, moment within 0.1 %;
  - plane-stress cantilever vs Timoshenko beam theory: tip deflection within 0.03 %, stress within 1 %;
  - force balance in every model.
- **Numerical validity guard:** the plate solver raises rather than returning stresses if the contact active set
  fails to converge, displacements are non-finite, or vertical reactions don't balance the load (caught a
  6446 N reaction on a 1247 N load in a smaller-frame trial).
- **Mesh defaults (`[fea]`):** top 20 mm, deck 8 mm, legs 3 mm (coarser in tests; leg peaks ±15 %).

## Limits of this model

- Homogeneous orthotropic plates (real plies give slightly different bending vs in-plane moduli; TODO-verify).
- Rigid pads under top and deck (a real quilt spreads loads, lowering pad-edge peaks).
- Leg model treats the floor as sliding without rotation and omits out-of-plane buckling.
- Static, short-term strength only (no creep, fatigue or moisture cycles).
- Strengths (35 / 30 / 9 MPa) are rough characteristic values (TODO-verify).

## Seeing and running it

The site's 3-D view (**stress (FEA)**) and **Frame parts** tab paint the 14 load cases (computed by
`kotatsu/fea_view.py` via `make fea`, cached in `out/fea.json`). Each part is analysed alone and the rest of
the frame rides with it so nothing collides at true scale.

```sh
uv run python -c "from kotatsu import params, fea; p = params.load(); print(fea.top_report(p))"
uv run python -c "from kotatsu import params, fea; p = params.load(); print(fea.deck_report(p))"
uv run python -c "from kotatsu import params, fea; p = params.load(); print(fea.leg_report(p))"
```

## Appendix: archived designs

### v2's "+" legs (archived at tag `plus-legs-archive`)

The FEA originally caught a failure in v2's first "+" legs at 60 mm narrow width: plate A's upper cross-lap slot
split it into two 22 mm fingers, peaking at **160 %** (haunch fillet) and 11.9 mm sway under a 200 N shove
(lumped spring model: 3.6 MPa, 4.5 mm). Widening `leg_narrow` to 70 mm, tapering to 56 mm, and rounding the
haunch brought plate A to 80 % / 7.2 mm sway and the early X deck to 68 % tight / 155 % slack before I replaced
the "+" legs with the diagonal legs.

### Plywood zaisu chairs (archived at tag `zaisu-archive`)

Checked at the tag in `kotatsu/fea_chair.py` (`tests/test_fea_chair.py`) on 14.1 mm stock, worst grain:
seat board (1000 N sitter) 38 % / 5.1 mm sag; back panel (450 N top-rail lean) 49 % / 6.3 mm sag; side frame
(450 N flop + 600 N sitter) peaked at 85 % in the 40 mm inside corner behind the post, brought down to **68 %**
by an 80 mm fillet on a 600 mm runner before the chairs were dropped on price.
