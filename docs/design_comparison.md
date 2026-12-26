# Specifications: driver + silicon photonic PIC, and driver + lithium tantalate PIC

106.25 GBd PAM4, O-band, 60 C, transistor-level driver, TDECQ to the 802.3dj draft (15-tap FFE + 1-tap DFE). Transmitter: 0.9 Vppd peak SerDes with a 4 x 4 level table.

**Each PIC has its own driver chip**, with the same circuit but different sizes and pillar positions; they are not interchangeable. The silicon loss is an assumption: 6 dB/cm, including 0.5 dB/cm for the guide itself.

## Full SSPRQ pattern (70 GHz SerDes)
| Full SSPRQ, 65,535 symbols | Silicon, 6 dB/cm | Tantalate |
|---|---|---|
| **relOMA - TDECQ, 11 uH supply choke** | **-4.89 dB** | **-2.74 dB** |
| TDECQ / relOMA / ER | 1.97 / -2.92 / 10.2 dB | 2.08 / -0.66 / 13.5 dB |
| relOMA - TDECQ, no baseline wander at all | -4.87 dB | -2.72 dB |
| relOMA - TDECQ, 4 uH choke | -5.01 dB | -2.83 dB |
| relOMA - TDECQ, 1 uH choke only | **-6.10 dB** | **-3.77 dB** |
| 183-symbol pattern, for comparison | -4.78 dB | -2.57 dB |

**This is the comparison to quote.** Both need a supply choke of at least 10 uH per side; with 1 uH alone, baseline wander costs 1.0 to 1.2 dB. Method: README, "Full SSPRQ".

## Link results, 183-symbol pattern (70 GHz SerDes unless stated)
These are 0.1 to 0.2 dB better than on SSPRQ.

| | **Silicon, 6 dB/cm** | Lithium tantalate |
|---|---|---|
| Status | finished, checked | finished, own layout check only (no foundry deck) |
| **relOMA - TDECQ** | **-4.78 dB** | **-2.57 dB** |
| TDECQ / relOMA | 1.83 / -2.95 dB | 1.89 / -0.68 dB |
| relOMA - TDECQ, 55 GHz SerDes | -4.95 dB | -2.74 dB |
| Extinction ratio | 10.2 dB | 15.0 dB |
| relOMA - TDECQ on chip, all passives | -5.12 dB | -2.91 dB |
| relOMA - TDECQ, corners | -4.59 to -5.55 dB (16) | -2.39 to -3.20 dB (15) |
| relOMA - TDECQ, two unseen patterns | -4.68, -4.74 dB | -2.40, -2.57 dB |
| relOMA - TDECQ, CTLE stations off | -4.98 dB | -2.87 dB |
| Response at 53 GHz | -5.7 dB | -6.7 dB |
| S11 to 53 GHz | -12.7 dB | -12.2 dB |

**relOMA** is the OMA divided by the power of the light entering the modulated section, in dB. "On chip" adds 0.34 dB (guides, splitter, combiner, transitions). Those values were approved for silicon; using them for tantalate is an assumption.

**Tantalate is 2.2 dB better at 6 dB/cm of silicon loss, on either pattern.** Nearly all of it is relOMA: 1.7 dB less loss in the arms, and a fuller optical swing. TDECQ is about equal. The silicon design's driver was not tried with tantalate; it is tuned for the shorter silicon PIC.

## Eye diagrams (70 GHz SerDes)
![Eyes at the driver output, the modulator output and in the reference receiver for silicon and tantalate](eyes_all.png)

- **Driver output**: voltage between the rails at the last pillar pair of the head. **Modulator output**: light over the light entering the modulated section. **Reference receiver**: after Bessel filter, 15-tap FFE and 1-tap DFE; green marks the sampling windows. No noise added; 183-symbol pattern.
- **Silicon has the cleaner raw eye but much less light.** Its highest level is at 58 % of the light entering, tantalate's at 92 %. The tantalate electrode is 5 times longer and smears the raw eye, but the equaliser removes most of that.

## Modulator and PIC
| | **Silicon** | Lithium tantalate |
|---|---|---|
| Platform | generic 220 nm SOI, lateral PN junction | Luxtelligence `ltoi300` open kit |
| PIC size | 7.26 x 1.21 mm | 18.39 x 1.21 mm |
| Modulated length | 3.27 mm | 16.01 mm |
| V pi L | 1.8 V cm at 1.2 V (one arm; 0.9 push-pull) | 2.14 V cm push-pull (4.28 one arm) |
| Loss of the modulated arms | 2.00 dB (6 dB/cm assumed) | 0.32 dB (0.2 dB/cm) |
| Junction capacitance / resistance | 136 fF/mm / 6.9 ohm mm | none |
| Light guide | 420 nm rib, 70 nm slab | 2.5 um rib; 0.7 um in the bends |
| Electrode | T-stubs, 50 um period, 82 % undercut | plain rails, 5.5 um light gap, 37 ground bridges, no undercut |
| Rail width | 10 to 34 um | 9 um under the head, then 21.5 to 36 um |
| Electrode index / optical group index | matched by undercut and T-stubs / 3.9 | 2.22 to 2.28 under the driver chip, 2.03 to 2.06 beyond it / 2.2 |
| Metal | aluminium | 0.9 um gold, two levels (assumed) |
| Far-end termination per rail | 57 ohm | 43 ohm + 35 pH (drawn 58 um x 3.48 um) |
| Head-end termination per rail | 29 ohm | 22 ohm |
| Bias on the optical side | anode bus +2.02 V | VA pin tied to 0 V |
| Pillars | 95, 20 um copper | 95, 20 um copper, other positions |

## Driver chip and supplies
| | **With silicon** | With tantalate |
|---|---|---|
| Process | IHP SG13G2 | same |
| Chip size | 5.58 x 0.59 mm | 6.67 x 0.59 mm |
| Head | 8 class-AB cascode cells, 119 mA | 8 class-AB cascode cells, 120 mA |
| CTLE stations | 4, 17 mA | 4, 17 mA |
| Crossed capacitors at the pillar pad | 1.20 fF | 1.31 fF |
| Supply current with data | 142 mA | 141 mA |
| Power | about 485 mW | about 485 mW |
| Supplies | 3.3 V, VCAS 2.35 V, VBB 1.6 V | same, but VA = 0 V |
| Peak cascode VCE, nominal / worst | 2.91 / 3.10 V | 2.80 / 3.04 V |
| Stability, 30 kick tests | all decay; one supply-inductance case slowly | all decay; two fast-corner cases exceed the ring-down limit used for pass |

Tantalate, cases over the 0.01 mV limit at the end of the run: fast corner with base loops x 1.6 (0.57 mV at 0.8 ns, 0.039 mV at the end) and fast corner with 100 pH of supply inductance (0.056 mV, 0.014 mV).

## What limits each design
- **Silicon**: junction loss. At about 11 dB V, a longer junction loses about as much light as it gains in swing, so relOMA - TDECQ is nearly flat between 3.2 and 4.1 mm. Each extra 1 dB/cm costs 0.33 dB at the drawn length.
- **Silicon loss is assumed.** 6 dB/cm with 1.8 V cm is still better than most published junctions (14 to 20 dB V). The junction solver gives less, about 3 dB/cm in total for these doses, but no measurement supports it.
- **Tantalate**: electrode loss and index over 16 mm. Electrode loss +30 % gives -3.07 dB; line capacitance +10 % (index +5 %) gives -3.17 dB; V pi L 10 % worse gives -2.73 dB. Shorter electrodes cost 0.1 dB (14.1 mm) and 0.3 dB (12.1 mm, quick model); a chip limited to 10 mm costs about 1 dB (quick model).
- **Both**: no 3-D electromagnetic simulation yet, and the 20 um pillars need a waiver.

## Files
| | Silicon | Tantalate |
|---|---|---|
| PIC | `layout/out/pic.gds` | `ltoi/out/pic.gds` |
| EIC | `layout/out/eic_fill.gds` | `ltoi/driver/layout/out/eic_fill.gds` |
| Assembly | `layout/out/assembly.gds` | `ltoi/out/assembly.gds` |
| Values | `layout/design.json`, `results/tx.json`, `junction/junction.json` | `ltoi/design.json`, `ltoi/driver/layout/design.json` |
| Notes | `README.md` | `ltoi/README.md` |
