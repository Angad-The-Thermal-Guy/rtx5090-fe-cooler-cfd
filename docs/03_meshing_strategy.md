# 3. Meshing strategy (Ansys Meshing)

## The problem: 1.5 mm gaps, 71 of them

The quarter model still contains **46 + 25 air channels**, each 1.5 mm wide, about 60 mm long and 30-36 mm tall. Their combined volume is 214,700 mm³. A regular tetrahedron with 0.3 mm edges (about 5 cells across a gap) has volume a³/(6√2) = 0.0032 mm³, so filling the channels with tets would need **~67 million cells**. With 0.5 mm tets it is still ~15 million. Neither is practical on a laptop, and tets that size still only put 3 cells across the gap.

## The fix: make every channel sweepable

![Split boxes](../diagrams/01_split_boxes_top_view.svg)

A slab whose cross-section is identical from one face to the other can be meshed once on one face with quads, then **swept** across the gap in layers. Splitting the air with the two boxes above turns each gap into its own slab, and splitting the fin combs at the rim (y = 59.5) turns each fin into a 0.5 mm plate.

![Side section](../diagrams/02_side_section_mesh_regions.svg)

![Sweep detail](../diagrams/03_channel_sweep_detail.svg)

## Settings

**Global**

| Setting | Value |
|---|---|
| Physics / solver preference | CFD / Fluent |
| Element order | Linear |
| Max element size | 6 mm (outer air) |
| Growth rate | 1.15 |
| Capture curvature | On, normal angle 15° |
| Capture proximity | Off (local controls handle the gaps) |

**Methods**

| Bodies | Method | Settings |
|---|---|---|
| 71 channel slabs | Sweep, Src/Trg Automatic, All Quad | N divisions, two-sided bias, bias factor 3 (2 if pyramid skewness is high) |
| 73 fin plates + rims | Sweep, Automatic | 2 divisions (1 for the 0.25 mm half-fin on x = 0) |
| Heat pipes | Sweep along x | follows the shared edges |
| Fan zone (half disc) | Sweep along z | 5 divisions, 2 mm faces |
| Vapour chamber | MultiZone, tet fallback | 0.75 mm |
| Outer air, fin tips | Patch-conforming tetrahedra | converted to polyhedra in Fluent |

**Local sizing**
- Face sizing on all fin faces = the in-plane (YZ) size of the swept mesh. This is the main refinement knob.
- Body of influence: a box from z = -18 to -60 mm under the stacks at 2 mm, for the exhaust plume.

## The numbers behind the settings

**Bias across the gap.** With N = 10 there are 5 cells per half gap (0.75 mm). A bias factor of 3 means sizes grow by r = 3^(1/4) = 1.316 from wall to centre:

    a (1 + r + r² + r³ + r⁴) = 0.75 mm   ->   first cell a = 0.080 mm,   centre cell = 0.241 mm

**Is that fine enough at the wall?** At the predicted operating point (2.12 m/s mean channel velocity, from [`analysis/cooler_calcs.py`](../analysis/cooler_calcs.py)):

    τ_w = 6 μ U / h = 6 x 1.895e-5 x 2.12 / 0.0015 = 0.16 Pa
    u_τ = sqrt(τ_w / ρ) = 0.37 m/s
    y (y+ = 1) = ν / u_τ = 0.044 mm

So the first cell sits at y+ ≈ 1.8 at its outer edge (≈ 0.9 at its centroid). The channel flow is laminar anyway (Re = ρUD_h/μ = 384, with D_h = 2 x gap = 3 mm), so what really matters is resolving the parabolic velocity profile across the gap. Ten cells does that. With bias factor 2 the first cell is 0.103 mm, still y+ < 2.5.

**Why 2 cells through a fin are enough.** Biot number across half the fin thickness:

    Bi = h (t/2) / k = 73.5 x 0.00025 / 220 = 8.4e-5  << 0.1

The temperature is uniform through the thickness of the fin. The gradient that matters runs along the fin height (fin efficiency 0.74 above the pipe row), and that is resolved by the in-plane face size.

**Why the in-plane size must stay ≤ 1 mm for good results.** The thermal entrance length L_th ≈ 0.05 Re Pr D_h = 41 mm is longer than the 36 mm fin, so the boundary layers are still developing over the whole stack. The heat transfer is highest near the leading edge, where cells must be small.

## Mesh budget

![Mesh budget](../renders/charts/mesh_budget_light.png)

| Level | Fin face size | Sweep divisions | Estimated cells | Fits |
|---|---|---|---|---|
| Coarse | 1.5 mm | 6 | 0.75 M | Newer Ansys Student cap (~1.05 M), Research |
| Medium | 1.0 mm | 8 | 1.65 M | Research licence |
| Fine | 0.7 mm | 12 | 4.37 M | Research licence |

The refinement ratios between levels, r = (N_fine/N_coarse)^(1/3), are **1.30 and 1.38**, both above the 1.3 that Celik et al. (2008) recommend for a GCI study. For the older 512k Student cap, the model ladder in [05](05_cfd_analysis_plan.md) starts with sub-models that fit.

## Where swept regions meet tetrahedra

At every channel opening, the sweep's thin wall cells meet the tetrahedra of the outer air. With a 0.080 mm first cell and ~1 mm in-plane size, those quads have an aspect ratio of ~12. Ansys Meshing joins them to tets with pyramids, which can be skewed. My plan, in order:

1. Check pyramid skewness after the first mesh (target max < 0.9).
2. Relax the bias factor to 2.
3. Convert to polyhedra in Fluent (Domain > Mesh > Make Polyhedra), which removes most bad pyramids.
4. If needed, use a non-conformal interface at the channel openings (channels in a separate part).

## Named selections

| Name | Selection (Worksheet) | Fluent type |
|---|---|---|
| `inlet` | Face, Location Z = 118 | pressure-inlet |
| `outlet` | Face, Location Z = -120 | pressure-outlet |
| `open_x`, `open_y` | Location X = 198 / Y = 110 | pressure-outlet (entrainment) |
| `sym_x0`, `sym_y0` | Location X = 0 / Y = 0, all bodies | symmetry |
| `heat_source` | Pedestal underside, z = -20 (17 x 19 mm) | wall, heat flux |
| `fan` | Fan-zone face at z = 19 | fan (interior) |

Prepare the geometry in SpaceClaim with **Share Topology**, so every fluid-solid and solid-solid contact becomes a conformal, thermally coupled interface.
