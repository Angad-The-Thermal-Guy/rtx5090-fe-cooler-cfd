# Assumptions and sources

> **Disclaimer.** This is an independent personal engineering study. It is not affiliated with, endorsed by or based on confidential information from NVIDIA. "GeForce", "RTX" and "Founders Edition" are trademarks of NVIDIA Corporation and are used only to identify the product studied. All geometry is my own model built from public information; all images in this repository are renders of my model, not NVIDIA material.

## What is public, and what my model assumes

| Item | Public information | My model | Type |
|---|---|---|---|
| Airflow layout | Both fans blow through their fin stacks ("Double Flow Through"), enabled by a compact main board plus separate PCIe and display boards | Two outer stacks open top and bottom; PCB not modelled | Matches / simplified |
| Heat load | 575 W total graphics power | 575 W, all at the die pad | Public / conservative |
| Vapour chamber | One plate contacting GPU, 16 GDDR7 packages and VRM power stages; NVIDIA calls it a 3D vapour chamber | 116 x 100 x 6 mm plate + 34 x 38 x 2 mm pedestal; heat only at the pedestal | Simplified |
| Heat pipes | Five 8 mm copper pipes soldered to the vapour chamber | 5 x Ø8 mm, exact fit | Matches |
| Fin stacks | Two (TechPowerUp) or three (TweakTown); der8auer counts 58 differently bent fins per stack | Three stacks, straight fins at 2 mm pitch (46/50/46) | Disputed count / simplified |
| Interface material | Liquid metal with a sealing gasket | Not in CFD geometry; 50 µm at 40 W/m·K in the hand calc | ASSUMED values |
| Card size | 304 x 137 x 40 mm, dual slot | Cooler 296 x 120 x 38 mm | Estimated |
| Fan | Not published | Ø90 mm zone; quadratic curve 45 Pa / 0.020 m³/s | ASSUMED |
| Effective conductivities | Not published | Heat pipe 20,000 axial; VC 8,000 in-plane / 200 through (W/m·K) | ASSUMED; bracketed in sensitivity |
| Ambient | - | 25 °C open bench | ASSUMED |

## Product sources

- TechPowerUp, *NVIDIA GeForce RTX 5090 Founders Edition Unboxing*, p. 3: https://www.techpowerup.com/review/nvidia-geforce-rtx-5090-founders-edition-unboxing/3.html
- TechPowerUp, *RTX 5090 Founders Edition Review*, teardown: https://www.techpowerup.com/review/nvidia-geforce-rtx-5090-founders-edition/4.html
- Tom's Hardware, *Nvidia GeForce RTX 5090 review*, p. 2: https://www.tomshardware.com/pc-components/gpus/nvidia-geforce-rtx-5090-review/2
- Tom's Hardware, liquid metal and 575 W: https://www.tomshardware.com/pc-components/gpus/nvidias-blackwell-flagship-gpu-uses-liquid-metal-instead-of-thermal-paste-to-reign-in-the-575w-tgp
- KitGuru, *Nvidia details the GeForce RTX 50 Founders Edition "Double Flow Through" cooler*: https://kitguru.net/components/cooling/joao-silva/nvidia-details-the-geforce-rtx-50-founders-edition-double-flow-through-cooler
- TweakTown, *RTX 50 Founders Edition thermal solution teardown*: https://www.tweaktown.com/news/102629/nvidias-new-geforce-rtx-50-founders-edition-thermal-solution-teardown-dual-slot-600w-cooling/index.html
- TweakTown, *der8auer reverse-engineers the RTX 5090 Founders Edition*: https://www.tweaktown.com/news/102559/der8auer-reverse-engineers-nvidia-geforce-rtx-5090-founders-edition-blown-away-with-findings/index.html
- Notebookcheck, *Nvidia shares what makes the Founders Edition RTX 5090 special*: https://www.notebookcheck.net/Nvidia-shares-what-makes-the-Founders-Edition-RTX-5090-special.951354.0.html
- HotHardware, *RTX 5090 Founders Edition review*: https://hothardware.com/reviews/nvidia-geforce-rtx-5090-review
- PC Gamer, *Quad-slot prototype enabled Nvidia's dual-slot cooler*: https://www.pcgamer.com/hardware/graphics-cards/quad-slot-prototype-enabled-nvidia-to-achieve-mission-impossible-with-rtx-5090-gpus-dual-slot-cooler

## Engineering references

- R. K. Shah and A. L. London, *Laminar Flow Forced Convection in Ducts*, Academic Press, 1978. Apparent friction for developing flow; Stephan's Nusselt correlation for parallel plates.
- W. M. Kays and A. L. London, *Compact Heat Exchangers*, 3rd ed., McGraw-Hill, 1984. Entrance and exit loss coefficients.
- A. Bejan and E. Sciubba, "The optimal spacing of parallel plates cooled by forced convection," *Int. J. Heat Mass Transfer* 35 (1992) 3259-3264.
- I. B. Celik et al., "Procedure for estimation and reporting of uncertainty due to discretization in CFD applications," *J. Fluids Eng.* 130 (2008) 078001.
- T. L. Bergman, A. S. Lavine, F. P. Incropera, D. P. DeWitt, *Fundamentals of Heat and Mass Transfer*, 8th ed., Wiley. Fin efficiency, effectiveness-NTU.
- Ansys Learning Forum threads on Student licence cell limits (512k in older releases; about 1.05 M reported in newer ones).
