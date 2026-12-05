# Interview prep: questions I should be able to answer about this project

**1. Why a quarter model, and when would it be wrong?**
The geometry, heat load and boundaries are mirror-symmetric about x = 0 and y = 0, so a quarter carries all the information at 1/4 of the cells. It is wrong if the flow is not symmetric. The obvious case is fan swirl: the y = 0 plane passes through the fan axis, so I model the fan as a pressure jump without swirl. If swirl mattered I would run a half model.

**2. Why not just mesh everything with tetrahedra?**
The 71 channels are 1.5 mm wide. Five 0.3 mm tets across each gap means ~67 M cells in the channels alone. Splitting the air into slabs lets me sweep a quad mesh across each gap: 0.75-4.4 M cells for the whole quarter model.

**3. Your channels are laminar (Re ≈ 384). Why SST instead of laminar?**
The domain is not laminar everywhere: the fan jet and the open boundaries are turbulent. SST behaves sensibly at low Reynolds number near walls without wall functions. I also plan a run with the channel zones flagged laminar to show the choice does not change the answer.

**4. How did you choose the first cell height?**
From the channel wall shear at the operating point: τ = 6μU/h = 0.16 Pa, u_τ = 0.37 m/s, so y+ = 1 is 0.044 mm. A 10-layer sweep with bias factor 3 gives a 0.080 mm first cell (y+ ≈ 0.9 at its centroid). For laminar flow the real requirement is resolving the parabolic profile, and 10 cells does that.

**5. Why only 2 cells through a fin?**
Biot number across half the fin: h(t/2)/k = 8.4e-5. The temperature is uniform through the thickness. The gradient that matters runs along the fin height, which is resolved in-plane.

**6. Walk me through your die temperature estimate.**
Series resistances: liquid metal 0.001 K/W, vapour chamber through-thickness 0.031, heat pipes 0.0075, fins to air 0.0375 (effectiveness-NTU with fin efficiency 0.79). That totals 0.077 K/W, so 25 + 575 x 0.077 = 69 °C.

**7. Which assumption are you least sure of, and how do you know it matters?**
The vapour chamber's through-plane conductivity. Varying it ±50 % moves the die temperature from 63 to 87 °C, more than any other input. That is where I would spend calibration effort first.

**8. How did you get the fan operating point?**
I intersected an assumed quadratic fan curve with the stack's system curve: Shah & London apparent friction for developing laminar flow plus entry, exit and pipe-row losses. Result: 36.8 CFM at 11.0 Pa per fan.

**9. Why does the fan polynomial not need scaling in the quarter model?**
Fluent's fan boundary uses face-averaged velocity. Half the fan face has the same mean velocity as the whole face. A curve written in volume flow would have needed halving.

**10. Is the fin spacing sensible?**
Bejan & Sciubba's optimal spacing at the predicted pressure drop is 1.29 mm, and the model uses 1.5 mm. That is within 17 %, so the proportions are physically reasonable.

**11. How do you know the CAD is right?**
Every operation was checked against a hand-computed volume. Bodies always summed exactly to the enclosure, so there were no overlaps. The whole model was rebuilt independently in CadQuery and matched SolidCraft to better than 1e-9 on every body.

**12. What went wrong, and how did you catch it?**
The first split stopped the channel slabs at z = 14, which left 46 thin slots (11,638 mm³) between the fin tips inside the tet-meshed outer air. Every volume check passed. I caught it by asking what the mesher would actually see in the scoop region. The fix, capping the channels with the scoop sphere, is Geometry V2.

**13. How will you show mesh independence?**
Three meshes with refinement ratios 1.30 and 1.38. I report the Grid Convergence Index (Celik et al. 2008) for die temperature and fan mass flow, with a target GCI below 3 %. My GCI code reproduces Celik's worked example in the unit tests.

**14. What did AI do, and what did you do?**
I built the original CAD, set the scope (CFD-ready, Ansys toolchain, quarter symmetry) and reviewed every step, including catching the scoop-slot problem. The AI executed the CAD operations, wrote the scripts and drafted the docs under that supervision. The verification gates are documented in docs/06.

**15. What would you do next?**
Run the model ladder (A -> E), calibrate the effective conductivities against published load temperatures, finish Geometry V2, then study curved fins and a half model with a real fan in an MRF zone.
