# Component recipes derived from successful modeling

These are reusable architecture and algorithms, not a fixed character. Write geometry guides in a declared unit, preferably mm converted only once to Blender meters. New character anatomy and reference measurements must be authored. Optional source meshes must have documented licenses and locally checked quality.

## Face & expression
- Author vertical profile stations (height, half-width, sagittal front, midplane, occiput, fullness/exponent). Use the shape-preserving profile interpolator in geometry_core for monotone intervals; separate cheek, jaw, brow/orbit, nose bridge/tip/ala, lip geometry by local relief fields.
- Build real orbital and mouth apertures, purposeful edge loops at eyelids/lips, separate sclera/iris/tear line/interior oral parts. Don't approximate with protruding spheres or flat texture polygons. Inspect nose/cheek projection in profile as well as front.
- Use common landmark functions for eyelid rim and blink closure; propagate displacement to skin, upper/lower lid, lashes, crease, brow with localized support and coordinated depth. L/R independent. Shape keys retain neutral Basis topology and vertex identity. For emotion, coordinate corners, eyelids, lips/jaw and gaze, don't globally collapse face or change neutral head pose. Review expressions at same action frame.
- Compare pupil distances, eye shape, bridge height, lower-face proportion, lip center; target reference geometry not just makeup. Treat unobserved views as design hypotheses.

## Hair
- Part graph: crown, parting, fringe, sides, braids, outer/inner back volume, finer host strands. Design layered large silhouette with natural overlap/negative space, not equal pasted ribbons.
- Each lock gets artist-authored spatial stations with width, depth, orientation, twist, taper and UV. Interpolate path, use parallel-transport-biased frame across inflections (hermite_path, transported_frames, sweep_sections); separate mesh locks and explicit per-loop UV seam. Build using component_builder.make_lock. Assign strand-direction roughness/color and subtle highlights, don't rely on uniform brightness.
- Curvature and bend local radius can cause sweep inside-out. Limit radius only near problem (curvature_radius_limit), smooth changes; detect non-adjacent triangle intersections and repair actual bad fold. Compare crown/rear. Preserve natural individual structures, roots and intentional connections.
- Physics uses guided deform path with fixed roots, guide chain and collider shells attached to moving body. Visible strands follow host. Compare physical on/off with identical actor motion; evaluate chronologically from reset or baked cache, not arbitrary frame jumps.

## Body, hand, foot
- Define consistent neutral pose and unit landmarks shared across shape modules/rig: clavicle, shoulder, elbow, wrist, palm/fingers, pelvis, hips, knees, ankle, sole. Use anatomically meaningful section loops and continuous transitions rather than final stacked primitives.
- Design hands and fingers from palm/finger-local frames and joint stations, incorporate real thumb attachment, knuckles, wrist, nails; test articulated contacts. Feet from licensed anatomical reference/base when a handmade approach repeatedly fails; separate isolated region and verify dimensions, sole/arch, toe and ankle contours in 6 views first. Integrate only accepted candidate and recheck attachments, weights, tights/shoe and motion.
- Pivot and weight placement before corrective sculpt: section widths, joint thickness and rounded transition at bends, preserve static/other areas. Corrective keys driven continuously by joint angle or pose distance; avoid discontinuous topology/subdivision changes.

## Garment construction
- Pattern-led panels (front/back, cap/sleeve, facing/collar, waist, side and skirt), independent radius and centerline stations and local seam edges. Preserve tangents, realistic ease and layer thickness. Use real fold geometry where silhouette matters and micro-materials where surface detail matters. Generic superelliptic shell in component_builder is a construction block only.
- Global shoulder/hip dilation was a failed route: when sleeves balloon or skirt side bulges, reconstruct local cap/side panel instead, align to reference slope and actual body clearance. Do not widen hem to hide hip defect; do not alter protected anatomy.
- Shared interpolation record from structured panel grid carries coordinates, weights and shape keys (bilinear_map, transfer). Treat corner UV charts, layers and material boundaries separately; never cross seams by averaging. If pose fit changes after topology/weight transfer, solve multi-pose inverse skin matrix least squares (fit_bind_space), validate residuals and keep non-target region exact. Reject ill-conditioned solutions.
- Fit separate lining/shell with intentional interfaces and named collision pair roles. Refit boot/glove/stocking controls with actual shape. Transparency does not repair layer collision; fabric envelopes should preserve natural body contour and bridge intended small gaps.

## Material and lighting
- Geometry defines silhouettes. Color, normal/bump, roughness, metallic, transmission and physical texture scale are different signals. Make skin variations, hair longitudinal sheen, weave, nails and trims consistent with structure. Preserve source UV and material mapping. Color textures sRGB, data maps Non-Color, document normal direction and repeats. Pack maps only when authorized.
- First compare with same original lighting/exposure. If geometry matches but face looks flat or hair too bright, isolate lighting/material; tune key/fill strength, shadow and specular, don't recolor all geometry. Test renderer conversion explicitly.

## Rig and movement
- Stable rest matrices and bone local offsets; use local rotation interpolation + FK, independent root displacement. Do not lerp all global translations/scales. Retarget whole-body real motion at source tempo, overlay minimal local corrections; predefined procedural loops are not mocap.
- At object contact, solve reachable targets with safety margin, actual mesh/prop surfaces and natural support. Move body and shoulders appropriately; don't stretch arm to goal or fade book away.
- Verify bind, static full-body views, joint bend close-ups, wardrobe variants, all collision pairs at meaningful frames/subframes. Do not certify all frames from sparse samples or cloth on one outfit.
