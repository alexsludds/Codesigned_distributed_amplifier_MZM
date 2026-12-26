# Distributed driver with line-embedded CTLEs, flip-chipped on an undercut travelling-wave MZM

106.25 GBd PAM4, O-band. **Version 5.** EIC in IHP SG13G2, PIC in a generic 220 nm SOI process with a lateral junction and substrate undercut, joined by 95 copper micro-pillars (20 um, 15 um gap). A lithium tantalate PIC for the same driver chip is in `../ltoi/` (18.4 mm long). Both are compared in [docs/design_comparison.md](../docs/design_comparison.md).

[![Driver chip bonded to the photonic chip, light-input end](docs/renders/hero_bonded.jpg)](docs/renders/hero_bonded_v5.png)

**relOMA - TDECQ -3.32 dB** (TDECQ 1.85 dB, relOMA -1.47 dB, ER 13.7 dB) at about 485 mW, simulated at transistor level with a 70 GHz SerDes on a 183-symbol pattern. Both chips are drawn and checked as GDS; nothing has been fabricated. See [what is not verified](#assumptions-and-what-is-not-verified).

**This version is an archive.** It is replaced by [version 6](../README.md), because its doping loss of 1.05 dB/cm is calculated and probably optimistic. Its driver chip is still the one the tantalate PIC uses. On the full SSPRQ pattern, run later, it gives **-3.47 dB** (TDECQ 2.06 dB, relOMA -1.41 dB, ER 12.7 dB) with an 11 uH supply choke per side, and -4.94 dB with the 1 uH coil alone. All other numbers on this page are for the 183-symbol pattern.

| | |
|---|---|
| [![Undercut](docs/renders/undercut.jpg)](docs/renders/undercut_v5.png) | [![Transistors](docs/renders/hbt.jpg)](docs/renders/hbt_v5.png) |
| **Undercut.** The PIC sawn through one 40 um deep cavity: T-stub electrode and waveguides over etched silicon, driver chip behind | **Transistors of one head cell**, seen from the back with the silicon taken off. Glowing: emitters (long: cascode, short: input). Teal: active silicon. Pink: polysilicon resistors |
| [![Pillars](docs/renders/bond.jpg)](docs/renders/bond_v5.png) | [![Far end](docs/renders/end_bonded.jpg)](docs/renders/end_bonded_v5.png) |
| **Copper pillars** in the 15 um gap, input end | **Far end.** The driver chip stops, the modulator runs on over its undercut cavities |

Built from the GDS shapes with the real layer heights (`../render/scene.py`). The light is drawn wider than the guides, and the wide shots leave out the lower-metal ground planes of the driver. Click a picture for full size.

## Files

| File | What it is |
|---|---|
| `eic_fill.gds` | **EIC**, with fill (6.67 x 0.59 mm). `eic.gds` is the same without fill, `eic.cdl` the LVS netlist |
| `pic.gds` | **PIC** (9.89 x 1.21 mm) |
| `assembly.gds` | PIC with the flipped EIC pillars and top metal on top |
| `docs/` | layout pictures, junction, response, eye diagrams, 3-D renders in `docs/renders/` |
| `design.json`, `tx.json`, `eic.json`, `pic.json`, `family5.json` | design values, transmitter settings, as-drawn values, junction |
| `eic.py`, `pic.py`, `picdrc.py`, `results/` | layout generators and simulation outputs of this version. The shared scripts are in `../sim/`, `../junction/`, `../layout/` and `../render/` |

## What changed from version 4
| Step | relOMA - TDECQ after it |
|---|---|
| Version 4, 55 GHz SerDes | -4.24 dB |
| 70 GHz SerDes | -4.10 dB |
| New junction (lighter doping, boundary moved towards the N side, 70 nm slab), 1.7 fF crossed capacitors, driver not re-tuned | -3.37 dB, but rings in the fast corner |
| Crossed capacitors cut to 1.31 fF, everything re-tuned together, as drawn | **-3.32 dB**, stable |

The crossed capacitors now end at the pillar pad instead of the collector. At equal size (1.1 fF) that leaves about 8 times less ringing, which made room for 1.31 fF instead of 1.12 fF per 8-finger cell. **Much larger values were tried and rejected**: from 1.1 to 1.7 fF the link gains only 0.04 dB, and on the drawn chip 2.1 fF rings in the fast corner (38 mV left after 0.8 ns) and 2.5 fF oscillates.

## Architecture
1. **Head**: 8 class-AB cascode cells (3 to 8 input fingers, 120 mA quiescent), emitters through resistors to ground, base bias (0.94 V) from a 2-finger replica mirror. Crossed capacitors: Metal3 plate under the Metal4 base strap, then a 0.6 um Metal5 wire to the pillar pad of the other rail.
2. **Modulator**: 5.66 mm of junction in 123 T-stub periods of 50 um, anode bus at +1.85 V, about 1.4 V reverse bias. The junction voltage stays between 0.15 and 2.5 V with data.
3. **4 CTLE stations** along the junction (17 mA). Spacing 1593 / 1131 / 387 / 1416 um. Pin IREFK sets their strength.
4. **Undercut**: 25 cavities under the electrode, 85 % of its open length.
5. **Collector supply**: 3.3 V through an external broadband choke at pads CP0 / CN0.

## Eye diagrams (106.25 GBd PAM4, 70 GHz SerDes)
| Driver output | Modulator output | Reference receiver |
|---|---|---|
| ![Driver output eye](docs/eye_driver.png) | ![Modulator output eye](docs/eye_modulator.png) | ![Reference receiver eye](docs/eye_receiver.png) |
| Voltage between the two rails at the last pillar pair of the head, 4.4 V peak to peak. The four CTLE stations add to it further along | Light at the modulator output over the light entering the modulated section | After the 4th-order Bessel filter, 15-tap FFE and 1-tap DFE of the TDECQ receiver. Green: the two sampling windows |

The first two eyes look partly closed on purpose: the transmitter pre-distorts the signal and the reference receiver equalises the rest. No noise is added. Script: `sim/eyes.py`.

## Response
![Electro-optic response](docs/response.png)

## Junction (implant mask edges measured from the rib centre, N side towards the rail)
Rib 420 nm in 220 nm silicon. Slab 70 nm next to the rib, 160 nm from 0.49 um, full height from 1.30 um off the rib edge.

| Implant | Step | Dose (cm-2) | Mask |
|---|---|---|---|
| P body, B 38 keV | before rib etch | 1.94e12 | up to +0.13 um |
| N body, P 104 keV | before rib etch | 5.8e12 | from +0.125 um |
| P+, B 10 keV | after | 1.4e13 | beyond -0.32 um |
| N+, P 30 keV | after | 9.6e12 | beyond +0.48 um |
| P++ / N++ | after | 2e15 | beyond 0.81 um |

![Net doping of the junction](docs/junction.png)

| | Version 4 (1.55 V) | Version 5 (1.4 to 1.5 V) | Version 5, DEVSIM + femwell |
|---|---|---|---|
| V pi L, one arm | 2.87 V cm | 2.4 V cm | 2.4 V cm |
| Doping loss | 2.05 dB/cm | 1.05 dB/cm | 1.09 dB/cm |
| Capacitance | 90 fF/mm | 99 fF/mm | 95 fF/mm |
| Series resistance | 5.9 ohm mm | 9.0 ohm mm | 8.8 ohm mm |

- Mask errors of 25 nm, body dose +/-10 % or 15 nm more diffusion cost at most 0.17 dB (fitted link model).
- The search counts only charge that follows a 30 GHz signal. An earlier candidate looked better but left 40 % of its charge in a cut-off pocket.
- V pi L is calibrated on one measured, more heavily doped junction (arXiv 2611.35453); the DEVSIM column uses the same calibration factors. Using it at this lighter doping is an extrapolation.
- **The doping loss is not confirmed by any measurement and is probably optimistic.** Loss x V pi L is 2.5 dB V here; the best measured or partly measured silicon junctions found in the literature are at about 14 to 20 dB V, mostly with heavier doping and in the C-band. The loss figures in that paper are the authors' simulations, and this solver gives 9.8 dB/cm where theirs gives 16.4 unless the P+/N+ position is assumed. A 1.5x dose error alone raises 1.06 to 1.8 dB/cm. relOMA - TDECQ would be about -3.9 dB at 2 dB/cm of doping loss. With literature-like junctions (`sim/litloss.py`, same driver, length and main tap re-optimised, capacitance and resistance unchanged, total loss including the undoped guide): -5.0 dB at 5 dB/cm and 2.4 V cm, -5.9 dB at 3.5 dB/cm and 3.9 V cm, -6.8 dB at 5 dB/cm and 3.9 V cm, -7.9 dB at 2.7 dB/cm and 7.2 V cm. A 10 dB V junction gives about -4.5 dB (5.6 dB/cm, 1.8 V cm) to -4.7 dB (4.2 dB/cm, 2.4 V cm). For reference, the IBM CMOS9WG O-band phase shifter (a process that moved to GlobalFoundries) has a published 1.47 V cm and 10.2 dB/cm, 15 dB V (arXiv 1608.07563). A test structure should confirm V pi L and loss.

## Results (transistor level, as-drawn values, 60 C, 70 GHz SerDes)
TDECQ: independent 802.3dj-draft implementation (15-tap FFE + 1-tap DFE). **relOMA** is the OMA divided by the power of the light entering the modulated section, in dB; it includes 0.93 dB junction and arm loss. "On chip" adds 0.34 dB of approved passive loss.

| Tx pre-cursor tap | TDECQ | relOMA | ER | relOMA - TDECQ | relOMA - TDECQ, on chip |
|---|---|---|---|---|---|
| -0.16 | 2.38 dB | -1.15 dB | 19.1 dB | -3.53 dB | -3.87 dB |
| **-0.207** | **1.85 dB** | **-1.47 dB** | 13.7 dB | **-3.32 dB** | **-3.66 dB** |
| -0.24 | 1.61 dB | -1.80 dB | 11.1 dB | -3.41 dB | -3.75 dB |
| -0.28 | 1.36 dB | -2.35 dB | 8.6 dB | -3.71 dB | -4.05 dB |
| -0.32 | 1.12 dB | -3.10 dB | 6.6 dB | -4.21 dB | -4.55 dB |
| -0.207, CTLEs off | 2.12 dB | -1.47 dB | 13.8 dB | -3.59 dB | -3.93 dB |
| -0.207, no undercut | 2.28 dB | -1.58 dB | 12.2 dB | -3.86 dB | -4.20 dB |

- **55 GHz SerDes**, same settings: TDECQ 2.03 dB, -3.50 dB (version 4: -4.24 dB).
- **Unseen data patterns**: -3.26 and -3.29 dB.
- **Supply current** 137 mA quiescent, 142 mA with data (about 485 mW). S11 -12.2 dB to 53 GHz, response -6.4 dB at 53 GHz.
- **Corners** (`results/v5_corners.json`, 16 cases, head current trimmed): -3.16 to -3.92 dB. The fast corner overdrives the modulator (TDECQ 2.41 dB, -3.62 dB); 15 % less transmitter swing gives 1.74 dB and -3.29 dB.
- **Drawn bias mirror**, IREF 2.11 mA: -3.32 dB. With fixed IREF the head draws 104 mA at 0 C and 131 mA at 100 C; eyes -3.23 / -3.46 dB, slow -3.93, fast -3.50.
- **Terminations** (`results/termq.json`): +/-15 % costs 0.03 to 0.08 dB, so they are not made tunable.

Stability (`results/stability_v5.txt`, 30 kick tests): 29 pass. The other, a common-mode kick with 100 pH of supply inductance, still decays (0.03 mV at 0.8 ns, 0.013 mV at the end). Limit (`sim/stabedge.py`, fast corner, base loops x1.3): the crossed capacitor may be 1.3 x its drawn value (0.07 mV at 0.8 ns); at 1.6 x it rings. **The edge is steep, so a 3-D EM simulation of one head cell is needed before tape-out.**

## Supplies
| Pin | Value | |
|---|---|---|
| CP0, CN0 | 3.3 V, 71 mA each with data | through an external broadband choke (about 1 uH conical coil plus a low-frequency inductor) |
| VTT | 3.3 V, no DC current | AC return of the terminations; decouple it next to the pads |
| VCAS | 2.35 V, about 8 mA | |
| VBB | 1.6 V | |
| VA | +1.85 V | anode bus (version 4: 1.70 V) |
| IREF | 2.11 mA | head bias (replica mirror); trim it for 120 mA in the head |
| IREFK | 2.5 mA | CTLE strength |
| INP, INN | AC coupled | the chip sets 0.94 V on the inputs |

Bring the collector supply up before VCAS. The low-frequency corner is set by the choke.

## Undercut in the GDS
- Layer 48/0: openings through the oxide stack and BOX, between the T-stubs and outside the rails, and beside the heaters.
- Layer 49/0: resulting cavity for a 40 um isotropic silicon etch (information only). Longest cavity 320 um, at least 34 um of silicon between cavities, at least 18 um from any pillar.

![Openings, cavities, T-stubs and pillars in the layout](docs/undercut.png)

## Checks on the final files
- **LVS**, filled file, flat and hierarchical: match. LVS does not see the crossed capacitors.
- **DRC**, official IHP decks on the filled file: 0 violations except `Padc.a` (3895 markers) and `Padc.c` (7648): 20 um pillars where the rule asks for 35 um. They need a waiver. Density 0, antenna 0, backside-etch spacing 0. The optional `sg13g2_maximal` deck was not run.
- **PIC**: generic width / space / enclosure rules, undercut clearances, implant boundary and a net check: 0 violations. Not a foundry deck. The clearance from heavy contact doping to the guide was relaxed from 0.70 to 0.55 um; the junction model shows no added loss there.
- All 95 pillars land on their pads.

## Assumptions and what is not verified
- Undoped guide 0.5 dB/cm. Implants use table ranges and Gaussian profiles, not a process simulator.
- Electrode, pads, pillars (8 pH per side), risers and the crossed-capacitor wire (45 pH, 6 fF, 9 ohm) come from 2-D field solutions and hand estimates. No 3-D EM and no parasitic extraction of the cells. This is the largest open risk.
- Undercut: electrostatics only. Membrane strength, stress and flip-chip load are not analysed. The electrode model assumes the EIC substrate is fully etched away over the open electrode; the drawn windows leave some of it.
- The choke is a lumped model (1 uH, 1 kohm, 8 fF behind a 0.3 nH, 45 fF lead).
- The 0.10 dB splitter and combiner assume adiabatic or shape-optimised parts. The GDS draws placeholders: replace them, the edge couplers and the wide guides with foundry components.
- Drive: 0.9 Vppd peak from a 70 GHz SerDes with a 4 x 4 level table. Settings in `results/tx.json`.
- Peak VCE of the cascode is 2.86 V (3.04 V in the worst corner), above BVCEO; it relies on the low base impedance.

## Rebuild
These are the steps as they were run for version 5. The shared scripts now default to version 6: set `JFAM` to the full path of `family5.json` here, and see `BASE` in `../sim/ssprq.py`.

`results/P7.json` with F2 = 0.92 is `layout/design.json` (optimiser: `sim/polish3.py`). Then `layout/eic.py`, `pic.py`, `fill.sh`, `verify.sh` (LVS), `drc_win.py`, `drc_full.sh`, `drc_ant.sh`, `drc_dens.sh`, `lbecheck.py`, `picdrc.py`. Electrical: `sim/v4chk.py asbuilt nominal|corners|pattern|mirror`, `mirq.py`, `tapscan.py`, `stabab.py asbuilt`, `stabedge.py`, `termq.py`; `eyes.py` (eye diagrams), `figs.py` (response); env `FTX` sets the SerDes bandwidth. Junction: `sim/jsurf.py` (link surface), `junction/optj3.py` (search), `family5.py` (recipe and dose family), `verify5.py` (DEVSIM), `draw.py` (picture). Render: `../render/scene.py` with Blender's Python.

Earlier versions: `reference_v4/` (55 GHz SerDes, 90 nm slab), `reference_v3/` (class A), `reference_v2/`, `reference_v1/`, `reference_endfed/`. Do not use the filled GDS of version 2: fill lies over resistors.

Not in the repository (see `.gitignore`): run logs and the raw DRC and LVS databases. The scripts above recreate them.
