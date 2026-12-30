# Initial portability validation
This is a tooling release, not a character asset release.
- Local unit tests: 10 passing (monotone profile, path interpolation, frames/UVs, structured panel interpolation and normalization, multi-pose inverse fit/ill-conditioned rejection, curvature limiting, protected change allowlist).
- Actual Blender 4.3.2 CPU smoke test: default primitive source snapshots match; material/clay renders saved for fixed cameras; identical-image comparison error zero; evaluated frame/subframe QA passes; an intentionally intersecting second cube is detected and produces a failed gate; GLB exported and reimport audit basic counts pass.
- These tests use isolated ephemeral fixtures, not the private production character. No new character has been generated for this release.
- Not verified: full reconstruction of a different new character, high-detail appearance, Blender 5.x portability, actual motion/cloth/hair/body collisions, target-engine fidelity, performance or cross-model comparative advantage.

- Numeric and protection tests also passed (10/10) on Blender 5.2.2 native bundled Python on Windows. Full Blender 5.2.2 render/export smoke test remains unverified.
