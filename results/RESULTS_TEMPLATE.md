# CFD results: fill-in template

> Two ways to fill this in:
> 1. **Recommended:** type the numbers into [`results.yaml`](results.yaml) and run `python results/build_results.py`. It rebuilds [`RESULTS.md`](RESULTS.md) with deviations, energy-balance checks and the GCI mesh-convergence numbers worked out for you.
> 2. **By hand:** replace every `____` below.
>
> Quarter-model values are for the quarter (multiply W and kg/s by 4 for the full cooler). Hand-calc column: [`analysis/hand_calcs.json`](../analysis/hand_calcs.json).

## Run log

| Field | Value |
|---|---|
| Date | ____ |
| Fluent version | 2025 R2 |
| Licence tier (Student / Teaching / Research) | ____ |
| Hardware (CPU, cores, RAM) | ____ |
| Wall-clock time per 1,000 iterations | ____ |

## 1. Validation ladder

| Model | Quantity | Hand calc | My CFD | Deviation |
|---|---|---|---|---|
| A: single channel, isothermal walls | Mean Nusselt number | 8.23 | ____ | ____ % |
| A | f_app x Re | 29.1 | ____ | ____ % |
| A | Friction pressure drop (Pa) | 9.34 | ____ | ____ % |
| B: one fin + one channel slice | Fin efficiency | 0.787 | ____ | ____ % |
| B | Heat-transfer coefficient (W/m2K) | 73.5 | ____ | ____ % |

## 2. Quarter model, Geometry V1

| Quantity | Hand calc | Coarse | Medium | Fine |
|---|---|---|---|---|
| Cells | 0.75 M / 1.65 M / 4.37 M (est.) | ____ | ____ | ____ |
| Min orthogonal quality | > 0.10 | ____ | ____ | ____ |
| Max skewness | < 0.95 | ____ | ____ | ____ |
| Die max temperature (C) | 69.2 | ____ | ____ | ____ |
| Fan mass flow, quarter (g/s) | 9.96 | ____ | ____ | ____ |
| Fan pressure rise (Pa) | 11.0 | ____ | ____ | ____ |
| Heat out through open boundaries, quarter (W) | 143.75 | ____ | ____ | ____ |
| Energy imbalance (%) | < 0.5 | ____ | ____ | ____ |
| Max y+ in channels | ~1-2 | ____ | ____ | ____ |
| Heat leaving via right stack (%) | ~100 (assumed) | ____ | ____ | ____ |
| R_th die-to-inlet (K/W) | 0.0768 | ____ | ____ | ____ |

## 3. Mesh independence (GCI)

| Quantity | p (observed order) | Extrapolated value | GCI fine (%) |
|---|---|---|---|
| Die max temperature | ____ | ____ | ____ |
| Fan mass flow | ____ | ____ | ____ |

## 4. Sensitivity (medium mesh)

| Change | Die max T (C) | vs baseline (K) |
|---|---|---|
| VC through-plane k = 100 W/m K | ____ | ____ |
| VC through-plane k = 400 W/m K | ____ | ____ |
| Fan curve -20 % | ____ | ____ |
| Channel zones laminar | ____ | ____ |
| Geometry V2 (scoop-capped channels) | ____ | ____ |

## 5. What the results say (write 3-5 sentences)

- Where the hand calculation was right: ____
- Where it was wrong, and why: ____
- The design insight I did not expect: ____

## 6. Figures to export from Fluent

- [ ] Temperature contour on all solids (fixed range 25 to 80 C): `results/fig_temperature_solids.png`
- [ ] Velocity magnitude on plane y = 30 mm: `results/fig_velocity_y30.png`
- [ ] Pathlines released from the fan face: `results/fig_pathlines.png`
- [ ] Wall heat flux on the fin plates: `results/fig_fin_heat_flux.png`
- [ ] Scaled residuals and the four report monitors: `results/fig_residuals.png`
