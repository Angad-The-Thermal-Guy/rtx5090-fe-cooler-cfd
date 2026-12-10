<h1 align="center">RTX 5090 Founders Edition Cooler: from teardown photos to a CFD-ready model</h1>

<p align="center">
  <b>How I modelled a 575 W, two-slot GPU cooler, prepared it for Ansys Fluent, and predicted the answer before running it.</b><br/>
  Independent study by Angad · M.Eng. Mechanical & Industrial Engineering, University of Toronto
</p>

<p align="center">
  <img alt="Status" src="https://img.shields.io/badge/geometry-V1%20verified-2ea44f">
  <img alt="Status" src="https://img.shields.io/badge/geometry%20V2-in%20progress-f2a600">
  <img alt="Status" src="https://img.shields.io/badge/Fluent%20runs-planned-lightgrey">
  <img alt="Tests" src="https://img.shields.io/badge/tests-7%20passing-2ea44f">
  <img alt="Tools" src="https://img.shields.io/badge/Ansys-Meshing%20%7C%20Fluent%202025%20R2-ffb71b">
  <img alt="Tools" src="https://img.shields.io/badge/CAD-SolidCraft%20%7C%20CadQuery-257de0">
  <img alt="Python" src="https://img.shields.io/badge/Python-PyFluent%20%7C%20NumPy-3776ab">
</p>

<table>
<tr>
<td width="50%"><img src="gifs/turntable.gif" alt="Turntable of my cooler model"/></td>
<td width="50%"><img src="gifs/exploded_slice.gif" alt="Exploded slice: channel slabs and fin plates"/></td>
</tr>
<tr>
<td align="center"><sub>My cooler model: 3 fin stacks, vapour chamber, 5 x Ø8 mm heat pipes, fan zones</sub></td>
<td align="center"><sub>The meshing idea: every 1.5 mm air gap becomes its own sweepable slab</sub></td>
</tr>
</table>

## In 30 seconds

- I built a CAD model of the RTX 5090 FE cooler from public teardowns and turned it into a **CFD-ready quarter model** for conjugate heat transfer in Ansys Fluent.
- I **cut the mesh estimate from ~58 million tetrahedra to 0.75-4.4 million cells** using quarter symmetry and a sweep decomposition of the 71 fin channels.
- Before running any CFD, I **predicted the answer from first principles**: 36.8 CFM per fan, Re ≈ 384 in the channels, **69 °C at the die** at 575 W. The fin gap turns out to be within 17 % of the Bejan optimum.
- I **verified the geometry in two independent CAD kernels**. SolidCraft and CadQuery agree on every one of 153 bodies to better than 1 part in 10⁹.
- I used an **AI agent to execute CAD operations under my direction**, and documented exactly who did what, including a meshing problem I caught that every volume check had missed.

| Key number | Value | Where it comes from |
|---|---|---|
| Heat load | 575 W | Public total graphics power, applied at the die (conservative) |
| Predicted die temperature | **69.2 °C** (25 °C inlet) | [Resistance network](docs/01_design_rationale.md#the-whole-heat-path-predicted) |
| Fan operating point | 36.8 CFM, 11.0 Pa per fan | Fan curve ∩ Shah & London system curve |
| Channel flow | 2.12 m/s, Re = 384 (laminar) | D_h = 3 mm |
| Fin efficiency | 0.79 | m = 36.6 m⁻¹, two fin lengths |
| Mesh, quarter model | 0.75 / 1.65 / 4.37 M cells | Coarse / medium / fine sweep |
| CAD verification | < 1e-9 relative difference | 153 bodies, two kernels |

## Contents

1. [Why the real cooler looks the way it does](#1-why-the-real-cooler-looks-the-way-it-does)
2. [How the geometry evolved, decision by decision](#2-how-the-geometry-evolved-decision-by-decision)
3. [Meshing strategy: why I split the air into 71 slabs](#3-meshing-strategy-why-i-split-the-air-into-71-slabs)
4. [Predicting the answer before the simulation](#4-predicting-the-answer-before-the-simulation)
5. [Fluent setup](#5-fluent-setup)
6. [CFD analysis plan and results status](#6-cfd-analysis-plan-and-results-status)
7. [Verification](#7-verification)
8. [How I used AI](#8-how-i-used-ai)
9. [Explore and reproduce](#9-explore-and-reproduce)

---

## 1. Why the real cooler looks the way it does

**The constraint:** move ~575 W from a ~750 mm² die (about 77 W/cm²) through a card only 40 mm thick, quietly. Each feature answers part of that problem.

<table>
<tr>
<td width="33%"><img src="renders/hero_cutaway.png" alt="Cutaway"/><br/><sub><b>Double flow-through.</b> A compact main board frees both ends of the card, so both fans blow straight through their fin stacks. Short, straight channels mean only ~11 Pa of pressure drop, so the fans can run slow and quiet.</sub></td>
<td width="33%"><img src="renders/closeups/vapour_chamber_pedestal.png" alt="Vapour chamber"/><br/><sub><b>Vapour chamber.</b> Spreads a 77 W/cm² hot spot before it reaches the fins. In my model its through-plane conductivity is the single most influential unknown.</sub></td>
<td width="33%"><img src="renders/closeups/heatpipe_in_bore_section.png" alt="Heat pipes through a fin"/><br/><sub><b>Five Ø8 mm heat pipes.</b> They move heat sideways to the fan-cooled stacks: ten pipe legs at ~58 W each.</sub></td>
</tr>
<tr>
<td><img src="renders/closeups/fin_pitch_corner.png" alt="Fin pitch"/><br/><sub><b>0.5 mm fins at 2 mm pitch.</b> The 1.5 mm gap is within 17 % of the Bejan optimal spacing (1.29 mm) at this pressure drop.</sub></td>
<td><img src="renders/closeups/fan_scoop_and_zone.png" alt="Fan scoop"/><br/><sub><b>Spherical fan scoop.</b> A 4 mm-deep, 90 mm dish gives the fan hub clearance inside two slots, and sets my fan-zone diameter.</sub></td>
<td><img src="renders/closeups/centre_stack_blind_channels.png" alt="Centre stack"/><br/><sub><b>Centre stack on the vapour chamber.</b> Its channels are closed at the bottom and ends, so air can only use the top. The CFD will show how much heat it really sheds.</sub></td>
</tr>
</table>

Full reasoning, numbers and sources: **[docs/01_design_rationale.md](docs/01_design_rationale.md)**.

> **Where my model differs from the real card.** The real stacks have 58 individually bent fins each; mine are straight (46/50/46). Sources disagree on the stack count: TechPowerUp describes two fin stacks, TweakTown three heatsinks. I kept my original three-stack model. The PCB, memory and VRM heat are not modelled. All of this is listed in [docs/assumptions_and_sources.md](docs/assumptions_and_sources.md).

## 2. How the geometry evolved, decision by decision

![Geometry evolution](renders/geometry_evolution_strip.png)

```mermaid
flowchart LR
  S0[S0 Original CAD<br/>9 bodies] --> S1[S1 Defeatured<br/>M3 holes removed]
  S1 --> S2[S2 Flow domain<br/>fluid = box - solids]
  S2 --> S3[S3 Quarter model<br/>2 symmetry planes]
  S3 --> S4[S4 Sweep split<br/>153 bodies]
  S4 -->|released| V1[(Geometry V1)]
  V1 -.->|work in progress| V2[(Geometry V2<br/>scoop-capped channels)]
```

| Stage | Decision | Effect |
|---|---|---|
| S1 | Remove M3 mount holes | No flow effect; avoids tiny cells |
| S2 | Fluid = enclosure - solids - fan zones | 20.19 L of air, no trapped pockets, exact volume conservation |
| S3 | Quarter symmetry (x = 0, y = 0) | 4x fewer cells; air faces 1,747 -> 581 |
| S4 | 71 channel slabs + 73 fin plates | ~58 M tets -> 0.75-4.4 M swept cells |
| V2 (WIP) | Cap channels with the scoop sphere | Removes 11,638 mm³ of thin slots (~3.7 M tets) left by V1 |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="renders/charts/cells_by_stage_dark.png">
  <img src="renders/charts/cells_by_stage_light.png" alt="Cells by stage">
</picture>

<details>
<summary><b>The problem I caught in V1, and the V2 fix</b></summary>

<br/>

![Thin slots in V1](renders/stages/geometry_v2_wip_scoop_slots.png)

Every volume check on the V1 split passed. But when I asked what the mesher would actually see where the fins rise above the z = 14 split plane into the fan scoop, the answer was **46 slots, 1.5 mm wide, holding 11,638 mm³ of air** (red), still inside the tet-meshed outer-air body. That would cost ~3.7 M tetrahedra, which is the very problem the split was meant to solve. The fix is to cap each channel with the scoop sphere instead of a flat plane. A sweep only needs matching topology on the two side faces, not identical shapes.

![V1 vs V2](diagrams/04_scoop_split_v1_vs_v2.svg)

</details>

Full stage-by-stage write-up: **[docs/02_geometry_evolution.md](docs/02_geometry_evolution.md)**.

## 3. Meshing strategy: why I split the air into 71 slabs

![Split boxes](diagrams/01_split_boxes_top_view.svg)

Fins wall every 1.5 mm gap off from its neighbours. Cutting the air with two boxes therefore leaves **each gap as its own body**. Each one can be meshed once on its side face and **swept** across the gap in 10 biased layers.

![Sweep detail](diagrams/03_channel_sweep_detail.svg)

<details>
<summary><b>The math behind the settings</b></summary>

<br/>

| Choice | Calculation | Result |
|---|---|---|
| First cell (bias 3, N = 10) | a(1 + r + r² + r³ + r⁴) = 0.75 mm, r = 3^(1/4) | **0.080 mm** |
| Wall resolution | τ = 6μU/h = 0.16 Pa, u_τ = 0.37 m/s, y(y⁺=1) = ν/u_τ | 0.044 mm, so first-cell y⁺ ≈ 0.9 at its centroid |
| Cells through a fin | Bi = h(t/2)/k = 73.5 x 0.00025 / 220 | 8.4e-5, so 2 cells are enough |
| In-plane size | L_th = 0.05 Re Pr D_h = 41 mm > 36 mm fin | Developing flow everywhere: keep ≤ 1 mm |
| Mesh-study ratios | r = (N_fine / N_coarse)^(1/3) | 1.30 and 1.38 (≥ 1.3 for GCI) |

</details>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="renders/charts/mesh_budget_dark.png">
  <img src="renders/charts/mesh_budget_light.png" alt="Mesh budget">
</picture>

Details, named selections and the sweep-to-tet transition plan: **[docs/03_meshing_strategy.md](docs/03_meshing_strategy.md)**.

## 4. Predicting the answer before the simulation

I don't want to run CFD to find out what happens; I want to run it to check what I expect. [`analysis/cooler_calcs.py`](analysis/cooler_calcs.py) uses standard correlations, each unit-tested against its textbook limit.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="renders/charts/operating_point_dark.png">
  <img src="renders/charts/operating_point_light.png" alt="Fan operating point">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="renders/charts/resistance_network_dark.png">
  <img src="renders/charts/resistance_network_light.png" alt="Thermal resistance network">
</picture>

<details>
<summary><b>Equations used</b></summary>

<br/>

- **System curve:** Shah & London apparent friction for developing laminar flow between parallel plates, f_app·Re = 3.44/√x⁺ + (24 + 0.674/(4x⁺) - 3.44/√x⁺)/(1 + 2.9e-5 x⁺⁻²), plus entry (0.18), exit (0.06) and pipe-row (0.42) losses.
- **Heat transfer:** Stephan's mean Nusselt number for simultaneously developing flow, Nu = 7.55 + 0.024 x*^-1.14 / (1 + 0.0358 Pr^0.17 x*^-0.64), giving Nu = 8.23 and h = 73.5 W/m²K.
- **Fins:** η = tanh(mL)/(mL), with m = √(2h/kt), weighted over the 29 mm and 7 mm fin lengths above and below the pipe row: η = 0.79.
- **Air heating:** effectiveness-NTU, NTU = hηA/(ṁc_p) = 1.10, ε = 0.67.
- **Fin spacing:** Bejan & Sciubba, S_opt = 2.7 L Be^(-1/4), Be = ΔpL²/(μα) = 3.25e7, giving S_opt = 1.29 mm vs 1.5 mm in the model.

</details>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="renders/charts/sensitivity_dark.png">
  <img src="renders/charts/sensitivity_light.png" alt="Sensitivity">
</picture>

**What this tells me:** the vapour chamber's through-plane conductivity moves the answer more than everything else combined. That is where calibration effort, and a sensitivity run in Fluent, should go first.

## 5. Fluent setup

| Area | Choice | Why |
|---|---|---|
| Solver | Pressure-based, steady, double precision | Low-speed, conjugate, thin solids |
| Turbulence | k-ω SST (+ laminar-zone check) | Turbulent fan jet, laminar channels (Re 384) |
| Gravity | Off | Ri ≈ 0.010 |
| Heat source | 445,046 W/m² on the pad | 575 W full / 143.75 W on the quarter |
| Fan | Pressure jump Δp(v) = 45 - 4.553 v², no swirl | Face-velocity polynomial needs no quarter scaling |
| Heat pipes, VC | Orthotropic effective conductivity | 20,000 axial; 8,000 / 200 W/m·K |
| Convergence | Residuals + flat monitors + **energy balance within 0.5 %** | Residuals alone are not enough |

The full setup with derivations is in **[docs/04_fluent_setup.md](docs/04_fluent_setup.md)**. Every value lives in [`cfd/case.yaml`](cfd/case.yaml), which drives the PyFluent script [`cfd/pyfluent/setup_and_run.py`](cfd/pyfluent/setup_and_run.py).

## 6. CFD analysis plan and results status

| Model | What | Cells | Status |
|---|---|---|---|
| A | Single channel vs Shah & London / Stephan | ~90 k | Planned |
| B | One fin + channel: fin efficiency check | ~200 k | Planned |
| C | Quarter model, coarse | 0.75 M | Planned |
| D | Quarter model, medium + fine: GCI | 1.65 / 4.37 M | Planned |
| E | Sensitivity: VC k, fan curve, laminar zones, Geometry V2 | 1.65 M each | Planned |

**Results go in [`results/results.yaml`](results/results.yaml).** One command, `python results/build_results.py`, regenerates **[results/RESULTS.md](results/RESULTS.md)**. It fills in the hand-calc vs CFD comparison, energy-balance checks and the GCI mesh-convergence numbers (Celik et al. 2008). A by-hand version is in [results/RESULTS_TEMPLATE.md](results/RESULTS_TEMPLATE.md).

The quarter-model validity conditions, acceptance criteria and risks are in **[docs/05_cfd_analysis_plan.md](docs/05_cfd_analysis_plan.md)**.

## 7. Verification

| Check | Result |
|---|---|
| Every CAD step vs a hand-computed volume | Matched within 0.002 % |
| Bodies sum to the enclosure (no overlaps, nothing lost) | Exact: 5,183,640 mm³ in the quarter |
| SolidCraft vs independent CadQuery rebuild | 153 bodies, max relative difference < 1e-9 ([`cad/verification.json`](cad/verification.json)) |
| Correlations reproduce their limits; GCI code reproduces Celik's example | `pytest`: 7 passed |

## 8. How I used AI

I directed an AI agent (Anthropic's Claude) to execute CAD operations in SolidCraft, write the analysis and rendering scripts, and draft these docs. I built the original model and set the scope, including quarter symmetry and the Ansys toolchain. I reviewed every step and made the engineering calls, and I found the V1 thin-slot problem by asking the right question at the right time.

The full account, with the verification gates I used, is in **[docs/06_ai_workflow.md](docs/06_ai_workflow.md)**. The decision log records who decided what: **[docs/decision_log.md](docs/decision_log.md)**.

## 9. Explore and reproduce

**For a quick read:** a one-page summary is in [docs/case_study.pdf](docs/case_study.pdf), and [docs/interview_QA.md](docs/interview_QA.md) answers the 15 questions I would expect in an interview.

**In 3D:** click any STL in [`cad/stl/`](cad/stl) and GitHub opens a rotatable viewer. There is also an interactive viewer with part labels (GitHub Pages): `https://angad-the-thermal-guy.github.io/rtx5090-fe-cooler-cfd/site/`

**Reproduce everything:**

```bash
pip install -r requirements.txt
python cad/build_cooler.py          # rebuild, verify against SolidCraft, export STEP/STL
python analysis/cooler_calcs.py     # hand calculations -> analysis/hand_calcs.json
python analysis/make_plots.py       # charts (light + dark)
python scripts/make_renders.py      # renders, GIFs, GLB
python scripts/make_evolution.py    # geometry-evolution strip and GIF
python -m pytest -q tests           # 7 tests
python results/build_results.py     # results page from results/results.yaml
```

```
params/cooler.yaml       every dimension (single source of truth)
cad/                     SolidCraft originals, CadQuery rebuild, STEP, STL, verification.json
analysis/                assumptions.yaml, hand calculations, charts
cfd/                     case.yaml + PyFluent setup script
results/                 results.yaml (fill in), build_results.py, RESULTS.md, template
docs/                    design rationale, geometry evolution, meshing, Fluent setup, CFD plan, AI workflow, decisions, sources, interview Q&A
renders/ gifs/ diagrams/ images used above
site/                    interactive 3D viewer (GitHub Pages)
```

---

<sub><b>Disclaimer:</b> independent personal study, not affiliated with or endorsed by NVIDIA. GeForce, RTX and Founders Edition are NVIDIA trademarks, used only to identify the product studied. All geometry is my own model built from public information; all images are renders of my model. Fan curve, effective conductivities and ambient conditions are labelled assumptions. Sources: <a href="docs/assumptions_and_sources.md">docs/assumptions_and_sources.md</a>.</sub>

<sub>Other projects in this portfolio: PCHE for HVAC · BTMS battery module · Geothermal shell-and-tube heat exchanger (links to be added). Code: MIT. Docs and images: CC BY 4.0.</sub>
