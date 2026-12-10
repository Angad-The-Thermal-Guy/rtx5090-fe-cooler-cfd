# LinkedIn post (draft)

I spent the last few weeks taking apart a GPU cooler, on screen.

The NVIDIA RTX 5090 Founders Edition gets 575 W out of a two-slot card. I modelled its cooler from public teardowns, then prepared it for CFD in Ansys:

- Quarter-symmetry model with the conditions it relies on spelled out (including why the fan must be modelled without swirl)
- Split the air into 71 channel slabs so the 1.5 mm fin gaps can be sweep-meshed: the mesh estimate went from ~58 M tetrahedra to 0.75-4.4 M cells
- Hand calculations that predict the CFD before it runs: 37 CFM per fan, Re ≈ 384 in the channels, 69 °C at the die, and a fin gap within 17 % of the Bejan optimum
- Verified the geometry in two CAD kernels (agreement better than 1 part in a billion)

I used an AI agent to execute the CAD operations under my direction, and documented exactly who did what. My favourite moment was catching a meshing problem that every volume check had missed.

Fluent runs are next, and the results template is already waiting.

Repo: https://github.com/Angad-The-Thermal-Guy/rtx5090-fe-cooler-cfd

#CFD #Ansys #Fluent #ThermalEngineering #SimulationEngineering #MechanicalEngineering
