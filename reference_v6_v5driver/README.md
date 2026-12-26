# Version 6 before the driver was re-tuned (replaced)

The first silicon PIC for 6 dB/cm, on the unchanged driver chip of version 5 (`../reference_v5/eic_fill.gds`). Same loss assumption and junction as the current version 6 (`../README.md`).

| | This design | Current version 6 |
|---|---|---|
| **relOMA - TDECQ, full SSPRQ, 11 uH supply choke** | -5.11 dB | **-4.89 dB** |
| TDECQ / relOMA / ER | 1.99 / -3.11 / 12.2 dB | 1.97 / -2.92 / 10.2 dB |
| relOMA - TDECQ, SSPRQ, 1 uH choke only | -6.40 dB | -6.10 dB |
| relOMA - TDECQ, 183-symbol pattern | -4.97 dB | -4.78 dB |
| Junction length | 4.19 mm | 3.27 mm |

Corners on the 183-symbol pattern: -4.80 to -5.57 dB. It was replaced because re-tuning driver and PIC together gained 0.2 dB with 2 dB less extinction ratio.
