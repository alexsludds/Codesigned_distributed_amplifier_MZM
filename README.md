# Codesigned Distributed Amplifier + Traveling Wave MZM
This project co-designs a distributed amplifier modulator driver for flip-chip bonding with a traveling wave MZM PIC. The amplifier is in a 130nm SiGe process (IHP SG13G2). Two PICs are designed for this EIC, one in a generic 220nm silicon photonic process, where I made some assumptions about using very light lateral junction doping with long PN junctions to give the best overall performance. The second PIC is in a public O-band Lithium Tantalate PDK (you can probably do the same design in Lithium Niobate).
The novel parts of this co-optimization in my mind are:
1. Distributing feedback CTLE stages along the MZM traveling wave section to "fix" frequency dependent loss.
2. Optimizing the taper widths along both the MZM and EIC transmission lines
3. The general co-optimization of these two chips for each other.


# Disclaimer
This project (including EIC + PIC layout + verification) is mostly vibe coded. I wanted to see how well Opus 5.6 could take an architectural idea I had for this distributed CTLE along a traveling wave MZM and implement it.

# Summary

106.25 GBd PAM4, O-band. EIC in IHP SG13G2, PIC in a generic 220 nm SOI process with a lateral junction and substrate undercut, joined by 95 copper micro-pillars (20 um, 15 um gap).

The repository holds two finished designs:

| Design | relOMA - TDECQ, full SSPRQ | PIC | Driver chip |
|---|---|---|---|
| **Silicon** (this page) | **-4.89 dB** | `layout/out/pic.gds`, 7.26 mm | `layout/out/eic_fill.gds` |
| **Lithium tantalate** ([ltoi/README.md](ltoi/README.md)) | **-2.74 dB** | `ltoi/out/pic.gds`, 18.4 mm | `ltoi/driver/layout/out/eic_fill.gds` |

Full specifications side by side: [docs/design_comparison.md](docs/design_comparison.md).

[![Driver chip bonded to the photonic chip, light-input end](docs/renders/hero_bonded.jpg)](render/hero_bonded.png)

**Silicon: relOMA - TDECQ -4.89 dB** (TDECQ 1.97 dB, relOMA -2.92 dB, ER 10.2 dB) over the full SSPRQ pattern at about 485 mW, simulated at transistor level with a 70 GHz SerDes and **an assumed 6 dB/cm of waveguide loss in the modulator**. Both chips are drawn and checked as GDS; nothing has been fabricated. See [what is not verified](#assumptions-and-what-is-not-verified).

| | |
|---|---|
| [![Undercut](docs/renders/undercut.jpg)](render/undercut.png) | [![Transistors](docs/renders/hbt.jpg)](render/hbt.png) |
| **Undercut.** The PIC sawn through one 40 um deep cavity: T-stub electrode and waveguides over etched silicon, driver chip behind | **Transistors of one head cell**, seen from the back with the silicon taken off. Glowing: emitters (long: cascode, short: input). Teal: active silicon. Pink: polysilicon resistors |
| [![Pillars](docs/renders/bond.jpg)](render/bond.png) | [![Far end](docs/renders/end_bonded.jpg)](render/end_bonded.png) |
| **Copper pillars** in the 15 um gap, input end | **Far end.** The driver chip stops, the modulator runs on over its undercut cavities |

Built from the GDS shapes with the real layer heights (`render/scene.py`). The light is drawn wider than the guides, and the wide shots leave out the lower-metal ground planes of the driver. Click a picture for full size.

## Files

| File | What it is |
|---|---|
| `layout/out/eic_fill.gds` | **EIC**, with fill (5.58 x 0.59 mm). `eic.gds` is the same without fill, `eic.cdl` the LVS netlist |
| `layout/out/pic.gds` | **PIC** (7.26 x 1.21 mm) |
| `layout/out/assembly.gds` | PIC with the flipped EIC pillars and top metal on top |
| `docs/` | annotated layouts, junction, response, eye diagrams, [comparison with lithium tantalate](docs/design_comparison.md), [component losses](docs/component_losses.md) |
| `render/` | full-size 3-D renders and their script. Besides the ones above: `cell.png` (whole head cell), `hero.png` and `end.png` (chips lifted apart) |
| `sim/`, `junction/`, `em/` | driver and link simulation, junction design, electrode field solutions. Outputs in `results/` and `data/` |
| `ltoi/` | the lithium tantalate design, complete with its driver chip |

## Layout
Drawn from the GDS files by `layout/annotate.py`. Red boxes mark the zoomed areas. The tantalate chip has [its own figure](ltoi/README.md#layout).

### Photonic chip
![Annotated layout of the photonic chip with five zoomed areas](docs/layout_pic.png)

### Driver chip
![Annotated layout of the driver chip with four zoomed areas](docs/layout_eic.png)

## Architecture
1. **Head**: 8 class-AB cascode cells (3 to 8 input fingers, 119 mA quiescent), emitters through resistors to ground, base bias (0.93 V) from a 2-finger replica mirror. Crossed capacitors: Metal3 plate under the Metal4 base strap, then a 0.6 um Metal5 wire to the pillar pad of the other rail (1.20 fF per 8-finger cell).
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

| One arm, 1.2 V reverse bias | |
|---|---|
| V pi L | **1.8 V cm** (calculated) |
| Doping loss | **5.5 dB/cm (assumed)** |
| Loss including the 0.5 dB/cm guide x V pi L | about 11 dB V |
| Capacitance | about 136 fF/mm |
| Series resistance | 6.9 ohm mm |

- **The loss is an assumption.** The junction solver gives only about 2.5 dB/cm of doping loss for these doses, so the assumed 5.5 dB/cm is more than twice the calculated value (`junction/junction.json`).
- **Published devices**: silicon depletion junctions are mostly at 14 to 20 dB V. The IBM CMOS9WG O-band phase shifter (a process that moved to GlobalFoundries) is at 1.47 V cm and 10.2 dB/cm, 15 dB V (arXiv 1608.07563). About 11 dB V is therefore still better than most published results. relOMA drops by about 0.33 dB for each extra 1 dB/cm.
- V pi L is calibrated on one measured junction (arXiv 2611.35453). A test structure should confirm V pi L and loss together.
- **The length is set by this loss.** Beyond about 3.3 mm, extra swing costs about as much in loss as it returns, which is why the extinction ratio is 10.2 dB and not higher.
- Mask and dose sensitivity was not studied at these doses.

## Results (transistor level, as-drawn values, 60 C, 70 GHz SerDes)
TDECQ: independent 802.3dj-draft implementation (15-tap FFE + 1-tap DFE). **relOMA** is the OMA divided by the power of the light entering the modulated section, in dB; it includes 2.00 dB junction and arm loss. "On chip" adds 0.34 dB of approved passive loss.

### Full SSPRQ
| Full SSPRQ, 65,535 symbols | Silicon | Tantalate |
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
- **Corners** (`results/si_corners_*.txt`, 16 cases, head current trimmed): -4.59 to -5.55 dB. The fast corner overdrives the modulator (TDECQ 2.90 dB, -5.55 dB); 15 % less transmitter swing gives 1.73 dB and -4.76 dB. With that trim the worst case is the slow corner, -5.41 dB.
- **Drawn bias mirror**, IREF 2.09 mA: -4.78 dB. With fixed IREF the head draws 102 mA at 0 C and 131 mA at 100 C; eyes -4.72 / -4.91 dB, slow -5.41, fast -5.25.
- **Terminations** (`results/si_termq.txt`): +/-15 % costs at most 0.04 dB, so they are not made tunable.

Stability (`results/si_stability.txt`, 30 kick tests): 29 pass. The other, a common-mode kick with 100 pH of supply inductance, still decays (0.026 mV at 0.8 ns, 0.011 mV at the end; limit 0.01 mV). Limit (`results/si_stabedge.txt`, fast corner, base loops x1.3): the crossed capacitor may be 1.3 x its drawn value (0.04 mV left); at 1.6 x it rings. **The edge is steep, so a 3-D EM simulation of one head cell is needed before tape-out.**

## Supplies
| Pin | Value | |
|---|---|---|
| CP0, CN0 | 3.3 V, 71 mA each with data | through an external broadband choke: about 1 uH conical coil plus a low-frequency inductor of at least 10 uH in series |
| VTT | 3.3 V, no DC current | AC return of the terminations; decouple it next to the pads |
| VCAS | 2.35 V, about 8 mA | |
| VBB | 1.6 V | |
| VA | +2.02 V | anode bus. 1.90 V keeps 0.1 V more reverse bias for 0.04 dB |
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
- **Layout** (from `layout/design.json`): `layout/eic.py`, `pic.py`, `fill.sh eic.gds eic_fill.gds`.
- **Annotated layouts**: `layout/annotate.py [pic] [eic] [lt]`.
- **Layout checks**: `verify.sh eic_fill.gds lvs`, `drc_win.py`, `drc_full.sh`, `drc_ant.sh`, `drc_dens.sh`, `lbecheck.py`, `picdrc.py`.
- **Electrical checks** (run in `sim/`): `runall.sh` for nominal, corners, patterns, bias mirror, taps, eyes and stability; then `stabedge.py`, `termq.py`, `vjcorner.py`. `eyes.py plot` and `figs.py` draw the pictures.
- **Full SSPRQ**: `sim/ssprq.py`, about 25 minutes for both designs.
- **Re-tuning**: `sim/polish3.py asbuilt OUT GENERATIONS`. The environment variable `FTX` sets the SerDes bandwidth.
- **Junction**: `junction/family.py` (tables of the link model from the mask recipe), `draw.py` (picture). **Electrode tables**: `em/`. **Renders**: `render/all.sh`.

Run logs, raw DRC and LVS databases and SSPRQ waveforms are not in the repository; the scripts recreate them.
