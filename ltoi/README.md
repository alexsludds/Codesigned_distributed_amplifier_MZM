# O-band lithium tantalate modulator for the version 4 driver chip

A drop-in alternative to the silicon PIC: same 95 copper pillars, same positions, no change to the driver chip. Layers and optical cells come from the open Luxtelligence `ltoi300` kit (MIT, github.com/Luxtelligence/lxt_pdk_gf, commit d16db6a).

| File | What it is |
|---|---|
| `out/pic.gds` | **PIC**, 16.5 x 1.21 mm |
| `out/assembly.gds` | PIC with the flipped driver chip on top |
| `design.json` | design values (electrode, terminations, Tx taps, level table) |
| `docs/` | layout pictures, eyes, response |

## How it fits the bump map
The rail bumps CP and CN sit at y = -/+68 um. Each arm runs in a 5.5 um gap on the **same** side of its own rail, so opposite rail voltages push the two arms in opposite directions. Both rails sit at 3.3 V dc; that field is the same in both arms and cancels. The old anode bump (VA) now lands on the centre ground: tie VA to 0 V. Grounds are tied together by 33 Metal2 bridges over the rails.

## Result (transistor-level driver, 106.25 GBd PAM4, 60 C, 802.3dj draft TDECQ, modulator only)
| | silicon version 4 | lithium tantalate |
|---|---|---|
| OMA - TDECQ, 70 GHz SerDes | -4.10 dB | **-2.70 dB** |
| OMA - TDECQ, 55 GHz SerDes | -4.24 dB | -2.88 dB |
| TDECQ / OMA (70 GHz) | 1.70 / -2.40 dB | 1.97 / -0.73 dB |
| Extinction ratio | 11.0 dB | 13.5 dB |
| Loss of the modulated arms | 1.52 dB | 0.28 dB |
| Modulated length | 5.7 mm | 14.1 mm |
| PIC length | 10.1 mm | 16.5 mm |

With the approved passive losses both columns drop by the same 0.34 dB on chip and 2.34 dB fibre to fibre.

- 15 corners: -2.50 to -3.34 dB. Two unseen data patterns: -2.56 and -2.64 dB.
- Electrode loss +30 %: -3.21. Electrode index +5 %: -3.36. V pi L 10 % worse: -2.89. Stations off: -2.96.
- An electrode short enough for a 10 mm chip is about 1 dB worse (quick model).
- Stability: all 30 kick tests ring down. Three fast-corner cases (base loops x1.6; crossed capacitors x1.4; loops x1.3 with capacitors x1.15) ring down more slowly than with the silicon PIC. The rails are only 9 um wide under the head for this reason: with 17 to 27 um the driver rang at 104 GHz.

## Assumptions to confirm with the foundry
- **Metal**: 0.9 um gold on both levels, Metal1 at the slab level, Metal2 1 um above it. The kit does not state these for `ltoi300`; 0.9 um is its niobate value. This height reproduces the kit's V pi L within 10 % and its index match.
- **Resistor layer**: 2.58 ohm/sq, inferred from the kit's own termination.
- **Pillars on Metal2**: the kit has no bump layer or bump rules; layer 100/0 marks the landing sites.
- **Design rules**: no foundry deck is included in the open kit. `check.py` covers pillar match, shorts, opens, floating metal, resistor ends, 4 um width and space, via enclosure and metal-to-light distance.
- Chip sizes in the kit are 5, 10 or 20 mm, so this needs a 20 mm chip or its own dicing.
- Electrode from 2-D field solutions, no 3-D simulation. V pi L used: 2.14 V cm push-pull (own calculation; the kit says 2.2 for its electrode).

## Rebuild
`layout.py EIC.json design.json out`, `check.py EIC.json out EIC.gds`, `assembly.py out EIC.gds`, `verify.py design.json nominal|sens|corners|stab SHARD OF`. The bump map is read from the EIC.json argument (here `v4/layout/out/eic.json`), so it can follow a later driver chip; the electrode must then be re-tuned (`sm.py opt`, `tune.py`). `v4/` is a frozen copy of the version 4 link model.
