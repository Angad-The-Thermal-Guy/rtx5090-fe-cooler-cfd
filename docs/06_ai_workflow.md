# 6. How I used AI on this project

I used an AI agent (Anthropic's Claude) as a fast, careful pair of hands. I set the direction, reviewed every result and made the engineering calls. This page is an honest account of who did what. Working well with AI tools is now part of the job in simulation engineering, and I want to show how I do it rather than hide it.

## Who did what

| Task                                                                   | Me                                                      | AI agent                                                                                          |
| ---------------------------------------------------------------------- | ------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| Original cooler CAD (S0) from public information                       | Built it                                                | -                                                                                                 |
| Scope: CFD-ready model, Ansys Meshing + Fluent, quarter symmetry       | Decided                                                 | Proposed options                                                                                  |
| CAD operations in SolidCraft (fluid extraction, symmetry cuts, splits) | Specified and approved                                  | Executed through SolidCraft's agent interface, checking every step against a hand-computed volume |
| Spotting the thin-slot problem in the scoop region (V1 -> V2)          | **Raised it**                                           | Quantified it (11,638 mm³, ~3.7 M tets) and proposed the fix                                      |
| Independent CadQuery rebuild and cross-check                           | Approved it as part of the plan                         | Wrote it; verified to 1 part in 10⁹                                                               |
| Hand calculations                                                      | Chose the approach; checked the physics and the numbers | Implemented and unit-tested the correlations                                                      |
| Renders, diagrams, charts                                              | Chose what to show                                      | Produced them                                                                                     |
| Documentation                                                          | Reviewed and edited; I can defend every number          | Drafted it                                                                                        |
| Meshing and Fluent runs                                                | Will do them                                            | -                                                                                                 |

## How I kept it honest: verification gates

1. **Predict, then check.** Before every CAD operation the expected volume was worked out by hand (for example, each outer stack: 399,600 - 295,596 - 5,906.19 - 3,189.34 = 94,908.47 mm³) and the measured value had to match within 0.002 %.
2. **Conservation checks.** After each boolean, the bodies had to sum exactly to the enclosure volume. That proves there are no overlaps and no lost material.
3. **A second CAD kernel.** The whole model was rebuilt in CadQuery (OpenCascade) and compared body by body with SolidCraft. They agree to better than 1e-9.
4. **Unit tests on the physics.** The correlations must reproduce their textbook limits (f·Re → 24, Nu → 7.55), and the GCI code must reproduce Celik et al.'s worked example.
5. **I question the result.** The scoop problem was caught this way. The split looked clean and every volume matched, but when I asked what the mesher would actually see above z = 14, the answer was 46 thin slots that would need millions of cells. Numbers that check out are not the same as a model that is fit for purpose.

## What I would not delegate

- **Choosing what to simplify.** Defeaturing, symmetry and the domain size are engineering judgements with consequences for the answer.
- **Deciding when a result is believable.** Energy balance, mesh independence and agreement with hand calculations are my acceptance criteria.
- **Assumptions about the real product.** Where public data stops, I label the assumption (see [assumptions_and_sources.md](assumptions_and_sources.md)) instead of letting a plausible-sounding number slip in.

## What I learned

AI makes the mechanical parts of CAD and post-processing very fast, which moves the engineer's value to **specifying, checking and questioning**. The most useful thing I did on this project was ask one question at the right moment.
