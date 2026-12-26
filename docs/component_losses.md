# Optical losses

| On the silicon chip | Loss | Basis |
|---|---|---|
| Junction and arms, 3.27 mm | **2.00 dB** | assumed 6 dB/cm in the doped guide (5.5 dB/cm doping, 0.5 dB/cm guide), 0.5 dB/cm elsewhere |
| Input and output guides, 1.7 mm wide + 1.4 mm narrow | **0.10 dB** | wide and SiN guides at 0.15 dB/cm, single-mode silicon at 0.5 dB/cm in the short bends. SiN measured at 0.13 to 0.15 dB/cm at 1310 nm on 300 mm wafers [1] |
| 1x2 splitter | **0.10 dB** | adiabatic or shape-optimised. Adiabatic 3 dB couplers: about 0.2 dB in the C band [2]; an O-band one is reported far below 0.1 dB, but only the search abstract was readable [3] |
| 2x2 output combiner | **0.10 dB** | as above |
| Rib-to-strip transitions, 2 in the path | **0.04 dB** | 0.002 to 0.03 dB each reported for strip-rib adapters [4] |
| **On-chip total** | **2.34 dB** | |

The headline relOMA includes only the junction and arm loss. The "on chip" columns in the README add the other 0.34 dB. The tantalate arms lose 0.32 dB (0.2 dB/cm); the same 0.34 dB of passives is assumed there.

The two 3 dB couplers are the aggressive items: 0.10 dB is not a value found in a foundry design kit. 0.20 dB each would be the conservative choice (0.20 dB more in total).

1. https://www.mdpi.com/2304-6732/13/1/100
2. https://opg.optica.org/oe/fulltext.cfm?uri=oe-26-23-29873&id=400657
3. https://www.researchgate.net/publication/370378330_Adiabaticity_Engineered_Silicon_Polarization_Independent_3-dB_Coupler_for_the_O-band
4. "Ultra Low Loss Waveguide Transitions for Reticle-Scale Silicon Nanophotonic Routing" (abstract; wavelength not stated)
