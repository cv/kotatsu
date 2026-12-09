# The uMake quote

v1's order came to **CAD $395.73** at checkout: $353.33 for 26 parts plus $42.40 tax, with free shipping. uMake's
finalized invoice was higher: $405.83 + tax = $454.53 (TODO-verify what was added). Getting there took eight
quotes over two days, and I learned more about pricing from the cart than from the published
rules.

## The current design: swapped-head legs & flowing-waist X deck (2026-12, saved in my account, not ordered)
Baltic birch, 15mm, CNC router, millimetres. Clean new quote with all six current files, saved and verified after reload.

| Part | Size | Qty | Each | Line |
|---|---|---|---|---|
| top | 860 × 860 mm | 1 | $117.98 | $117.98 |
| deck (flowing-waist X, R180/48 ring) | 752 × 752 mm | 1 | $125.53 | $125.53 |
| leg plate (swapped head, 160 mm) | 189 × 388 mm | 4 | $22.58 | $90.32 |
| leg crosspiece (inboard) | 110 × 21.5 mm | 4 | $3.35 | $13.40 |
| heater cheek (30 mm ears) | 360 × 46 mm | 2 | $11.42 | $22.84 |
| wedge | 60 × 17 mm | 6 | $1.98 | $11.88 |
| **Subtotal** | | **18** | | **$381.95** |

**uMake raised its 15mm Baltic birch rates between November and December 2026.** Even the byte-identical
`top.dxf` jumped from $87.29 to $117.98 (+35 %) and `wedge.dxf` from $1.85 to $1.98 (+7 %), while the
previous November saved quote in my account stayed locked at $310.80. My price model (`kotatsu/price.py`,
fitted on the five November 15mm quotes) predicts **$303.43** at November rates (−$2.13 vs. the prior 170 mm
head design's $305.56); the live December total is **26 % higher** ($381.95 before tax, about **$427.78** with
12 % BC tax; ~$492 with tax if finalization still adds ~15 % like v1). Shipping should stay free (one 91 cm box,
10.6 kg raw wood).

*(Prior saved quote, 2026-11, 388 mm frame before the swapped-head / flowing-waist upgrade: $310.80 before tax —
top $87.29, deck 769² $101.79, 4× leg plate 199×388 $78.80, 4× crosspiece 90×26.5 $10.12, 2× cheek 380×46
$21.70, 6× wedge $11.10; Nov-fitted model said $305.56.)* With 12 % tax about $348.10;
if uMake's finalization adds what it did to v1 (+15 %), about $400 with tax. Shipping should stay free (the same 91 cm
box, about 10.5 kg).

## What I ordered (October 2026)
Every file: units in millimetres, Engineered Wood > Baltic Birch, 19mm, CNC router, no extra processes.
The thickness menu offers 3, 6, 9, 12, 15, 16, 19 and 25 mm, with no 18. The "19mm" is uMake's 3/4" birch.

| File | Size | Qty | Line |
|---|---|---|---|
| top.dxf | 860 × 860 | 1 | $92.79 |
| deck.dxf | 780 × 780 | 1 | $101.68 |
| leg-plate-a.dxf | 110 × 385 | 4 | $58.84 |
| leg-plate-b.dxf | 110 × 385 | 4 | $58.88 |
| heater-cheek.dxf | 372 × 94 | 2 | $23.64 |
| wedge.dxf | 60 × 17.6 | 14 | $17.50 |
| **Subtotal** | | **26** | **$353.33** |

Shipping: one 91 × 91 × 16 cm box, 16.6 kg, free. No part was flagged for a manual quote.

## How v2's quote got here (2026-11, none ordered)
Every v2 quote: millimetres, Engineered Wood > Baltic Birch, 15mm, CNC router, no extra processes. Every part
quoted instantly, and nothing was flagged for a manual quote.

| Design | Parts | Before tax | What it showed |
|---|---|---|---|
| "+" legs, the first v2 test | 18 | $328.70 | My 19mm-fitted model said $330.36: 15mm costs about the same per metre of cutting, so the saving is weight, not money |
| "+" legs, tapered, the squircle top at n = 8 | 18 | $328.40 | The cart: one 91 × 91 × 14 cm box, free shipping, $39.41 tax, 2 days' lead time |
| The same table and two plywood zaisu | 28 | $501.66 | **Material is priced by bounding box** (below). The zaisu added $173.13, so the owner bought one instead (tag `zaisu-archive`) |
| The table alone again, then the heater raised twice (shorter cheeks) | 18 | $328.53 → $328.02 | |
| Diagonal legs, then smoother curves, shorter cheeks, the kick, a taller crosspiece | 18 | $303.98 → $306.91 | $21 less than the "+" legs. Reusing v1's wedges instead of new ones saved only $4.72: a smaller order gets less volume discount on every line |
| 170 mm heads, the frame 15 mm lower (370 mm) | 18 | $309.33 | |
| The frame at v1's height, 388 mm (current) | 18 | $310.80 | |

Along the way:
- **The thickness menu** has both 15mm and 16mm. "19mm" is the 3/4" sheet, so "16mm" is probably 5/8" (15.9 mm),
  thicker than the 15.7 mm the joints accept. Order "15mm".
- **The cart's weight counts each file once**, ignoring quantities (12.6 kg shown for 18.4 kg of parts with the zaisu).
- **A quote is only kept after its 💾 Save button.** A reload before saving loses it. A quote that collects many
  re-uploaded file tabs gets slow and can crash, so start a clean one for the final design.
- **My price model** (`kotatsu/price.py`, refitted on the five 15mm quotes as a fixed amount per order plus a rate)
  predicts the current quote 1.7 % low.

## Material goes by the bounding box
Fitting the 28-part quote line by line, my old model (material by the wood) was far off: the deck and the zaisu sides
(big outlines, little wood) 25 % too cheap, small solid parts 15–29 % too dear. Charging material by each part's
bounding box instead fits all 10 lines within 2 % (the tiny wedge within 9 %), and holes cost nothing extra.
**So a cut-out or window saves weight, never money.** It only adds cutting, about half the raw cost; one more metre
of cutting costs about as much as 0.09 m² more bounding box.

## EZCNC, for comparison (2026-11-09, "+"-leg design of the time)
EZCNC (Canada) has no 5/8" sheet, so this quote is for a 19 mm variant of the "+"-leg design of the time (the same 6 files
regenerated for its 3/4" All-Birch, for the "+"-leg design of the time at 17.5–19.3 mm, not committed or tested; 14.4 kg). Saved as a project in the
owner's EZCNC account (created 2026-11-09, login in 1Password); not ordered.

| Part (3/4" All-Birch, Natural, through cut) | Qty | EZCNC | Each | uMake 15mm, each |
|---|---|---|---|---|
| top (860 × 860) | 1 | $90.84 | $90.84 | $80.28 |
| deck (780 × 780) | 1 | $106.66 | $106.66 | $94.90 |
| leg plate A (110 × 385) | 4 | $148.20 | $37.05 | $16.21 |
| leg plate B (110 × 385) | 4 | $148.20 | $37.05 | $14.78 |
| heater cheek (380 × 60) | 2 | $75.66 | $37.83 | ~$10 |
| wedge (60 × 17) | 6 | $217.62 | $36.27 | $1.52 |
| **Production subtotal** | **18** | **$787.18** | | **$328.02 in all** |

Plus a live shipping rate at checkout (oversized parcels go to a custom quote) and tax. **About 2.4× uMake.**
EZCNC seems to have a floor of roughly $36 a part, so small parts cost as much as large ones. The 6 wedges alone are
$217. In bamboo plywood (3/4", Natural) the top alone is $345.28, about 3.8× the birch.

## What can still be saved (tried 2026-11, not adopted)
With material priced by bounding box, a change only saves money if it shrinks a part's box or its cut. At this
order size 1 m of cutting is worth about $4.66 and 0.1 m² of bounding box about $5.12; about 40 % of the total
doesn't depend on the design at all. Tried on the price model and the deck FEA (`kotatsu.tryVariants`-style
runs, in memory):
- Rounder or bigger fillets and corners (deck, legs, top), no crush ribs, no foot relief: each under ±$0.25.
- **Squircle corners on the X deck instead of its round fillets: worse.** +$1.4–1.6, 0.3 m more cutting, the
  FEA peak up to 67–73 %, and the pads' short edges turn into curves the bit can't cut.
- Corner pads as smooth convex blobs: no change (they're nearly convex already).
- **A solid deck** (no X openings): −$4.26, deck FEA 60 % and a third of the sag, but +3.8 kg, and no knee room
  in the openings. The owner rejected it, because the X's openings give the knees a few more cm.
- The top at squircle n = 8: −$0.20 (the posts 20 mm inside the edge instead of 28). Taken later (owner 2026-11: softer).
The cut that's left is required: outlines, cross-lap slots, wedge holes, mortises, the heater well.

## How each change moved the price

| Design | Box, weight | Shipping | Total with tax |
|---|---|---|---|
| Ø 90 round top, 66 cm frame, 130 mm legs | 95 × 95 cm | $199.07 | $610.93 |
| 86 cm square top, deck with windows | 91 × 91 cm, 18.9 kg | free | $399.46 |
| Frame widened to 78 cm, bigger deck windows, windows in the legs | 91 × 91 cm, 18.5 kg | free | $455.11 |
| My first leg sketch (haunched legs, no leg windows) | 91 × 91 cm, 17.7 kg | free | $426.10 |
| My second leg sketch (slim legs) | 91 × 91 cm, 16.8 kg | free | $419.71 |
| Notched H deck, one wedge shape, crush ribs, foot relief | 91 × 91 cm, 16.6 kg | free | $396.38 |
| Rounded notch corners (**ordered**) | 91 × 91 cm, 16.6 kg | free | **$395.73** |

The very first quote, before shipping, was $346.40 for the Ø 90 round design. The 78 cm frame jumped the
price because every window is extra cutting.

## What I learned from the cart

**Shipping is set by one box.** The cart packs the whole order into one box about 5 cm bigger than the
largest part, and charges by that box. I tested it by swapping only the top file:

| Top | Box | Shipping |
|---|---|---|
| Ø 900 | 95 × 95 × 18 cm | $199.07 |
| Ø 870 | 92 × 92 × 18 cm | $195.38 |
| Ø 860 | 91 × 91 × 18 cm | **free** |
| Ø 800 | 85 × 85 × 18 cm | **free** |

- Free shipping stops between a 91 and a 92 cm box, about 36". So the top can be at most about 86 cm.
- The published "length + girth ≤ 108"" rule isn't what the cart uses. The free 85 cm box is already about 115".
- **Weight matters too.** Free shipping also needs the order under about 20 kg. A square 860 top with the
  first frame came to 20.4 kg and cost $195.38 to ship. Windows in the deck brought it to 18.9 kg, and it
  shipped free. (My first probe got the weights wrong, because the cart had counted the leg plates once.)

**The price is mostly cutting.** I put test shapes into a separate quote to see how the price is built. One
300 × 300 square on its own costs $83.18, so every order carries a big fixed share. Adding shapes one at a
time (totals from $119 to $232) fits this model, which `kotatsu/price.py` used until November 2026:

    each part ≈ $101 per m² of wood + $15.25 per metre of cutting + about $0.20 per hole
    order total ≈ 11.25 × (sum of the parts) ^ 0.551

(Superseded in November 2026: material goes by the bounding box, see above. The conclusions about windows
below were right for the wrong reason.)

With it I predicted the real orders to within 15 cents. What I learned from it:
- **Cutting is about 77 % of the cost.** At this order size, one more metre of cutting adds about $5.40, and
  one more m² of wood about $36. A window costs more in cutting than it saves in wood, but opening it out to
  the edge as a notch saves money.
- **There's no per-file fee.** Merging the two wedge shapes into one was tidier, but saved almost nothing.
- **Quantity helps.** A leg plate cost $24.03 on its own, and $16.10 each once all 8 were in the order.
- **You don't need to lay out the sheets.** uMake arranges the parts itself.
- **There are no pockets.** A shape on a pocket layer came back priced as a hole cut right through. The
  "additional processes" are only custom instructions, bending, brushed finish and paint.

## Checkout
Cart → **Confirm Order** → accept the tolerance guide (**Proceed**) → a message shown on *every* customer
order: "Please note that this is not the final price. One of our representatives will reach out to you to
confirm and finalize your order." → **Ok** places the order. You don't pay at that step: payment comes after
uMake confirms. So the order goes in online, but uMake gets in touch once.

## Still to check
**The thickness (v2).** The joints accept 14.1–15.7 mm of uMake's "15mm" Baltic birch (TODO-verify when it arrives;
Windsor Plywood's 15 mm measures 15.0 ± 0.1). Over 15.7 mm the 16 mm head slots and mortises get tight. The crush
ribs and wedges absorb some of that, and sanding does the rest. (v1, "19mm": 17.0–18.9 mm.)
