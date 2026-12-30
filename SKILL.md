---
name: anime-character-production-skills
description: Reconstruct, create, or refine high-detail stylized humanoid characters in Blender from references while preserving topology, assets, rig, materials, and animation. Use for anime character modeling, specific anatomical or garment corrections, swept hair locks, skinning, dynamic contact, and staged reference-based review. Workflow and reusable code, not a pretrained image-to-3D model.
---

# Anime character production

Read references/production.md, references/components.md and references/quality.md. For failures see references/failures.md. The operator's approved visual target and legal asset sources outrank examples.

## 1. Contract
- Determine intended use (render, animatable master, realtime), visual priorities, proportions, neutral pose, units, axes, reference views and uncertain unseen regions. Do not make inferred anatomy sound observed.
- Probe functional Blender version, render device, Python dependencies and export. Installed skills are not proof they were enabled or used. Select appropriate native systems and verify them.
- Write job brief, physical dimensions, part/attachment graph, protected inputs, scope, material and deformation plan. Save source SHA and scoped asset snapshot. Never overwrite accepted master; create uniquely named candidates.
- If existing asset, inspect topology, weights, keys, controls and lineage before edit. Ask before changing approved anatomy or action assets to accommodate another part.

## 2. Geometry
- Design primary masses and accurate silhouette in clay front/profile/rear/quarter. Then purposeful anatomy, topology, attachments, materials. No detail, lighting, texture, LOD or billboard can repair wrong silhouette.
- Build physical shapes from authored section curves, semantic edge loops, real apertures; individual swept locks and UV seams; structured garment panels, inner/outer layers and trim; rig with native Armature and shape keys. tools/geometry_core.py and scripts/component_builder.py provide parameterized kernels, not fixed character parameters.
- For face, keep a stable neutral basis and shared eyelid/mouth landmark functions across attachments and expressions. For extremities, build anatomical transitions and joint topology, using a licensed base if justified. For body, maintain a coherent rest pose and proportion contract.
- For hair, design volume, orientation and large/small layer order first, then curve/section controlled individual locks. Local radius/curvature repair followed by real intersections check. Physics requires reset and ordered sequence evaluation.
- For clothes, fit pattern panels to measured body sections. Transfer shape keys, skin weights, UV seam charts and material boundaries together. If reshaping a panel invalidates original posed fit, fit bind-space using multiple reference frames and audit residuals.

## 3. Review and correction
- Render actual Blender candidate with fixed camera/pose/scale/light in material and clay; compare accepted source, candidate, reference front/side/back/quarter and close-up. Never stretch a reference to disguise mismatch. Pixel and edge metrics diagnose, not decide quality.
- Measure selected contours, tangents, gap and section radii in physical units; localize root cause. If repeated vertex offsets produce fake shoulder/hips, rebuild panel structure. If joint bends look broken, check pivot/weights before corrective shape. Keep static approved geometry exact.
- Verify all named states, wardrobe combinations and critical pose/transition frames incl. fractional samples. Retarget full-body mocap where natural motion matters; preserve timing. Use fixed bone offsets, local rotations/FK, independent root translation, feasible prop reach and foot/body contact. Do not hide motion faults with fade, teleport or limb scaling.
- Reopen candidate, run protected-state diff, scoped mesh legality, named pair and self BVH, weight/bone audit and targeted visual comparisons. Treat untested as untested. See quality.md for exact scope of tools.
- Separate art, technical, export and runtime gates. Clean numerical report is not art approval. Stop an accepted version from changing except in authorized scope.

## 4. Deliver
Editable .blend, real multi-view gray+material clips/images, named results and their exact coverage, source/candidate hash, limitations, progress.md. Export a copy and reimport to verify mesh/skin/morph/material semantics; real hardware/runtime tests separate. No silent merge. Record failed hypotheses and approved baseline before continuation.

No private character parameters, finished model, reference art, motions, credentials or proprietary third-party code are supplied.
