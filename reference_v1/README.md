# Distributed driver with line-embedded CTLEs, flip-chipped on a travelling-wave MZM

106.25 GBd PAM4, O-band. EIC in IHP SG13G2, PIC in a generic 220 nm SOI process, joined by 95 copper pillars.

| File | What it is |
|---|---|
| `layout/out/eic_fill.gds` | **EIC**, with fill (5.76 x 0.59 mm). `eic.gds` is the same without fill, `eic.cdl` the LVS netlist |
| `layout/out/pic.gds` | **PIC** (7.34 x 0.99 mm) |
| `layout/out/assembly.gds` | PIC with the flipped EIC pillars and top metal on top |
| `docs/` | pictures, response and eye |

## Architecture
1. **Head**: 7 cascode cells (3 to 9 HBT fingers) set the swing. Their collector line is the tapered electrode on the PIC, one pillar per cell and side.
2. **Modulator**: 3.50 mm of PN junction in 76 segments with T-stubs, lightly doped (0.27 x reference), anode bus biased at +1.7 V so the junction works at about 1.4 V reverse. The guide is a partial-etch rib from end to end.
3. **4 CTLE stations along the junction**. Each reads the wave from the electrode itself (AC-coupled from the opposite rail) and puts back high-frequency current only: split tails, emitters joined through R-C, so no low-frequency gain.
4. **Station matching**: the implants are skipped for two T-stub periods (100 um) under each station, to make room for the station's own capacitance. Spacing shrinks steadily (1201 / 1029 / 858 / 686 um); equal spacing forms a grating with a dip near 40 GHz.
5. **IREFK pin** sets the strength of all CTLEs, from off to full.

## Results (transistor level, as-drawn values, 60 C)
TDECQ: independent 802.3dj-draft implementation (15-tap FFE + 1-tap DFE). OMA is relative to the on-chip laser power and includes 2.22 dB junction and arm loss. A further 0.94 dB (estimated) of routing and MMI loss, and the fibre coupling, are not included.

| | TDECQ | OMA | ER | OMA - TDECQ |
|---|---|---|---|---|
| CTLEs on, low-TDECQ Tx taps (c-1 = -0.25) | 1.14 dB | -5.60 dB | 4.1 dB | -6.74 dB |
| CTLEs on, high-OMA Tx taps (c-1 = -0.20) | 1.74 dB | -4.80 dB | 5.1 dB | **-6.54 dB** |
| CTLEs off, low-TDECQ taps | 1.05 dB | -5.87 dB | 3.8 dB | -6.92 dB |

Response at 53 GHz, relative to 1 GHz: -4.1 dB with the CTLEs on, -5.5 dB off; flat within about 0.6 dB from 5 to 35 GHz with them on, 3.3 dB ripple over 5 to 53 GHz. Power 568 mW, S11 -11.7 dB to 53 GHz.
Cells-first design without CTLEs at the same 120 mA (simulated only, not laid out): TDECQ 0.32 dB, OMA - TDECQ -6.48 dB.

Corners (`results/corners.txt`, 17 cases, faster receiver that reads 0.1 to 0.2 dB high): TDECQ 1.28 to 1.78 dB, ER 3.7 dB or more. Lowest OMA - TDECQ: slow corner (hot, slow HBT, R and C +10 %, low supplies), -7.59 dB.

Stability: 12 pulse-response cases decay, including the fast corner with 1.4 x CTLE bias and with an 8 pH base loop plus 5 pH shared ground. Supply inductance was **not** covered for this version (the run did not converge).

## Supplies
| Pin | Value | |
|---|---|---|
| VTT | 4.59 V, about 116 mA | through the terminations on the PIC |
| VCAS | 2.35 V | |
| VBB | 1.6 V | |
| VA | +1.7 V | anode bus |
| IREF, IREFK | 2.5 mA each | head, CTLE strength |

Bring VTT up before VCAS. Without VTT the cascodes back-drive the supply. With the driver unbiased the collectors rise to VTT.

## Checks
- EIC: LVS against `eic.cdl`; IHP KLayout DRC on the filled GDS. See the status line below.
- PIC: generic width / space / enclosure rules and a net check, not a foundry deck.
- All 95 pillars land on their pads.

DRC status: 0 violations on the final filled GDS in all main-deck tables, density included. Metal1 to Metal5 rules ran on overlapping 740 um windows (`layout/drc_win.py`), the rest on the full chip (`layout/drc_full.sh`, `drc_tail.sh`). Antenna rules and the optional `sg13g2_maximal` set were not run.

## Assumptions and what is not verified
- Junction: 300 mm O-band device of arXiv 2611.35453, scaled for doping (C and efficiency as the root of doping, loss and conductance linearly). The gain from the +1.7 V anode bias rests on its efficiency-versus-voltage curve.
- Electrode, pads, pillars (16 pH per side) and risers come from 2-D field solutions and hand estimates. No 3-D EM and no parasitic extraction of the cells yet.
- MMI couplers are a 2-D effective-index design. Silicon resistors assume 60 ohm/sq.
- Drive: 0.9 Vppd peak from a 55 GHz SerDes, Tx taps in `results/tx.json`.
- Peak VCE of the cascode is about 2.5 V (2.7 V with the CTLEs off), at or above BVCEO; it relies on the low base impedance.

## Rebuild
`layout/eic.py`, `layout/pic.py` (both read `layout/design.json`), `layout/fill.sh`, `layout/verify.sh` (LVS), `layout/drc_win.py` + `layout/drc_full.sh` (DRC), `layout/picdrc.py`; `sim/final.py nominal|corners|boost`, `sim/off2.py`, `sim/stab.py asbuilt`. The earlier cells-first layout is in `reference_endfed/`; it oscillated in the fast corner with 3 ohm in the cascode base and is kept for reference only.
