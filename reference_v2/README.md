# Distributed driver with line-embedded CTLEs, flip-chipped on an undercut travelling-wave MZM

106.25 GBd PAM4, O-band. EIC in IHP SG13G2, PIC in a generic 220 nm SOI process with a graded lateral junction and substrate undercut, joined by 95 copper pillars.

| File | What it is |
|---|---|
| `layout/out/eic_fill.gds` | **EIC**, with fill (6.23 x 0.59 mm). `eic.gds` is the same without fill, `eic.cdl` the LVS netlist |
| `layout/out/pic.gds` | **PIC** (8.55 x 0.99 mm) |
| `layout/out/assembly.gds` | PIC with the flipped EIC pillars and top metal on top |
| `docs/` | layout pictures, junction, figure of merit, response and eye |

## Architecture
1. **Head**: 7 cascode cells (5 to 10 HBT fingers, 133 mA) set the swing on the tapered electrode, one pillar per cell and side.
2. **Modulator**: 4.37 mm of junction in 95 T-stub periods of 50 um, anode bus at +1.65 V, about 1.5 V reverse bias.
3. **4 CTLE stations** along the junction (17 mA) return high-frequency current only. Spacing 1303 / 985 / 757 / 1200 um. Pin IREFK sets their strength.
4. **Undercut**: 16 cavities under the electrode, 84 % of its open length. Silicon stays under every pillar and between cavities.

## Junction (implant mask edges measured from the rib centre, N side towards the rail)
Rib 420 nm in 220 nm silicon. Slab 90 nm next to the rib, 150 nm from 0.55 um, full height from 1.60 um off the rib edge.

| Implant | Step | Dose (cm-2) | Mask |
|---|---|---|---|
| P body, B 40 keV | before rib etch | 4.2e12 | up to +0.14 um |
| N body, P 140 keV | before rib etch | 6.3e12 | from +0.03 um |
| P+, B 10 keV | after | 1.7e13 | beyond -0.30 um |
| N+, P 30 keV | after | 1.7e13 | beyond +0.46 um |
| P++ / N++ | after | 2e15 | beyond 0.95 um |

At 1.4 V: VpiL 2.58 V cm, 2.5 dB/cm, 101 fF/mm, 5.6 ohm mm. Calibrated to arXiv 2611.35453. DEVSIM + femwell agree with the solver used here within 5 % (before calibration). `docs/junction_fom.html` compares it with L- and Z-shaped junctions.

## Results (transistor level, as-drawn values, 60 C)
TDECQ: independent 802.3dj-draft implementation (15-tap FFE + 1-tap DFE). OMA is relative to the on-chip laser power and includes 1.34 dB junction and arm loss. A further 0.75 dB (estimated) of routing and MMI loss, and the fibre coupling, are not included.

| Tx pre-cursor tap | TDECQ | OMA | ER | OMA - TDECQ |
|---|---|---|---|---|
| -0.185 | 2.15 dB | -2.98 dB | 7.2 dB | **-5.13 dB** |
| -0.26 | 1.58 dB | -3.80 dB | 5.5 dB | -5.38 dB |
| -0.30 | 1.12 dB | -4.55 dB | 4.5 dB | -5.66 dB |
| -0.34 | 0.72 dB | -5.51 dB | 3.5 dB | -6.23 dB |
| -0.20, CTLEs off | 2.31 dB | -3.09 dB | 6.9 dB | -5.40 dB |
| -0.20, no undercut | 2.27 dB | -3.13 dB | 6.7 dB | -5.40 dB |

Previous version: -6.54 dB. About 0.5 dB of the improvement comes from assuming 0.5 instead of 2 dB/cm undoped loss.
Power 729 mW (568 mW before), S11 -12.4 dB to 53 GHz, response -6.2 dB at 53 GHz.

Corners (`results/corners.txt`, 17 cases, fixed Tx taps, faster receiver that reads 0.1 to 0.2 dB high): TDECQ 2.25 to 2.94 dB in 16 of them, OMA - TDECQ -6.25 dB or better. The fast corner (cold, fast HBT, R and C -10 %, high supplies) overdrives the modulator: 3.4 to 4.1 dB, back to 2.0 dB with the pre-cursor tap at -0.27. The transmitter taps must therefore be set per part.

Stability: 12 pulse-response cases decay, including the fast corner with 1.4 x CTLE bias and with an 8 pH base loop plus 5 pH shared ground. The last one needed 14 ohm (per 6 fingers) in the head bases, which costs 0.2 dB; it is the least damped (84 GHz). Supply inductance was **not** covered.

## Supplies
| Pin | Value | |
|---|---|---|
| VTT | 4.78 V, about 149 mA | through the terminations on the PIC |
| VCAS | 2.35 V | |
| VBB | 1.6 V | |
| VA | +1.65 V | anode bus |
| IREF, IREFK | 2.5 mA each | head, CTLE strength |

Bring VTT up before VCAS. Without VTT the cascodes back-drive the supply. With the driver unbiased the collectors rise to VTT.

## Undercut in the GDS
- Layer 48/0: openings through the oxide stack and BOX, in two rows on each side of the arms, between the T-stubs and outside the rails. Also beside the heaters.
- Layer 49/0: resulting cavity for a 40 um isotropic silicon etch (information only).
- Longest cavity 310 um. At least 34 um of silicon between cavities, at least 18 um from any pillar.

## Checks
- EIC: LVS against `eic.cdl` matches. IHP KLayout DRC on the filled GDS: 0 violations, density included. Metal1 to Metal5 rules ran on overlapping 740 um windows (`layout/drc_win.py`), the rest on the full chip (`layout/drc_full.sh`, `drc_dens.sh`). Antenna rules and the optional `sg13g2_maximal` set were not run.
- PIC: generic width / space / enclosure rules, undercut clearances, implant overlap and a net check: 0 violations. Not a foundry deck.
- All 95 pillars land on their pads.

## Assumptions and what is not verified
- Undoped guide 0.5 dB/cm. The implant recipe is simulated with table ranges and Gaussian profiles, not a process simulator.
- Undercut: 2-D electrostatics only. Membrane strength, stress, and flip-chip load next to the cavities are not analysed.
- Electrode, pads, pillars (16 pH per side) and risers come from 2-D field solutions and hand estimates. No 3-D EM and no parasitic extraction of the cells yet.
- MMI couplers are a 2-D effective-index design. Silicon resistors assume 60 ohm/sq.
- Drive: 0.9 Vppd peak from a 55 GHz SerDes that can also shift the two inner PAM4 levels by about 3 %. Settings in `results/tx.json`.
- Peak VCE of the cascode is about 2.8 V, above BVCEO; it relies on the low base impedance.

## Rebuild
`layout/mk2.py results/D_uf3.json`, `layout/eic.py`, `layout/pic.py` (both read `layout/design.json`), `layout/fill.sh`, `layout/verify.sh` (LVS), `layout/drc_win.py` + `layout/drc_full.sh` (DRC), `layout/picdrc.py`; `sim/final.py nominal|corners|boost`, `sim/tapscan.py`, `sim/stab.py asbuilt`. Junction: `junction/family.py`, `draw.py`, `verify_recipe.py`, `table.py`, `fomfig.py`. Undercut: `em/undercut_real.py`; T-stubs: `em/tstub.py`. The previous version (no undercut, reference junction, 120 mA) is in `reference_v1/`. The earlier cells-first layout is in `reference_endfed/`; it oscillated in the fast corner with 3 ohm in the cascode base and is kept for reference only.
