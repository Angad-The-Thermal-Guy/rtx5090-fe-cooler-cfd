# 2. Geometry evolution: how each decision changed the model

![Geometry evolution](../gifs/geometry_evolution.gif)

Every stage below is real, reproducible and verified. The SolidCraft file is in [`cad/prepared/`](../cad/prepared/), and the CadQuery rebuild in [`cad/build_cooler.py`](../cad/build_cooler.py) reproduces each body's volume to better than 1 part in 10⁹ ([`cad/verification.json`](../cad/verification.json)).

```mermaid
flowchart LR
  S0[S0 Original CAD<br/>9 bodies] --> S1[S1 Defeatured<br/>M3 holes removed]
  S1 --> S2[S2 Flow domain<br/>fluid = box - solids]
  S2 --> S3[S3 Quarter model<br/>2 symmetry planes]
  S3 --> S4[S4 Sweep split<br/>153 bodies]
  S4 -->|released| V1[(Geometry V1)]
  V1 -.->|work in progress| V2[(Geometry V2<br/>scoop-capped channels)]
```

| Stage | What I changed | Why | Measured result |
|---|---|---|---|
| S0 Original CAD | 3 fin stacks (46/50/46 slots), vapour chamber + pedestal, 5 x Ø8 pipes, 2 spherical fan scoops, 4 x M3 holes | My model of the cooler from public information | 9 solid bodies |
| S1 Defeature | Removed the four Ø3.2 mm mount holes | Tiny features with no effect on the airflow would force tiny cells | VC volume 63,575.56 mm³ (checked to 0.0002 %) |
| S2 Flow domain | Two Ø90 x 10 mm fan zones 1 mm above the fins; enclosure 50 mm beyond the cooler sideways, 100 mm above and below; air = enclosure - solids - fan zones (tools kept) | CFD needs the air as a body; fan zones give the fan a home and local refinement | Air 20,189,703.8 mm³, 1,747 faces; no trapped air pockets (4 shells: outer + cooler + 2 fan zones); all bodies sum exactly to the enclosure volume |
| S3 Quarter model | Cut away x < 0 and y < 0 | The geometry is mirror-symmetric about both planes (fin lattice on odd integers puts a fin centred on x = 0; pipes at y = 0, ±22, ±44) | 8 bodies, air faces 1,747 -> 581, every body exactly 1/4 or 1/2 of its full-model volume |
| S4 Sweep split | Air inside two "split boxes" separated into 71 channel slabs; fin combs split at the rim (y = 59.5) and the right stack at z = 14 | Thin 1.5 mm gaps need a swept (layered) mesh, not tetrahedra | 153 bodies; estimated cells 58 M (full, tets) -> 0.75-4.4 M (quarter, swept) |

![Cells by stage](../renders/charts/cells_by_stage_light.png)

## S0 -> S1: defeaturing

| Before (S0) | After (S1) |
|---|---|
| ![S0 underside](../renders/stages/s0_underside.png) | ![S1 underside](../renders/stages/s1_underside.png) |

The M3 holes go straight through the vapour chamber where nothing flows. Meshing them would add thousands of small cells for no physical benefit.

## S2: the flow domain

![Flow domain](../renders/stages/s2_flow_domain.png)

Fluid = enclosure minus every solid and both fan zones, with the tools kept so the solids stay as their own bodies for conjugate heat transfer. Margins are parameters (`domain_margin_xy = 50 mm`, `domain_margin_z = 100 mm` in [`params/cooler.yaml`](../params/cooler.yaml)), so a domain-size study is one number away.

## S3: quarter symmetry

![Quarter model](../renders/stages/s3_quarter.png)

Two mirror planes cut the cell count by 4x. The conditions for this to be valid are listed in [05_cfd_analysis_plan.md](05_cfd_analysis_plan.md#why-a-quarter-model-is-valid). The important one: **no fan swirl**, because the y = 0 plane passes through the fan axis.

## S4: sweep decomposition (this is Geometry V1)

![Sweep split](../renders/stages/s4_sweep_split_geometry_v1.png)

| Top view of the two split boxes | Side section at y = 22 mm |
|---|---|
| ![](../diagrams/01_split_boxes_top_view.svg) | ![](../diagrams/02_side_section_mesh_regions.svg) |

Because the fins wall every gap off from its neighbours, cutting the air with a box leaves **each gap as its own body**: 46 in the right stack and 25 in the centre stack. Each slab has the same cross-section all the way across its 1.5 mm thickness, so Ansys Meshing can mesh one face with quads and **sweep** it across the gap in biased layers. See [03_meshing_strategy.md](03_meshing_strategy.md).

![Exploded slice](../gifs/exploded_slice.gif)

## Geometry V2 (work in progress): cap the channels with the scoop

![The problem in V1](../renders/stages/geometry_v2_wip_scoop_slots.png)

![V1 vs V2](../diagrams/04_scoop_split_v1_vs_v2.svg)

**What I noticed.** When I reviewed the S4 split, I asked what happens where the fins stick up above the z = 14 split plane into the scoop region. The answer: the 1.5 mm slots between the fin tips (red above) stay inside the outer-air body, which is meshed with tetrahedra. The CadQuery rebuild measures them precisely: **11,638 mm³ in 46 separate slots**. Filling 1.5 mm gaps with ~0.3 mm tets would take about **3.7 million cells**, which is exactly the problem S4 was meant to remove.

**The fix (V2).** Cap each channel slab with the scoop sphere instead of the z = 14 plane, and keep the fin plates full height (no separate tip bodies). A sweep only needs the two side faces of a slab to have the same topology, not the same shape, and a curved top does not change that. Two slabs (centred at x = 55 and x = 145) contain the scoop's outer edge and change topology across their thickness; they fall back to tetrahedra, which is harmless.

**Status:** the V2 geometry function is in [`cad/build_cooler.py`](../cad/build_cooler.py) (`v2_scoop_capped`). The full V2 rebuild in SolidCraft and its re-verification are on the roadmap. Geometry V1 stays the released, verified baseline, and the results template has a slot for a V1-vs-V2 comparison run.

## Roadmap

| Version | Change | Status |
|---|---|---|
| V1 | Quarter model, sweep split at z = 14 | Released, verified in two CAD kernels |
| V2 | Channels capped by the scoop sphere; full-height fin plates | Work in progress |
| V2.1 | Gentler sweep bias (factor 2) or non-conformal interfaces where channels open into the outer air | Planned, after first mesh-quality check |
| V3 | Curved fins, PCB block and backplate, real fan geometry with an MRF zone (half model) | Ideas |
