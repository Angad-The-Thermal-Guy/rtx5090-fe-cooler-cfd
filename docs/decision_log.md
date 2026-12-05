# Decision log

| ID | Decision | Made by | Why | Alternatives considered |
|---|---|---|---|---|
| D1 | Model the cooler from public information only; keep my original 3-stack CAD as the main model | Angad | Sources disagree (two vs three stacks); I documented both and kept my model | Re-model with two stacks |
| D2 | Remove the four M3 mount holes | AI proposed, Angad approved | No effect on airflow; avoids tiny cells | Keep them |
| D3 | Open-bench domain: 50 mm sideways, 100 mm above/below; 25 °C inlet | AI proposed, Angad approved | Isolates the cooler's performance; parametric, so a domain study is easy | Case-enclosure model |
| D4 | Fan modelled as a Ø90 x 10 mm zone 1 mm above the fins; diameter from the scoop geometry (√(255.125² - 251.125²) = 45 mm radius) | AI proposed, Angad approved | Ties the fan to the geometry instead of guessing | MRF zone with a real fan |
| D5 | Quarter model with symmetry planes x = 0 and y = 0 | **Angad** | 4x fewer cells; geometry is exactly symmetric | Half model (keeps swirl) |
| D6 | Fan as a pressure jump with no swirl | AI proposed, Angad approved | Required by the y = 0 plane through the fan axis | MRF on a half model |
| D7 | Ansys Meshing + Fluent 2025 R2 as the toolchain | **Angad** | My tools; target roles use them | Fluent Meshing watertight workflow |
| D8 | Sweep decomposition: split boxes produce 71 channel slabs; fin combs split at the rim | AI proposed, Angad approved | Thin gaps need layered meshes | Tets everywhere (~15-67 M cells) |
| D9 | Right-stack split box stops at z = 14 (V1) | AI | Keeps slabs flat-topped | - |
| D10 | **Issue found:** the z = 14 split leaves 1.5 mm slots between fin tips in the outer air | **Angad** (raised), AI (quantified: 11,638 mm³) | Would need ~3.7 M tets | - |
| D11 | Release V1 as the verified baseline; V2 (scoop-capped channels) as work in progress | **Angad** | Keeps a clean, verified release while the improvement is developed | Delay the repo until V2 |
| D12 | 575 W applied entirely at the die | AI proposed, Angad approved | Conservative; the real heat also enters via memory and VRMs | Split die / memory / VRM |
| D13 | Assumed fan curve (45 Pa, 42 CFM) | AI proposed, Angad approved | No public fan data for this card; labelled ASSUMED; sensitivity bracketed | - |
| D14 | Independent CadQuery rebuild as verification | AI proposed in the repo plan, Angad approved | Two kernels agreeing is strong evidence | Trust one tool |
