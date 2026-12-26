# Distributed driver with line-embedded CTLEs, flip-chipped on an undercut travelling-wave MZM

106.25 GBd PAM4, O-band. Version 4. EIC in IHP SG13G2, PIC in a generic 220 nm SOI process with a graded lateral junction and substrate undercut, joined by 95 copper micro-pillars (20 um, 15 um gap).

| File | What it is |
|---|---|
| `layout/out/eic_fill.gds` | **EIC**, with fill (6.70 x 0.59 mm). `eic.gds` is the same without fill, `eic.cdl` the LVS netlist |
| `layout/out/pic.gds` | **PIC** (10.08 x 1.21 mm) |
| `layout/out/assembly.gds` | PIC with the flipped EIC pillars and top metal on top |
| `docs/` | layout pictures, junction, figure of merit, response and eye, `loss_proposal.md` (component losses, approved) |

## Architecture
1. **Head**: 8 class-AB cascode cells (3 to 8 input fingers, 121 mA quiescent). No tail current sources: each emitter goes through its resistor straight to ground, so a cell can supply about 3 x its bias current at a peak. A 2-finger replica mirror sets the base bias (0.94 V) through the input termination. In each cell two 1.1 fF crossed capacitors (Metal3 under Metal4, base to the opposite collector) cancel the base-to-collector capacitance.
2. **Modulator**: 5.71 mm of junction in 127 T-stub periods of 50 um, anode bus at +1.70 V, about 1.5 V reverse bias.
3. **4 CTLE stations** along the junction (17 mA) return high-frequency current only. Spacing 1560 / 1190 / 381 / 1405 um. Pin IREFK sets their strength.
4. **Undercut**: 28 cavities under the electrode, 83 % of its open length, now also between the head pillars.
5. **Collector supply**: 24 um lead per side from the rail at head cell 4 to pads CP0 / CN0. An external broadband choke feeds 3.3 V there. The terminations no longer carry DC.

## What changed from version 3
| Change | Why |
|---|---|
| Class-AB head, no tail sources or snubbers | the class-A cells were fully switched at the peaks; clipping cost OMA |
| Crossed neutralising capacitors, 1.1 fF per 8-finger cell | more bandwidth. Kept small on purpose: 1.7 fF tied to the collector rings at 99 GHz in the fast corner |
| 0.24 mm more junction, positions, widths and terminations re-tuned at transistor level | |

Version 3 (class A) is complete and checked in `reference_v3/`.

## Junction (implant mask edges measured from the rib centre, N side towards the rail)
Rib 420 nm in 220 nm silicon. Slab 90 nm next to the rib, 150 nm from 0.55 um, full height from 1.60 um off the rib edge.

| Implant | Step | Dose (cm-2) | Mask |
|---|---|---|---|
| P body, B 40 keV | before rib etch | 3.5e12 | up to +0.14 um |
| N body, P 140 keV | before rib etch | 5.3e12 | from +0.03 um |
| P+, B 10 keV | after | 1.7e13 | beyond -0.30 um |
| N+, P 30 keV | after | 1.7e13 | beyond +0.46 um |
| P++ / N++ | after | 2e15 | beyond 0.95 um |

At 1.55 V: VpiL 2.87 V cm, 2.05 dB/cm from the doping, 90 fF/mm, 5.9 ohm mm. Calibrated to arXiv 2611.35453. DEVSIM + femwell agree with the solver used here within 5 % (before calibration). `docs/junction_fom.html` compares it with L- and Z-shaped junctions.

## Results (transistor level, as-drawn values, 60 C)
TDECQ: independent 802.3dj-draft implementation (15-tap FFE + 1-tap DFE). OMA is relative to the on-chip laser power and includes 1.52 dB junction and arm loss. The other passive losses are in the second table.

| Tx pre-cursor tap | TDECQ | OMA | ER | OMA - TDECQ | version 3 at a similar TDECQ |
|---|---|---|---|---|---|
| -0.16 | 2.23 dB | -2.10 dB | 13.2 dB | -4.33 dB | -4.51 dB (2.13) |
| **-0.196** | **1.84 dB** | **-2.40 dB** | 11.0 dB | **-4.24 dB** | -4.53 dB (1.86) |
| -0.24 | 1.50 dB | -2.88 dB | 8.8 dB | -4.38 dB | -4.65 dB (1.52) |
| -0.28 | 1.20 dB | -3.48 dB | 7.0 dB | -4.68 dB | -4.85 dB (1.19) |
| -0.32 | 0.89 dB | -4.28 dB | 5.5 dB | -5.17 dB | -5.14 dB (0.83) |
| -0.196, CTLEs off | 2.09 dB | -2.39 dB | 11.1 dB | -4.49 dB | -4.88 dB |
| -0.196, no undercut | 2.00 dB | -2.53 dB | 9.9 dB | -4.53 dB | -5.15 dB |

### With all passive losses (approved values)
On-chip 1.86 dB in total: junction and arms 1.52, routing guides 0.10, 1x2 splitter 0.10, 2x2 combiner 0.10, rib / strip transitions 0.04. Fibre edge couplers 1.0 dB each. These losses do not change TDECQ or the best settings, only OMA.

| Tx pre-cursor tap | TDECQ | OMA, modulator only | OMA - TDECQ, modulator only | OMA - TDECQ, on chip | OMA - TDECQ, fibre to fibre |
|---|---|---|---|---|---|
| -0.16 | 2.23 dB | -2.10 dB | -4.33 dB | **-4.67 dB** | -6.67 dB |
| -0.196 | 1.84 dB | -2.40 dB | -4.24 dB | **-4.58 dB** | -6.58 dB |
| -0.24 | 1.50 dB | -2.88 dB | -4.38 dB | **-4.72 dB** | -6.72 dB |
| -0.28 | 1.20 dB | -3.48 dB | -4.68 dB | **-5.02 dB** | -7.02 dB |
| -0.32 | 0.89 dB | -4.28 dB | -5.17 dB | **-5.51 dB** | -7.51 dB |
| CTLE off | 2.09 dB | -2.39 dB | -4.49 dB | **-4.83 dB** | -6.83 dB |
| no undercut | 2.00 dB | -2.53 dB | -4.53 dB | **-4.87 dB** | -6.87 dB |

The gain over version 3 is 0.29 dB at the best setting and shrinks to nothing near 0.9 dB TDECQ.
Supply current 137 mA quiescent, 142 mA with data (about 485 mW), S11 -13.0 dB to 53 GHz, response -4.9 dB at 53 GHz. Two data patterns the design was not tuned on: -4.19 and -4.23 dB. With the drawn bias mirror instead of an ideal source: -4.24 dB.

Corners (`results/v4_corners.json`, 16 cases, bias current trimmed to 121 mA, fixed transmitter settings): OMA - TDECQ -4.04 to -4.85 dB, TDECQ 1.75 to 2.12 dB, except the fast corner, which overdrives the modulator (TDECQ 2.67 dB, -4.77 dB). 15 % less transmitter swing there gives 1.74 dB and -4.24 dB.
With a fixed reference current the head draws 105 mA at 0 C and 132 mA at 100 C; the eye changes by less than 0.05 dB against the trimmed case.

Stability (`results/stability_v4.txt`, 30 pulse cases, `sim/stabab.py asbuilt`): all ring down. The rule is the fast corner with 1.3 x the estimated base-loop inductance (and 1.15 x the crossed capacitor), and the typical corner with 1.6 x. Fast corner with 1.6 x still decays, slowly (0.35 mV at 0.8 ns, 0.012 mV at 1.5 ns). **This margin is smaller than in version 3**, so a 3-D EM simulation of one head cell is needed before tape-out.

## Supplies
| Pin | Value | |
|---|---|---|
| CP0, CN0 | 3.3 V, 71 mA each with data | through an external broadband choke (about 1 uH conical coil plus a low-frequency inductor) |
| VTT | 3.3 V, no DC current | AC return of the terminations; decouple it next to the pads |
| VCAS | 2.35 V, about 8 mA | |
| VBB | 1.6 V | |
| VA | +1.70 V | anode bus |
| IREF | 2.14 mA | head bias (replica mirror); trim it for 121 mA in the head |
| IREFK | 2.5 mA | CTLE strength |
| INP, INN | AC coupled | the chip sets 0.94 V on the inputs |

Bring the collector supply up before VCAS. The low-frequency corner is set by the choke.

## Undercut in the GDS
- Layer 48/0: openings through the oxide stack and BOX, in two rows on each side of the arms, between the T-stubs and outside the rails. Also beside the heaters.
- Layer 49/0: resulting cavity for a 40 um isotropic silicon etch (information only).
- Longest cavity 299 um. At least 34 um of silicon between cavities, at least 18 um from any pillar.

## Checks
- **LVS** (`layout/verify.sh eic_fill.gds lvs`): the filled file matches `eic.cdl` in flat and hierarchical mode.
- **DRC** on the filled file, official IHP decks: 0 violations except `Padc.a` and `Padc.c` (20 um pillar where the rule asks for 35 um; needs a waiver). Density 0, antenna 0. Metal1 to Metal5 rules run on overlapping 740 um windows (`layout/drc_win.py`), the rest on the full chip (`drc_full.sh`, `drc_dens.sh`, `drc_ant.sh`). The optional `sg13g2_maximal` deck was not run; its backside-etch spacing rules are checked by `layout/lbecheck.py`: 0.
- **Fill over resistors**: the PDK fill macro reads the PolyRes layer but does not exclude it, so dummy Activ and GatPoly landed on 13 salicided resistors. DRC does not flag this. `eic.py` now draws no-fill zones over every resistor. Version 2 (`reference_v2/`) still has the fault on 10 resistors: do not use its filled file.
- **Slit in the Metal3 ground mesh** (0.6 um, near x = 2.6 mm): works round a fault in KLayout 0.30.14, which fills holes of the one-piece mesh and then reports a false short in flat LVS. Metal2 and Metal4 tie both sides.
- **PIC**: generic width / space / enclosure rules, undercut clearances, implant overlap and a net check: 0 violations. Not a foundry deck.
- All 95 pillars land on their pads.

## Assumptions and what is not verified
- Undoped guide 0.5 dB/cm. The implant recipe is simulated with table ranges and Gaussian profiles, not a process simulator.
- Undercut: 2-D electrostatics only. Membrane strength, stress, and flip-chip load next to the cavities are not analysed.
- Electrode, pads, pillars (8 pH per side) and risers come from 2-D field solutions and hand estimates. No 3-D EM and no parasitic extraction of the cells yet. This is the largest open risk, for the bandwidth and for the stability margin.
- 20 um pillars break the PDK pad rules Padc.a and Padc.c (35 um pillar, 7.5 um enclosure). They need a waiver and a packaging house that offers them.
- Backside etch windows cover 89 % of the open electrode; the model assumes 100 %. Handling and flip-chip load on the thinned areas are not analysed.
- The choke is a lumped model (1 uH, 1 kohm, 8 fF behind a 0.3 nH, 45 fF lead). Catalogue conical coils are specified to 40 to 50 GHz.
- The 0.10 dB splitter and combiner are an assumption for adiabatic or shape-optimised parts. The GDS still draws 2-D effective-index MMIs as placeholders: replace them, the edge couplers and the wide guides with foundry components. Silicon resistors assume 60 ohm/sq.
- Drive: 0.9 Vppd peak from a 55 GHz SerDes with a 4 x 4 level table (up to 6 % of the outer level). Settings in `results/tx.json`.
- Peak VCE of the cascode is 2.87 V (3.08 V in the worst corner; version 3: 2.76 and 2.91 V), above BVCEO; it relies on the low base impedance.
- The crossed capacitors are plain metal overlaps from a 2-D field solution (`sim/cx2d.py`); LVS does not see them.

## Rebuild
`results/P5d.json` copied to `layout/design.json` (optimiser: `sim/polish3.py`), `layout/eic.py`, `layout/pic.py` (both read `layout/design.json`), `layout/fill.sh`, `layout/verify.sh` (LVS), `layout/drc_win.py` + `layout/drc_full.sh` (DRC), `layout/picdrc.py`; `sim/v4chk.py asbuilt nominal|corners|pattern|mirror`, `sim/tapscan.py`, `sim/stabab.py asbuilt`. Junction: `junction/family.py`, `draw.py`, `verify_recipe.py`, `table.py`, `fomfig.py`. Undercut: `em/undercut_real.py`; T-stubs: `em/tstub.py`. Transmitter training: `sim/lut.py`, check on other patterns `sim/patcheck.py`; margin: `sim/margin.py`, `lsup.py`, `stablong.py`. Version 3 (class-A head) is in `reference_v3/`, version 2 (35 um pillars, 4.78 V) is in `reference_v2/`, version 1 (no undercut, reference junction, 120 mA) in `reference_v1/`. The earlier cells-first layout is in `reference_endfed/`; it oscillated in the fast corner with 3 ohm in the cascode base and is kept for reference only.

Note: all results above use a 55 GHz SerDes. The scripts in sim/ now default to 70 GHz and to the version 5 junction; to reproduce these numbers set FTX=55e9 and JFAM to the full path of reference_v4/junction/family.json. With 70 GHz this version gives -4.10 dB.
