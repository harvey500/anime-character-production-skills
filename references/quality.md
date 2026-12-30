# Quality and evidence

Define the camera/pose/light/scale and exact changed components before editing. A high-quality render and clean topology are separate gates, neither substitutes for the other.

## Tools with known scope
- geometry_core.py: profile/curve, spatial sweep frames + per-loop UVs, curvature guard, common structured chart map and inverse multi-pose fit. Generalized math from the source algorithms, no character coordinates.
- component_builder.py: functions to create real Blender geometry from authored sections/sweeps. Not an automated sculpt of a specific face/body.
- blender_review.py: renders already existing .blend at caller camera contract (same lights/pose) and neutral gray in memory. No save or editing. Compare front/profile/rear/quarter and local closeups.
- reference_compare.py: aligned same dimensions, P0 boxes, color and edge gradients; refuses aspect distortion. Lighting and pose affect metrics; do not call these identity or aesthetic score.
- blender_snapshot.py + compare_snapshots.py: compare protected geometry, topology, weights, UVs, shape keys, rig bind data, modifiers, actions, material fields with explicit field allow list. Coverage limitations listed; also hash native source and external dependencies. Do not loosen checks to declare success.
- blender_dynamic_qa.py: actual evaluated mesh and common world-space triangle BVH for named pairs at requested times, local self-intersection candidates, rest bone lengths, pose singular values, mesh legality and deform-group coverage. Distinguish permitted attachment contacts from prohibited pairs. Triangle contact does not prove penetration depth; continuous time, non-mesh strand radius, normal flips, all unlisted pairs/frames and app performance not certified. Add targeted specialized checks.

## A checklist for delivery
- Correct visual silhouette and reference priorities in all required views; neutral clay, material, wire/detail region; exact frame, camera and scale; actual source images, no stretched comparisons.
- No unintended holes, bad non-boundary edges, cracks, detached tips or degeneracy. Every intentional opening documented. Skin, hair, fabric, accessories and textures agree; lock region coordinates, skeleton, UV and shape-key semantics.
- Dynamic knees/elbows/wrists/ankles, finger contacts, glove/collar/lining/hem, seated/standing/turning and maximum bends. Test time samples at extrema and critical transitions including half-frames; all approved switch states. Keep motion source and runtime transforms separated.
- Target export: reopen the .blend, reimport file; verify component, topology stats, texture data, scales, skin, shape keys, animation paths, rig/control states, L/R switches; compare target renderer views and inspect normal/alpha handling. Source .blend can preserve editability even if GLB splits seams. No universal reimport proof supplied; make target-specific checks.
- Runtime: real target app native resolution, cold/hot load, p99/longest frames and VRAM/CPU; offline average FPS not sufficient. Check actual display if user asked realtime. Preserve quality constraints; optimize data loading before any geometric simplification.
- Acceptance: report exact sample counts, not tested states and defects. Use source hashes and before/after; do not replace previously accepted master without approval.

## Cross-model validation (not yet executed)
Use two different authorized design references. Same reasoning/model settings, time/token/hardware, scope and quality gates in clean branches, with versus without this skill. Independent/blinded fixed-view and anatomy/motion review, export/technical measurements and accepted revision count. Repeat across models. No measured improvement claim until comparison is complete.
