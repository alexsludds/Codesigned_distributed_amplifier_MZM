# Specifications: driver + silicon photonic PIC, and driver + lithium tantalate PIC

106.25 GBd PAM4, O-band, 60 C, transistor-level driver, TDECQ to the 802.3dj draft (15-tap FFE + 1-tap DFE). Transmitter: 0.9 Vppd peak SerDes with a 4 x 4 level table.

**Each silicon version has its own driver chip; the tantalate PIC uses the version 5 driver.** The silicon loss is an assumption: 6 dB/cm in version 6 (current), 1.55 dB/cm in version 5 (calculated, probably optimistic). Both include 0.5 dB/cm for the guide itself.

## Full SSPRQ pattern (70 GHz SerDes)
| Full SSPRQ, 65,535 symbols | Silicon v6, 6 dB/cm | Tantalate, driver v5 | Silicon v5, 1.55 dB/cm |
|---|---|---|---|
| **relOMA - TDECQ, 11 uH supply choke** | **-4.89 dB** | **-2.74 dB** | -3.47 dB |
| TDECQ / relOMA / ER | 1.97 / -2.92 / 10.2 dB | 2.08 / -0.66 / 13.5 dB | 2.06 / -1.41 / 12.7 dB |
| relOMA - TDECQ, no baseline wander at all | -4.87 dB | -2.72 dB | -3.46 dB |
| relOMA - TDECQ, 4 uH choke | -5.01 dB | -2.83 dB | -3.61 dB |
| relOMA - TDECQ, 1 uH choke only | **-6.10 dB** | **-3.77 dB** | **-4.94 dB** |
| 183-symbol pattern, for comparison | -4.78 dB | -2.57 dB | -3.32 dB |

**This is the comparison to quote.** All need a supply choke of at least 10 uH per side; with 1 uH alone, baseline wander costs 1.0 to 1.5 dB. Method: README, "Full SSPRQ". Silicon v5 looks better than v6 only because of the lower loss it assumed.

## Link results, 183-symbol pattern (70 GHz SerDes unless stated)
These are 0.1 to 0.2 dB better than on SSPRQ.

| | **Silicon v6, 6 dB/cm** | Lithium tantalate, driver v5 | Silicon v5, 1.55 dB/cm |
|---|---|---|---|
| Status | finished, checked | finished, own layout check only (no foundry deck) | replaced, `reference_v5/` |
| **relOMA - TDECQ** | **-4.78 dB** | **-2.57 dB** | -3.32 dB |
| TDECQ / relOMA | 1.83 / -2.95 dB | 1.89 / -0.68 dB | 1.85 / -1.47 dB |
| relOMA - TDECQ, 55 GHz SerDes | -4.95 dB | -2.74 dB | -3.50 dB |
| Extinction ratio | 10.2 dB | 15.0 dB | 13.7 dB |
| relOMA - TDECQ on chip, all passives | -5.12 dB | -2.91 dB | -3.66 dB |
| relOMA - TDECQ, corners | -4.59 to -5.55 dB (16) | -2.39 to -3.20 dB (15) | -3.16 to -3.92 dB (16) |
| relOMA - TDECQ, two unseen patterns | -4.68, -4.74 dB | -2.40, -2.57 dB | -3.26, -3.29 dB |
| relOMA - TDECQ, CTLE stations off | -4.98 dB | -2.87 dB | -3.59 dB |
| Response at 53 GHz | -5.7 dB | -6.7 dB | -6.4 dB |
| S11 to 53 GHz | -12.7 dB | -12.2 dB | -12.2 dB |

**relOMA** is the OMA divided by the power of the light entering the modulated section, in dB. "On chip" adds 0.34 dB (guides, splitter, combiner, transitions). Those values were approved for silicon; using them for tantalate is an assumption.

**Tantalate is 2.2 dB better at 6 dB/cm of silicon loss, on either pattern.** Nearly all of it is relOMA: 1.7 dB less loss in the arms, and a fuller optical swing. TDECQ is about equal. The version 6 driver was not tried with tantalate; it is tuned for the shorter silicon PIC.

## Eye diagrams (70 GHz SerDes)
![Eyes at the driver output, the modulator output and in the reference receiver for silicon version 6 and tantalate on driver v5](eyes_all.png)

- **Driver output**: voltage between the rails at the last pillar pair of the head. **Modulator output**: light over the light entering the modulated section. **Reference receiver**: after Bessel filter, 15-tap FFE and 1-tap DFE; green marks the sampling windows. No noise added; 183-symbol pattern.
- **Silicon has the cleaner raw eye but much less light.** Its highest level is at 58 % of the light entering, tantalate's at 92 %. The tantalate electrode is 5 times longer and smears the raw eye, but the equaliser removes most of that.

## Modulator and PIC
| | **Silicon v6** | Lithium tantalate, driver v5 | Silicon v5 |
|---|---|---|---|
| Platform | generic 220 nm SOI, lateral PN junction | Luxtelligence `ltoi300` open kit | as v6 |
| PIC size | 7.26 x 1.21 mm | 18.39 x 1.21 mm | 9.89 x 1.21 mm |
| Modulated length | 3.27 mm | 16.01 mm | 5.66 mm |
| V pi L | 1.8 V cm at 1.2 V (one arm; 0.9 push-pull) | 2.14 V cm push-pull (4.28 one arm) | 2.4 V cm at 1.4 V (one arm; 1.2 push-pull) |
| Loss of the modulated arms | 2.00 dB (6 dB/cm assumed) | 0.32 dB (0.2 dB/cm) | 0.93 dB |
| Junction capacitance / resistance | 136 fF/mm / 6.9 ohm mm | none | 99 fF/mm / 9.0 ohm mm |
| Light guide | 420 nm rib, 70 nm slab | 2.5 um rib; 0.7 um in the bends | as v6 |
| Electrode | T-stubs, 50 um period, 82 % undercut | plain rails, 5.5 um light gap, 37 ground bridges, no undercut | T-stubs, 85 % undercut |
| Rail width | 10 to 34 um | 9 um under the head, then 21.5 to 36 um | 8 to 33 um |
| Electrode index / optical group index | matched by undercut and T-stubs / 3.9 | 2.22 to 2.28 under the driver chip, 2.03 to 2.06 beyond it / 2.2 | as v6 |
| Metal | aluminium | 0.9 um gold, two levels (assumed) | aluminium |
| Far-end termination per rail | 57 ohm | 43 ohm + 35 pH (drawn 58 um x 3.48 um) | 58 ohm |
| Head-end termination per rail | 29 ohm | 22 ohm | 28 ohm |
| Bias on the optical side | anode bus +2.02 V | VA pin tied to 0 V | anode bus +1.85 V |
| Pillars | 95, 20 um copper | 95, at the version 5 positions | 95 |

## Driver chip and supplies
| | **v6 with silicon** | v5 with tantalate | v5 with silicon |
|---|---|---|---|
| Process | IHP SG13G2 | same | same |
| Chip size | 5.58 x 0.59 mm | 6.67 x 0.59 mm | same chip |
| Head | 8 class-AB cascode cells, 119 mA | 8 class-AB cascode cells, 120 mA | same chip |
| CTLE stations | 4, 17 mA | 4, 17 mA | same chip |
| Crossed capacitors at the pillar pad | 1.20 fF | 1.31 fF | same chip |
| Supply current with data | 142 mA | 141 mA | 142 mA |
| Power | about 485 mW | about 485 mW | about 485 mW |
| Supplies | 3.3 V, VCAS 2.35 V, VBB 1.6 V | same, but VA = 0 V | same as v6 |
| Peak cascode VCE, nominal / worst | 2.91 / 3.10 V | 2.80 / 3.04 V | 2.86 / 3.04 V |
| Stability, 30 kick tests | all decay; one supply-inductance case slowly | all decay; two fast-corner cases exceed the ring-down limit used for pass | all decay; one supply-inductance case slowly |

Tantalate, cases over the 0.01 mV limit at the end of the run: fast corner with base loops x 1.6 (0.57 mV at 0.8 ns, 0.039 mV at the end) and fast corner with 100 pH of supply inductance (0.056 mV, 0.014 mV).

## What limits each design
- **Silicon**: junction loss. At about 11 dB V, a longer junction loses about as much light as it gains in swing, so relOMA - TDECQ is nearly flat between 3.2 and 4.1 mm. Each extra 1 dB/cm costs 0.33 dB at the drawn length.
- **Silicon loss is assumed.** 6 dB/cm with 1.8 V cm is still better than most published junctions (14 to 20 dB V). The junction solver gives less, about 3 dB/cm in total for these doses, but no measurement supports it.
- **Tantalate**: electrode loss and index over 16 mm. Electrode loss +30 % gives -3.07 dB; line capacitance +10 % (index +5 %) gives -3.17 dB; V pi L 10 % worse gives -2.73 dB. Shorter electrodes cost 0.1 dB (14.1 mm) and 0.3 dB (12.1 mm, quick model); a chip limited to 10 mm costs about 1 dB (quick model, driver v4).
- **Both**: no 3-D electromagnetic simulation yet, and the 20 um pillars need a waiver.

## Files
| | Silicon v6 | Tantalate | Silicon v5 |
|---|---|---|---|
| PIC | `layout/out/pic.gds` | `ltoi/out/pic.gds` | `reference_v5/pic.gds` |
| EIC | `layout/out/eic_fill.gds` | `reference_v5/eic_fill.gds` | `reference_v5/eic_fill.gds` |
| Assembly | `layout/out/assembly.gds` | `ltoi/out/assembly.gds` | `reference_v5/assembly.gds` |
| Values | `layout/design.json`, `results/tx.json`, `junction/family6.json` | `ltoi/design.json` | `reference_v5/design.json`, `tx.json`, `family5.json` |
| Notes | `README.md` | `ltoi/README.md` | `reference_v5/README.md` |

Version 4 is in `reference_v4/`, version 6 before the driver was re-tuned (version 5 driver chip, ER 12.2 dB, -5.11 dB on SSPRQ, -4.97 dB on 183 symbols) in `reference_v6_v5driver/`.
