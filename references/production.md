# Production playbook

This sequence is extracted from real staged high-detail character production. A reasoning model's advantage is observing render evidence, converting a visual defect into geometry or material operations, executing Blender, and iterating. No claim of automatic model-quality parity.

| Gate | Input / action | Evidence | Failure recovery |
|---|---|---|---|
| R0 Contract | source lineage, license, units, forward/up, exact neutral pose, observed and inferred views, target budget; part graph and protection | brief, landmark map, source SHA, snapshot | do not start whole asset before resolving key constraints |
| R1 Large forms | primary head/body/hair/clothing envelope, proportion and negative spaces | neutral clay front/profile/back/quarter with matched reference | repair silhouette first; do not hide it with detail |
| R2 Functional topology | orbital/lip openings, neck continuity, joint rings, independent locks, garment panels | detail and wireframe, dimensions, attachment mapping | isolate bad region; preserve accepted neighboring parts |
| R3 Surface | UV, material identity, fibers, skin pigment, metal edges, light | material & gray comparison on identical camera | distinguish geometric problem vs shader/light problem |
| R4 Rig & expressions | rest axes, normalized weights, same vertex IDs/Morphs, expressive facial channels | bind/weight audits, neutral and extremes, same frame | fix pivot/weights then smooth correction |
| R5 Motion/wardrobe | mocap and controls, body/furniture/prop contact, guide-based hair, layer clearances | native-speed film, sampled/fractional frames, per-pair report, joint shape | reroute unreachable contact, isolate physical layer/corrective |
| R6 Export/consumer | independently saved candidate, reopen/export/reimport, real runtime | actual file and case-specific mesh/rig/morph/material/texture checks, runtime timings | retain master, fix export on a copy |
| R7 Approval | exact before/after, source hash, coverage and unknowns | user review and progress/rollback plan | reject bad candidate even if programmatic checks pass |

## Change request pattern from source iterations
Example: lock all already-approved geometry outside an ill-fitting shoulder/sleeve, keep reference lighting; measure contour and shoulder slope. Compare neutral gray front/quarter/profile. If translation distorts sleeve/underarm or leaves a hip bulge, abandon that route and reconstruct local shape with linked inner/outer surfaces. Transfer UVs, weights, and corrective keys consistently, inspect evaluated poses. Deliver a unique candidate, original intact, actual images and known failures. Do not decide quality from counts.

## Handoff
At each step progress.md: source, accepted scope, changed field/object/chart, exact method, artifacts, measured values, test coverage/remaining uncertainty, next authorized action, hashes. Record alternative branches and rejects. Avoid repeating expensive unwinnable experiments or approving changes that damage accepted work.
