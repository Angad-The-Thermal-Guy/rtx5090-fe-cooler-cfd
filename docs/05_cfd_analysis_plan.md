# 5. CFD analysis plan

**Status:** Geometry V1 is prepared and verified. Meshing and Fluent runs are next. This page is the plan I will follow, and [`results/`](../results/) holds the template the results go into.

## Questions the simulation must answer

1. What is the die temperature at 575 W with a 25 °C inlet, and how close is my hand calculation (69.2 °C)?
2. Where does the heat actually go: how much leaves through the fan-cooled outer stack, and how much through the centre stack that my hand calc ignores?
3. Is the fan operating point (predicted 37 CFM and 11 Pa per fan) consistent with the full 3D flow, including spill around the stack?
4. Which uncertain inputs matter most once the physics is fully coupled (the hand calc says the vapour chamber's through-plane conductivity)?

## Why a quarter model is valid

The quarter model cuts the cell count by 4x. Using it is a claim about the physics, so here are the conditions it rests on:

| Condition | Holds? | How |
|---|---|---|
| Geometry mirror-symmetric about x = 0 | Yes | Slot centres on odd integers put a fin centred on x = 0; stacks, pipes, VC and domain symmetric |
| Geometry mirror-symmetric about y = 0 | Yes | Pipes at y = 0, ±22, ±44; slots ±59.5; scoop and fan centred on y = 0 |
| Heat load symmetric | Yes | Uniform flux on a pad centred at the origin |
| Boundary conditions symmetric | Yes | Same inlet, outlet and open boundaries on all sides |
| Flow symmetric | **Only if the fan has no swirl** | A spinning fan is not mirror-symmetric. I model it as a pressure jump without swirl. The x = 0 plane would also need the two real fans to counter-rotate |
| No large-scale unsteadiness that breaks symmetry | Assumed | Low Re in the channels; checked by a half-model run if budget allows |

What I give up: swirl-driven asymmetry under the fan and any asymmetric flow structures. What I keep: the conduction path, the fin heat transfer and the stack pressure drop, which are what set the die temperature.

## Model ladder

| Model | What | Cells (est.) | Purpose | Licence |
|---|---|---|---|---|
| A | One 1.5 mm channel between two half-fins, isothermal walls, uniform inflow at 2.12 m/s | ~90 k | Validate the mesh recipe against Shah & London (f_app·Re = 29.1) and Stephan (Nu = 8.23) | Any |
| B | One fin + one channel, periodic in x, fed by pipe-wall temperature | ~200 k | Check the fin efficiency (0.79) and h (73.5 W/m²K) | Any |
| C | Quarter model, coarse | 0.75 M | First full answer | Student (~1.05 M cap) or Research |
| D | Quarter model, medium + fine | 1.65 M / 4.37 M | Mesh independence (GCI) | Research |
| E | Sensitivity runs on the medium mesh | 1.65 M each | VC through-plane k (100 / 400), fan curve -20 %, laminar channel zones, Geometry V2 | Research |

Models A and B are worth doing even with plenty of compute. They tell me whether a disagreement in model C comes from the mesh recipe or from the physics.

## Mesh independence

Three meshes (coarse, medium, fine) with refinement ratios 1.30 and 1.38. I will report the Grid Convergence Index of Celik et al. (2008) for the die maximum temperature and the fan mass flow. `results/build_results.py` computes the observed order p, the Richardson-extrapolated value and GCI_fine automatically; the implementation reproduces Celik's worked example in the unit tests.

**Target:** GCI_fine < 3 % on die temperature rise.

## Validation and acceptance

| Check | Pass criterion |
|---|---|
| Energy balance | Heat out = 143.75 W ± 0.5 % |
| Model A vs correlations | Nu and f_app·Re within ±10 % |
| Model B fin efficiency | Within ±10 % of 0.79 |
| Monitors | Flat for 200 iterations |
| Mesh quality | Orthogonal quality > 0.1, skewness < 0.95 after polyhedral conversion |
| Plausibility | Die temperature of the same order as published reviews of the card under load (with the caveat that reviews measure in a case and report the GPU sensor, not my pad) |

## Risks and what I will do about them

| Risk | Mitigation |
|---|---|
| Pyramids at the sweep-tet interface are skewed | Relax bias to 2, polyhedral conversion, non-conformal interfaces (docs/03) |
| Cell count above my licence | Model ladder starts small; coarse quarter fits the newer Student cap |
| Effective conductivities wrong | Sensitivity runs bracket them; results are reported as a range, not a single number |
| Thin inter-tip slots (V1) inflate the outer-air mesh | Geometry V2 removes them; the comparison run is in the template |
| Solid temperatures converge slowly | Larger pseudo-time scale on the solid zones |

## Deliverables

1. `results/results.yaml` filled in, `results/RESULTS.md` regenerated.
2. Five figures: solid temperatures, velocity on y = 30 mm, fan pathlines, fin heat flux, residuals and monitors.
3. A short write-up: where the hand calculation held, where it did not, and why.
