# Specifications: driver + silicon photonic PIC, and driver + lithium tantalate PIC

106.25 GBd PAM4, O-band, 60 C, transistor-level driver, TDECQ to the 802.3dj draft (15-tap FFE + 1-tap DFE). Transmitter: 0.9 Vppd peak SerDes with a 4 x 4 level table.

**The tantalate PIC was tuned for the version 4 driver.** For a like-for-like comparison use the first and last columns. It has not been re-tuned for the version 5 driver, whose pillar positions differ, so its GDS fits only the version 4 chip.

## Link results
| | Silicon, driver v4 | Silicon, driver v5 | Lithium tantalate, driver v4 |
|---|---|---|---|
| Status | finished, checked | finished, checked | finished, own layout check only (no foundry deck) |
| **OMA - TDECQ, 70 GHz SerDes** | **-4.10 dB** | **-3.32 dB** | **-2.70 dB** |
| TDECQ / OMA, 70 GHz | 1.70 / -2.40 dB | 1.85 / -1.47 dB | 1.97 / -0.73 dB |
| OMA - TDECQ, 55 GHz SerDes | -4.24 dB | -3.50 dB | -2.88 dB |
| Extinction ratio | 11.0 dB | 13.7 dB | 13.5 dB |
| OMA - TDECQ on chip, all passives (70 GHz) | -4.44 dB | -3.66 dB | -3.04 dB |
| OMA - TDECQ fibre to fibre (70 GHz) | -6.44 dB | -5.66 dB | -5.04 dB |
| Corners | -4.04 to -4.85 dB (16, 55 GHz) | -3.16 to -3.92 dB (16, 70 GHz) | -2.50 to -3.34 dB (15, 70 GHz) |
| Two unseen patterns | -4.19, -4.23 dB (55 GHz) | -3.26, -3.29 dB (70 GHz) | -2.56, -2.64 dB (70 GHz) |
| CTLE stations off | -4.49 dB (55 GHz) | -3.59 dB (70 GHz) | -2.96 dB (70 GHz) |
| Response at 53 GHz | -4.9 dB | -6.4 dB | -6.7 dB |
| S11 to 53 GHz | -13.0 dB | -12.2 dB | -13.1 dB |

The link rows are relative to the light entering the modulated section. "On chip" adds 0.34 dB (guides, splitter, combiner, transitions). "Fibre to fibre" adds two 1.0 dB couplers. Those values were approved for silicon; using them for tantalate is an assumption.

## Modulator and PIC
| | Silicon, driver v4 | Silicon, driver v5 | Lithium tantalate |
|---|---|---|---|
| Platform | generic 220 nm SOI, lateral PN junction | same | Luxtelligence `ltoi300` open kit |
| PIC size | 10.08 x 1.21 mm | 9.89 x 1.21 mm | 16.52 x 1.21 mm |
| Modulated length | 5.71 mm | 5.66 mm | 14.14 mm |
| V pi L | 2.87 V cm at 1.55 V (one arm, small signal; 1.44 push-pull) | 2.4 V cm at 1.4 V (one arm; 1.2 push-pull) | 2.14 V cm push-pull (4.28 one arm) |
| Loss of the modulated arms | 1.52 dB | 0.93 dB | 0.28 dB (0.2 dB/cm) |
| Junction capacitance / resistance | 90 fF/mm / 5.9 ohm mm | 99 fF/mm / 9.0 ohm mm | none |
| Light guide | 420 nm rib, 90 nm slab | 420 nm rib, 70 nm slab | 2.5 um rib; 0.7 um in the bends |
| Electrode | T-stubs, 50 um period, 83 % undercut | T-stubs, 50 um period, 85 % undercut | plain rails, 5.5 um light gap, 33 ground bridges, no undercut |
| Rail width | 9 to 32 um | 8 to 33 um | 9 um under the head, then 14.5 to 35.5 um |
| Electrode index / optical group index | matched by undercut and T-stubs / 3.9 | same method | 2.24 to 2.28 under the driver chip, 2.01 to 2.06 beyond it / 2.2 |
| Impedance per rail | - | - | 38 to 53 ohm under the driver chip, 43 to 59 ohm beyond it |
| Metal | aluminium | aluminium | 0.9 um gold, two levels (assumed) |
| Far-end termination per rail | 60 ohm | 58 ohm | 51 ohm + 35 pH (drawn 59.3 um x 3.0 um) |
| Head-end termination per rail | 28 ohm | 28 ohm | 22 ohm |
| Bias on the optical side | anode bus +1.70 V | anode bus +1.85 V | VA pin tied to 0 V |
| Pillars | 95, 20 um copper | 95 | same 95 positions |

## Driver chip and supplies
| | v4 with silicon | v5 with silicon | v4 with tantalate |
|---|---|---|---|
| Process | IHP SG13G2 | same | same chip |
| Head | 8 class-AB cascode cells, 121 mA | 8 class-AB cascode cells, 120 mA | same chip |
| CTLE stations | 4, 17 mA | same | same chip |
| Crossed capacitors | 1.1 fF at the collector | 1.31 fF at the pillar pad | same chip |
| Supply current with data | 142 mA | 142 mA | 142 mA |
| Power | about 485 mW | about 485 mW | about 485 mW |
| Supplies | 3.3 V, VCAS 2.35 V, VBB 1.6 V | same | same, but VA = 0 V |
| Peak cascode VCE, nominal / worst | 2.87 / 3.08 V (55 GHz) | 2.86 / 3.04 V (70 GHz) | 2.89 / 3.15 V (70 GHz) |
| Stability, 30 kick tests | all decay; two fast-corner cases slowly | all decay; one supply-inductance case slowly | all decay; four fast-corner cases exceed the ring-down limit used for pass |

Tantalate, slowest case: fast corner with base loops x 1.6, 1.16 mV left at 0.8 ns and 0.15 mV at the end of the run.

## What limits each design
- **Silicon**: junction loss, incomplete swing and electrode bandwidth. OMA is 0.7 dB lower than with tantalate in version 5 (1.7 dB in version 4), and TDECQ is 0.1 dB better.
- **Silicon, version 5 junction**: calibrated on one more heavily doped device, so its V pi L and loss are an extrapolation.
- **Tantalate**: electrode loss and index over 14 mm. Electrode loss +30 % gives -3.21 dB; line capacitance +10 % (index +5 %) gives -3.36 dB; V pi L 10 % worse gives -2.89 dB. A chip limited to 10 mm costs about 1 dB (quick model).
- **Both**: no 3-D electromagnetic simulation yet, and the 20 um pillars need a waiver.

## Files
| | Silicon v4 | Silicon v5 | Tantalate |
|---|---|---|---|
| PIC | `reference_v4/pic.gds` | `layout/out/pic.gds` | `ltoi/out/pic.gds` |
| EIC | `reference_v4/eic_fill.gds` | `layout/out/eic_fill.gds` | `reference_v4/eic_fill.gds` |
| Assembly | `reference_v4/assembly.gds` | `layout/out/assembly.gds` | `ltoi/out/assembly.gds` |
| Values | `reference_v4/design.json`, `eic.json`, `tx.json` | `layout/design.json`, `results/tx.json`, `junction/family5.json` | `ltoi/design.json` |
| Notes | `reference_v4/README.md` | `README.md` | `ltoi/README.md` |
