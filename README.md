# Distributed driver with line-embedded CTLEs, flip-chipped on an undercut travelling-wave MZM

106.25 GBd PAM4, O-band. **Version 6.** EIC in IHP SG13G2, PIC in a generic 220 nm SOI process with a lateral junction and substrate undercut, joined by 95 copper micro-pillars (20 um, 15 um gap). A lithium tantalate PIC for the version 5 driver chip is in `ltoi/` (-2.74 dB, 18.4 mm long). Both are compared in [docs/design_comparison.md](docs/design_comparison.md).

[![Driver chip bonded to the photonic chip, light-input end](docs/renders/hero_bonded.jpg)](render/hero_bonded_v6.png)

**relOMA - TDECQ -4.89 dB** (TDECQ 1.97 dB, relOMA -2.92 dB, ER 10.2 dB) over the full SSPRQ pattern at about 485 mW, simulated at transistor level with a 70 GHz SerDes and **an assumed 6 dB/cm of waveguide loss in the modulator**. Both chips are drawn and checked as GDS; nothing has been fabricated. See [what is not verified](#assumptions-and-what-is-not-verified).

| | |
|---|---|
| [![Undercut](docs/renders/undercut.jpg)](render/undercut_v6.png) | [![Transistors](docs/renders/hbt.jpg)](render/hbt_v6.png) |
| **Undercut.** The PIC sawn through one 40 um deep cavity: T-stub electrode and waveguides over etched silicon, driver chip behind | **Transistors of one head cell**, seen from the back with the silicon taken off. Glowing: emitters (long: cascode, short: input). Teal: active silicon. Pink: polysilicon resistors |
| [![Pillars](docs/renders/bond.jpg)](render/bond_v6.png) | [![Far end](docs/renders/end_bonded.jpg)](render/end_bonded_v6.png) |
| **Copper pillars** in the 15 um gap, input end | **Far end.** The driver chip stops, the modulator runs on over its undercut cavities |

Built from the GDS shapes with the real layer heights (`render/scene.py`). The light is drawn wider than the guides, and the wide shots leave out the lower-metal ground planes of the driver. Click a picture for full size.

## Files

| File | What it is |
|---|---|
| `layout/out/eic_fill.gds` | **EIC**, with fill (5.58 x 0.59 mm). `eic.gds` is the same without fill, `eic.cdl` the LVS netlist |
| `layout/out/pic.gds` | **PIC** (7.26 x 1.21 mm) |
| `layout/out/assembly.gds` | PIC with the flipped EIC pillars and top metal on top |
| `docs/` | layout pictures, junction, response, eye diagrams, [comparison with lithium tantalate](docs/design_comparison.md), [component losses](docs/loss_proposal.md). `junction_fom.html` is the earlier study of lateral, L- and Z-shaped doping |
| `render/` | full-size 3-D renders and their script. Besides the ones above: `cell_v6.png` (whole head cell), `hero_v6.png` and `end_v6.png` (chips lifted apart) |
| `sim/`, `junction/`, `em/` | driver and link simulation, junction design, electrode field solutions. Outputs in `results/` and `data/` |

## What changed from version 5
**The current design is the one with the lower extinction ratio.** Giving up 2 dB of ER gained 0.22 dB of relOMA - TDECQ at the same assumed loss. All three rows are on the full SSPRQ pattern with an 11 uH supply choke.

| Design | Assumed loss | Junction | ER | TDECQ | relOMA | relOMA - TDECQ |
|---|---|---|---|---|---|---|
| Version 5 (`reference_v5/`) | 1.55 dB/cm | 5.66 mm | 12.7 dB | 2.06 dB | -1.41 dB | -3.47 dB |
| Version 6 before the ER trade: new PIC on the version 5 driver chip (`reference_v6_v5driver/`) | 6 dB/cm | 4.19 mm | 12.2 dB | 1.99 dB | -3.11 dB | -5.11 dB |
| **Version 6, current: driver and PIC re-tuned together** | 6 dB/cm | 3.27 mm | **10.2 dB** | **1.97 dB** | **-2.92 dB** | **-4.89 dB** |

On the 183-symbol pattern used for optimisation the same three designs give -3.32, -4.97 and -4.78 dB (ER 13.7, 13.1 and 10.2 dB).

- **Loss assumption.** Version 5 used a calculated doping loss that no measurement supports. Version 6 assumes 6 dB/cm in the doped guide: 5.5 dB/cm from doping plus 0.5 dB/cm for the guide itself. It is paired with V pi L of 1.8 V cm for one arm, about 11 dB V. The 1.4 dB difference from version 5 comes from this assumption, not from the design.
- **Trading extinction ratio.** At 6 dB/cm the last part of the swing costs more in loss than it returns. The junction went from 4.19 to 3.27 mm and ER from 12.2 to 10.2 dB. Shortening the junction on the old driver chip made things worse (`sim/erscan.py`), because the line was tuned for the longer load; the gain only appears when both chips are re-tuned.
- **Going lower does not pay.** The search was allowed down to ER 3.8 dB and stayed near 10 dB. A quick sweep gave about 0.1 dB less at 3.0 mm (ER 8.2 dB) and 0.6 dB less at 2.1 mm (ER 5.6 dB) (`sim/erscan2.py`, 183-symbol pattern).

## Architecture
1. **Head**: 8 class-AB cascode cells (3 to 8 input fingers, 119 mA quiescent), emitters through resistors to ground, base bias (0.93 V) from a 2-finger replica mirror. Crossed capacitors: Metal3 plate under the Metal4 base strap, then a 0.6 um Metal5 wire to the pillar pad of the other rail (1.20 fF per 8-finger cell; version 5: 1.31 fF).
2. **Modulator**: 3.27 mm of junction in 71 T-stub periods of 50 um, anode bus at +2.02 V, about 1.2 V reverse bias. The junction voltage stays between 0 and 2.4 V with data, and goes at most 0.08 V forward in the strongest corners.
3. **4 CTLE stations** along the junction (17 mA). Spacing 1149 / 1054 / 385 / 887 um. Pin IREFK sets their strength.
4. **Undercut**: 19 cavities under the electrode, 82 % of its open length.
5. **Collector supply**: 3.3 V through an external broadband choke of at least 10 uH per side at pads CP0 / CN0.

## Eye diagrams (106.25 GBd PAM4, 70 GHz SerDes)
| Driver output | Modulator output | Reference receiver |
|---|---|---|
| ![Driver output eye](docs/eye_driver.png) | ![Modulator output eye](docs/eye_modulator.png) | ![Reference receiver eye](docs/eye_receiver.png) |
| Voltage between the two rails at the last pillar pair of the head, 4.7 V peak to peak. The four CTLE stations add to it further along | Light at the modulator output over the light entering the modulated section | After the 4th-order Bessel filter, 15-tap FFE and 1-tap DFE of the TDECQ receiver. Green: the two sampling windows |

The first two eyes look partly closed on purpose: the transmitter pre-distorts the signal and the reference receiver equalises the rest. No noise is added. The eyes show the 183-symbol pattern. Script: `sim/eyes.py`.

## Response
![Electro-optic response](docs/response.png)

## Junction (implant mask edges measured from the rib centre, N side towards the rail)
Rib 420 nm in 220 nm silicon. Slab 70 nm next to the rib, 160 nm from 0.49 um, full height from 1.30 um off the rib edge.

| Implant | Step | Dose (cm-2) | Mask |
|---|---|---|---|
| P body, B 38 keV | before rib etch | 3.6e12 | up to +0.13 um |
| N body, P 104 keV | before rib etch | 1.08e13 | from +0.125 um |
| P+, B 10 keV | after | 1.4e13 | beyond -0.32 um |
| N+, P 30 keV | after | 9.6e12 | beyond +0.48 um |
| P++ / N++ | after | 2e15 | beyond 0.81 um |

![Net doping of the junction](docs/junction.png)

| One arm | Version 5 (1.4 V) | Version 6 (1.2 V) |
|---|---|---|
| V pi L | 2.4 V cm (calculated) | **1.8 V cm** (calculated) |
| Doping loss | 1.05 dB/cm (calculated) | **5.5 dB/cm (assumed)** |
| Loss including the 0.5 dB/cm guide x V pi L | 3.7 dB V | about 11 dB V |
| Capacitance | 99 fF/mm | about 136 fF/mm |
| Series resistance | 9.0 ohm mm | 6.9 ohm mm |

- **The masks are those of version 5; both body doses are doubled** (`junction/family6.json`). This brings V pi L close to published devices. The junction solver gives only about 2.5 dB/cm of doping loss for these doses, so the assumed 5.5 dB/cm is more than twice the calculated value.
- **Published devices**: silicon depletion junctions are mostly at 14 to 20 dB V. The IBM CMOS9WG O-band phase shifter (a process that moved to GlobalFoundries) is at 1.47 V cm and 10.2 dB/cm, 15 dB V (arXiv 1608.07563). About 11 dB V is therefore still better than most published results. relOMA drops by about 0.33 dB for each extra 1 dB/cm.
- V pi L is calibrated on one measured junction (arXiv 2611.35453). A test structure should confirm V pi L and loss together.
- Mask and dose sensitivity was only studied for version 5 (at most 0.17 dB for 25 nm mask error or 10 % dose).

## Results (transistor level, as-drawn values, 60 C, 70 GHz SerDes)
TDECQ: independent 802.3dj-draft implementation (15-tap FFE + 1-tap DFE). **relOMA** is the OMA divided by the power of the light entering the modulated section, in dB; it includes 2.00 dB junction and arm loss. "On chip" adds 0.34 dB of approved passive loss.

### Full SSPRQ
| Full SSPRQ, 65,535 symbols | Silicon version 6 | Tantalate |
|---|---|---|
| **relOMA - TDECQ, 11 uH supply choke** | **-4.89 dB** | **-2.74 dB** |
| TDECQ / relOMA / ER | 1.97 / -2.92 / 10.2 dB | 2.08 / -0.66 / 13.5 dB |
| relOMA - TDECQ, no baseline wander at all | -4.87 dB | -2.72 dB |
| relOMA - TDECQ, 4 uH choke | -5.01 dB | -2.83 dB |
| relOMA - TDECQ, 1 uH choke only | **-6.10 dB** | **-3.77 dB** |
| 183-symbol pattern, for comparison | -4.78 dB | -2.57 dB |

All 65,535 symbols go through the transistor-level transmitter (32 segments of 2,048 symbols with 200 symbols of lead-in, `sim/ssprq.py`); the receiver taps are found over the whole pattern. The low-frequency cut-off of the choke is applied to the joined result. The pattern follows the IEEE 802.3bs contribution that defined it ([anslow_01_0416_logic](https://grouper.ieee.org/groups/802/3/bs/public/adhoc/logic/apr28_16/anslow_01_0416_logic.pdf)); it was not compared with a reference file. AC coupling at the chip input and in the receiver is not included.

- **The supply choke must be at least 10 uH per side at 71 mA.** With the 1 uH broadband coil alone, baseline wander costs 1.2 dB.
- **Everything below uses the 183-symbol pattern** (155 symbols scored), like all optimisation. Expect about 0.1 dB worse on SSPRQ (0.15 dB with tantalate).

### 183-symbol pattern

| Tx pre-cursor tap | TDECQ | relOMA | ER | relOMA - TDECQ | relOMA - TDECQ, on chip |
|---|---|---|---|---|---|
| -0.16 | 1.95 dB | -2.84 dB | 10.8 dB | -4.79 dB | -5.13 dB |
| **-0.173** | **1.83 dB** | **-2.95 dB** | 10.2 dB | **-4.78 dB** | **-5.12 dB** |
| -0.24 | 1.24 dB | -3.78 dB | 7.3 dB | -5.02 dB | -5.36 dB |
| -0.28 | 0.87 dB | -4.49 dB | 5.8 dB | -5.36 dB | -5.70 dB |
| -0.32 | 0.58 dB | -5.38 dB | 4.5 dB | -5.96 dB | -6.30 dB |
| -0.173, CTLEs off | 2.01 dB | -2.98 dB | 10.0 dB | -4.98 dB | -5.32 dB |
| -0.173, no undercut | 1.83 dB | -3.07 dB | 9.4 dB | -4.91 dB | -5.25 dB |

- **55 GHz SerDes**, same settings: TDECQ 2.00 dB, -4.95 dB.
- **Unseen data patterns**: -4.68 and -4.74 dB.
- **Supply current** 135 mA quiescent, 142 mA with data (about 485 mW). S11 -12.7 dB to 53 GHz, response -5.7 dB at 53 GHz.
- **Corners** (`results/v6_corners_*.txt`, 16 cases, head current trimmed): -4.59 to -5.55 dB. The fast corner overdrives the modulator (TDECQ 2.90 dB, -5.55 dB); 15 % less transmitter swing gives 1.73 dB and -4.76 dB. With that trim the worst case is the slow corner, -5.41 dB.
- **Drawn bias mirror**, IREF 2.09 mA: -4.78 dB. With fixed IREF the head draws 102 mA at 0 C and 131 mA at 100 C; eyes -4.72 / -4.91 dB, slow -5.41, fast -5.25.
- **Terminations** (`results/v6_termq.txt`): +/-15 % costs at most 0.04 dB, so they are not made tunable.

Stability (`results/stability_v6.txt`, 30 kick tests): 29 pass. The other, a common-mode kick with 100 pH of supply inductance, still decays (0.026 mV at 0.8 ns, 0.011 mV at the end; limit 0.01 mV). Limit (`results/v6_stabedge.txt`, fast corner, base loops x1.3): the crossed capacitor may be 1.3 x its drawn value (0.04 mV left); at 1.6 x it rings. **The edge is steep, so a 3-D EM simulation of one head cell is needed before tape-out.**

## Supplies
| Pin | Value | |
|---|---|---|
| CP0, CN0 | 3.3 V, 71 mA each with data | through an external broadband choke: about 1 uH conical coil plus a low-frequency inductor of at least 10 uH in series |
| VTT | 3.3 V, no DC current | AC return of the terminations; decouple it next to the pads |
| VCAS | 2.35 V, about 8 mA | |
| VBB | 1.6 V | |
| VA | +2.02 V | anode bus (version 5: 1.85 V). 1.90 V keeps 0.1 V more reverse bias for 0.04 dB |
| IREF | 2.09 mA | head bias (replica mirror); trim it for 119 mA in the head |
| IREFK | 2.5 mA | CTLE strength |
| INP, INN | AC coupled | the chip sets 0.93 V on the inputs |

Bring the collector supply up before VCAS. The low-frequency corner is set by the choke.

## Undercut in the GDS
- Layer 48/0: openings through the oxide stack and BOX, between the T-stubs and outside the rails, and beside the heaters.
- Layer 49/0: resulting cavity for a 40 um isotropic silicon etch (information only). Longest cavity 294 um, at least 34 um of silicon between cavities, at least 18 um from any pillar.

![Openings, cavities, T-stubs and pillars in the layout](docs/undercut.png)

## Checks on the final files
- **LVS**, filled file, flat and hierarchical: match. LVS does not see the crossed capacitors.
- **DRC**, official IHP decks on the filled file: 0 violations except `Padc.a` (3895 markers) and `Padc.c` (7648): 20 um pillars where the rule asks for 35 um. They need a waiver. Density 0, antenna 0, backside-etch spacing 0. The optional `sg13g2_maximal` deck was not run.
- **PIC**: generic width / space / enclosure rules, undercut clearances, implant boundary and a net check: 0 violations. Not a foundry deck. The clearance from heavy contact doping to the guide was relaxed from 0.70 to 0.55 um; the junction model shows no added loss there.
- All 95 pillars land on their pads.

## Assumptions and what is not verified
- **6 dB/cm in the doped guide is an assumption, not a calculation or a measurement** (see the junction section). Undoped guide 0.5 dB/cm. Implants use table ranges and Gaussian profiles, not a process simulator.
- Electrode, pads, pillars (8 pH per side), risers and the crossed-capacitor wire (45 pH, 6 fF, 9 ohm) come from 2-D field solutions and hand estimates. No 3-D EM and no parasitic extraction of the cells. This is the largest open risk.
- Undercut: electrostatics only. Membrane strength, stress and flip-chip load are not analysed. The electrode model assumes the EIC substrate is fully etched away over the open electrode; the drawn windows leave some of it.
- The choke is a lumped model (1 uH, 1 kohm, 8 fF behind a 0.3 nH, 45 fF lead). The extra 10 uH for SSPRQ is an ideal inductor with 10 kohm in parallel.
- The 0.10 dB splitter and combiner assume adiabatic or shape-optimised parts. The GDS draws placeholders: replace them, the edge couplers and the wide guides with foundry components.
- Drive: 0.9 Vppd peak from a 70 GHz SerDes with a 4 x 4 level table. Settings in `results/tx.json`.
- Peak VCE of the cascode is 2.91 V (3.10 V in the worst corner), above BVCEO; it relies on the low base impedance.

## Rebuild
`results/E2.json`, rounded and with F2 = 0.92, is `layout/design.json` (optimiser: `sim/polish3.py`). Then `layout/eic.py`, `pic.py`, `fill.sh`, `verify.sh` (LVS), `drc_win.py`, `drc_full.sh`, `drc_ant.sh`, `drc_dens.sh`, `lbecheck.py`, `picdrc.py`. Electrical: `sim/v6run.sh` runs all checks (`v4chk.py`, `tapscan.py`, `stabab.py`, `eyes.py run v6`); then `stabedge.py`, `termq.py`, `vjcorner.py` (junction voltage), `eyes.py plot`, `figs.py` (response), `ssprq.py` (full test pattern, about 25 minutes for two designs; `BASE` selects an archived version); env `FTX` sets the SerDes bandwidth. Junction: `sim/jsurf.py` (link surface), `junction/optj3.py` (search), `family5.py` (recipe and dose family), `family6.json` (6 dB/cm), `draw.py` (picture). Render: `render/all.sh` (`scene.py` with Blender's Python).

Earlier versions: `reference_v6_v5driver/` (6 dB/cm on the version 5 driver chip), `reference_v5/` (1.05 dB/cm doping loss, 1.55 dB/cm with the guide; its driver chip is the one the tantalate PIC uses), `reference_v4/` (55 GHz SerDes, 90 nm slab), `reference_v3/` (class A), `reference_v2/`, `reference_v1/`, `reference_endfed/`. Do not use the filled GDS of version 2: fill lies over resistors.

Not in the repository (see `.gitignore`): run logs and the raw DRC and LVS databases. The scripts above recreate them.
