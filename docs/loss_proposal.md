# Optical component losses (approved 2026-12-25)

Version 4 has 1.52 dB of junction and arm loss, so its on-chip total is 1.86 dB with the values below. Version 5 has 0.93 dB, so 1.27 dB on chip. The table was written for version 3 (1.42 dB).

| Component | Assumed before | Approved | Basis |
|---|---|---|---|
| Input and output guides on the chip, 1.7 mm wide + 1.4 mm narrow | 0.15 dB (0.5 dB/cm) | **0.10 dB** (wide and SiN guides at 0.15 dB/cm, single-mode silicon kept at 0.5 dB/cm in the short bends) | SiN measured at 0.13 to 0.15 dB/cm at 1310 nm on 300 mm wafers [1] |
| 1x2 splitter | 0.30 dB | **0.10 dB** (adiabatic or shape-optimised) | adiabatic 3 dB couplers: about 0.2 dB in the C band [2]; an O-band one is reported far below 0.1 dB, but only the search abstract was readable [3] |
| 2x2 output combiner | 0.30 dB | **0.10 dB** (adiabatic) | as above |
| Rib-to-strip transitions, 2 in the path | not counted | **0.04 dB** (0.02 dB each) | 0.002 to 0.03 dB reported for strip-rib adapters [4] |
| Undoped part of the arms | 0.30 dB (0.5 dB/cm) | 0.30 dB, unchanged | the value you gave |
| Doping loss of the junction, 5.5 mm | 1.12 dB | 1.12 dB, unchanged | junction simulation |
| **On-chip total** | **2.17 dB** | **1.76 dB** | 0.41 dB less |
| Fibre edge coupler, each | not counted | **1.0 dB** | below 0.87 dB (TE) and 1.0 dB (TM) reported on a 300 mm O-band platform, abstract only [5]; imec quotes about 1.5 dB as typical [6] |

The two 3 dB couplers are the aggressive items: 0.10 dB is not a value found in a foundry design kit. 0.20 dB each would be the conservative choice (on-chip total 1.96 dB).

1. https://www.mdpi.com/2304-6732/13/1/100
2. https://opg.optica.org/oe/fulltext.cfm?uri=oe-26-23-29873&id=400657
3. https://www.researchgate.net/publication/370378330_Adiabaticity_Engineered_Silicon_Polarization_Independent_3-dB_Coupler_for_the_O-band
4. "Ultra Low Loss Waveguide Transitions for Reticle-Scale Silicon Nanophotonic Routing" (abstract; wavelength not stated)
5. https://www.researchgate.net/publication/399690746_Sub-1_dB_loss_and_polarization-insensitive_O-band_edge_coupler_for_standard_single-mode_fiber_on_a_300_mm_silicon_photonics_platform
6. https://www.imec-int.com/en/articles/interfacing-silicon-photonics-high-density-co-packaged-optics
