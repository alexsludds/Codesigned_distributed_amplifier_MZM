# Lithium tantalate design: O-band modulator and its driver chip

relOMA - TDECQ **-2.74 dB** on the full SSPRQ pattern. The PIC takes the 95 copper pillars of its own driver chip in `driver/`; the driver chip of the silicon design does not fit. Layers and optical cells come from the open Luxtelligence `ltoi300` kit (MIT, github.com/Luxtelligence/lxt_pdk_gf, commit d16db6a).

| File | What it is |
|---|---|
| `out/pic.gds` | **PIC**, 18.4 x 1.21 mm |
| `driver/layout/out/eic_fill.gds` | **EIC**, with fill, 6.67 x 0.59 mm. `eic.gds` is the same without fill, `eic.cdl` the LVS netlist |
| `out/assembly.gds` | PIC with the flipped driver chip on top |
| `design.json` | design values (electrode, terminations, Tx taps, level table) |
| `docs/` | annotated layout, eyes, response |

## Layout
Drawn from the GDS file by `layout/annotate.py lt`. Red boxes mark the zoomed areas.

![Annotated layout of the tantalate chip with four zoomed areas](docs/layout.png)

## How it fits the bump map
The rail bumps CP and CN sit at y = -/+68 um. Each arm runs in a 5.5 um gap on the **same** side of its own rail, so opposite rail voltages push the two arms in opposite directions. Both rails sit at 3.3 V dc; that field is the same in both arms and cancels. The VA bump, the anode supply in a silicon PIC, lands on the centre ground: tie VA to 0 V. Grounds are tied together by 37 Metal2 bridges over the rails.

## Result (transistor-level driver, 106.25 GBd PAM4, 60 C, 802.3dj draft TDECQ, modulator only)
| | silicon design | lithium tantalate |
|---|---|---|
| **relOMA - TDECQ, full SSPRQ, 11 uH supply choke** | -4.89 dB | **-2.74 dB** |
| relOMA - TDECQ, 70 GHz SerDes | -4.78 dB | **-2.57 dB** |
| relOMA - TDECQ, 55 GHz SerDes | -4.95 dB | -2.74 dB |
| TDECQ / relOMA (70 GHz) | 1.83 / -2.95 dB | 1.89 / -0.68 dB |
| Extinction ratio | 10.2 dB | 15.0 dB |
| Loss of the modulated arms | 2.00 dB (6 dB/cm assumed) | 0.32 dB |
| Modulated length | 3.3 mm | 16.0 mm |
| PIC length | 7.3 mm | 18.4 mm |

All rows except the first, and the figures below, use a 183-symbol pattern. relOMA is the OMA divided by the power of the light entering the modulated section. With the approved passive losses both columns drop by the same 0.34 dB on chip.

- 15 corners: -2.39 to -3.20 dB. Two unseen data patterns: -2.40 and -2.57 dB.
- Electrode loss +30 %: -3.07. Electrode index +5 %: -3.17. V pi L 10 % worse: -2.73. Stations off: -2.87.
- Shorter electrodes: 14.1 mm (16.5 mm chip) gives -2.68 dB; 12.1 mm is about 0.3 dB worse (quick model); one short enough for a 10 mm chip about 1 dB worse (quick model).
- Stability: all 30 kick tests ring down. Two fast-corner cases end above the 0.01 mV limit: base loops x1.6 (0.039 mV) and 100 pH of supply inductance (0.014 mV, about the same as with silicon). The rails are only 9 um wide under the head for this reason: with 17 to 27 um the driver rang at 104 GHz.

## Assumptions to confirm with the foundry
- **Metal**: 0.9 um gold on both levels, Metal1 at the slab level, Metal2 1 um above it. The kit does not state these for `ltoi300`; 0.9 um is its niobate value. This height reproduces the kit's V pi L within 10 % and its index match.
- **Resistor layer**: 2.58 ohm/sq, inferred from the kit's own termination.
- **Pillars on Metal2**: the kit has no bump layer or bump rules; layer 100/0 marks the landing sites.
- **Design rules**: no foundry deck is included in the open kit. `check.py` covers pillar match, shorts, opens, floating metal, resistor ends, 4 um width and space, via enclosure and metal-to-light distance.
- Chip sizes in the kit are 5, 10 or 20 mm, so this needs a 20 mm chip or its own dicing.
- Electrode from 2-D field solutions, no 3-D simulation. V pi L used: 2.14 V cm push-pull (own calculation; the kit says 2.2 for its electrode).

## Rebuild
`layout.py EIC.json design.json out`, `check.py EIC.json out EIC.gds`, `assembly.py out EIC.gds`, `verify.py design.json nominal|sens|corners|stab SHARD OF`. The bump map is read from the EIC.json argument (here `driver/layout/out/eic.json`), so it can follow a later driver chip; the electrode must then be re-tuned (`sm.py opt`, `tune.py`). `driver/` holds the driver chip, its layout generator (`driver/layout/eic.py`) and its transistor-level link model. `runv.sh design.json` runs all checks; `eye.py` and `../layout/annotate.py lt` draw the pictures.
