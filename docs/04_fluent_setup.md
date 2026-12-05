# 4. Fluent setup (Ansys Fluent 2025 R2)

Every value here also lives in [`cfd/case.yaml`](../cfd/case.yaml), which [`cfd/pyfluent/setup_and_run.py`](../cfd/pyfluent/setup_and_run.py) reads to build the case. Status: **the script is written but has not been run yet**; see the note at its top.

## Mesh and general

| Setting | Choice | Reason |
|---|---|---|
| Precision | Double | Thin solids next to air in a conjugate case: temperature differences are small compared with absolute values |
| Mesh | Make Polyhedra (Convert Domain), then Check and Report Quality | Tets become polyhedra, swept hex/prism cells stay |
| Solver | Pressure-based, steady | Low-speed incompressible flow (Mach ~0.01) |
| Gravity | Off | Richardson number Ri = gβΔT·L/U² = 9.81 x (1/308) x 40 x 0.036 / 2.12² ≈ 0.010 << 1, so buoyancy is negligible next to the fan-driven flow |

## Models

| Model | Choice | Reason |
|---|---|---|
| Energy | On | Conjugate heat transfer |
| Viscous | k-ω SST | The fan jet and the open domain are turbulent, but the channels are laminar (Re = 384). SST handles low-Re walls without wall functions. **Check:** rerun with the channel zones flagged *Laminar Zone*; the results template has a row for it |
| Radiation | Off | Bare aluminium has emissivity ~0.05-0.1, and fin surfaces mostly see each other |

## Materials

| Material | Properties | Status |
|---|---|---|
| Air | Density: incompressible ideal gas; c_p 1006 J/kg·K; k 0.0242 W/m·K; μ 1.79e-5 Pa·s | Fluent defaults |
| Aluminium fin | ρ 2700, c_p 900, k 220 W/m·K | Assumed 1050-type alloy |
| Copper | ρ 8933, c_p 385, k 390 W/m·K | Standard |
| Heat pipe (effective) | Orthotropic k = 20,000 (axial, x) / 400 / 400 W/m·K | **Assumed**: typical effective values are 10⁴-10⁵; calibrate |
| Vapour chamber (effective) | Orthotropic k = 8,000 / 8,000 (in-plane) / 200 (through) W/m·K | **Assumed**: the most influential unknown (see sensitivity) |

All three pipes run along x, so a Cartesian orthotropic conductivity works for every pipe without defining a cylindrical system for each one.

## Boundary conditions

| Zone | Type | Values |
|---|---|---|
| `inlet` (z = +118) | Pressure inlet | 0 Pa gauge total; 25 °C; 5 % intensity, viscosity ratio 10 |
| `outlet` (z = -120) | Pressure outlet | 0 Pa; backflow 25 °C |
| `open_x`, `open_y` | Pressure outlet | 0 Pa; backflow 25 °C (lets the domain draw in air, like an open bench) |
| `sym_x0`, `sym_y0` | Symmetry | On fluid and solid faces. On a solid, symmetry means adiabatic, which is exactly what the mirror image implies |
| `heat_source` | Wall, heat flux | **445,046 W/m²** = 575 W / (34 x 38 mm). The quarter pad (17 x 19 mm) then receives 143.75 W = 575/4 automatically |
| Fluid-solid, solid-solid | Coupled walls | From Share Topology; optional contact resistance ~1e-5 m²K/W at pipe-bore joints |
| `fan` | Fan (interior face) | Pressure jump Δp(v) = 45 - 4.553 v² Pa, v in m/s; velocity limits 0-3.144 m/s; direction -z; **no swirl** |

### Deriving the fan polynomial

The assumed fan curve is quadratic: Δp(Q) = p_max (1 - (Q/Q_max)²), with p_max = 45 Pa and Q_max = 0.020 m³/s (about 42 CFM). Fluent's fan boundary works with the face-averaged normal velocity v, so I convert using the **full** fan disc area:

    A_fan = π (0.045)² = 6.362e-3 m²
    v_max = Q_max / A_fan = 3.144 m/s
    Δp(v) = 45 - (45 / 3.144²) v² = 45 - 4.553 v²

**Why this needs no scaling for the quarter model.** The jump depends on the mean velocity through the face. Half of the fan face has the same mean velocity as the whole face, so the same polynomial is correct. A curve written in terms of volume flow would have had to be halved. This is an easy mistake to make in symmetric models.

## Methods and controls

| Setting | Choice |
|---|---|
| Pressure-velocity coupling | Coupled, pseudo-transient |
| Gradient | Least-squares cell-based |
| Pressure | Second order |
| Momentum, energy | Second-order upwind |
| k, ω | First-order upwind for ~200 iterations, then second order |
| Initialisation | Hybrid |
| Iterations | 1,000-1,500 |

**If the solid temperatures converge slowly** (common in conjugate cases, where heat diffuses through copper much faster than the flow develops), give the solid zones a larger pseudo-time scale.

## Convergence: what "done" means

1. Residuals: continuity < 1e-4, energy < 1e-7.
2. The four report monitors (die max T, die mean T, fan mass flow, heat out) flat for the last 200 iterations.
3. **Energy balance:** heat leaving through the open boundaries = 143.75 W ± 0.5 %.

## Reports (they feed the results template)

| Report | Definition |
|---|---|
| `t_die_max`, `t_die_avg` | Facet max / area average of temperature on `heat_source` |
| `fan_mass_flow` | Mass flow rate through `fan` |
| `fan_dp` | Static pressure difference across `fan` |
| `heat_out` | Heat transfer rate through `outlet`, `open_x`, `open_y`, `inlet` |
| `ymax_plus` | Max y+ on the channel walls |
