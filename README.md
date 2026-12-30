# Anime Character Production Skills

A practical Blender/Codex workflow distilled from real multi-round high-detail stylized-character modeling and revision history. **不是自动捏脸器，也不包含角色模型。** The goal is to preserve how an agent makes and repairs editable high-quality geometry, not ship a universal coarse preset.

## 中文简介
四大模块：参数化几何构造工具、原画拟合与同机位审查、自动质量检测、完整 Codex 制作 Skill。白模和结构优先，再处理精细造型、纹理、绑定、表情、动作和衣服物理。数值报告与美术验收独立；实际项目进度和失败路线提炼为可复用制作规则。

## Usage
Place the full repository directory in your agent's local skill discovery directory (SKILL.md at root) or read SKILL.md in an existing modeling task. Do not overwrite unrelated skills or projects. Python 3.10+, NumPy and Pillow for non-Blender tools. Blender Python provides numpy for Blender scripts. Portable tool tests use Blender 4.3.2 CPU; originating workflow used Blender 5.x, compatibility with 5.x not certified here.

- [Production playbook](references/production.md)
- [Component recipes](references/components.md)
- [Quality gates](references/quality.md)
- [Failure lessons](references/failures.md)

| Layer | Reusable tools |
|---|---|
| Parametric modeling | Section profiles, artist-authored sweeps and frame transport, UV loop seams, shared pattern correspondence, curvature bounds, inverse multi-pose fitting; Blender real mesh constructors. Requires original design parameters. |
| Reference fitting | Fixed-camera color and clay renders, aligned reference and candidate comparison, local regions and edge diagnostics. |
| Technical QA | Source state fingerprints and allow-list comparison; evaluated world mesh BVH pairs/self, topology and normalized-weight checks, bone lengths and subframe samples. |
| Skill | Stage gating, failures and alternatives, art/technical acceptance, asset protection and reproducibility. |

## Command examples
Python tests, no model created:
    python -m unittest discover -s tests -v

Existing .blend, fixed camera and aligned reference:
    blender -b candidate.blend --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/blender_review.py -- examples/review-camera.json reviews/candidate01
    python tools/reference_compare.py aligned_reference.png reviews/candidate01/material_front.png --output comparisons/front01

Use the same camera, crop and scale. No arbitrary image stretching. Optional --regions JSON mapping labels to integer [x0,y0,x1,y1] provides local inspection. Do not treat the numbers as an aesthetic score.

Protected snapshot:
    blender -b master.blend --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/blender_snapshot.py -- before.json
    blender -b candidate.blend --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/blender_snapshot.py -- after.json
    python tools/compare_snapshots.py before.json after.json --allow examples/allowed-changes.json --output changes.json

Actual scene dynamic QA (replace config with your mesh/rig names and frame/subframe coverage):
    blender -b candidate.blend --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/blender_dynamic_qa.py -- examples/qa-plan.json measured.json

Failed gate is useful evidence. Successful QA only covers specified samples and fields. For protected data hash the approved .blend and external dependencies too. Additional scene-specific garment/hair/rig/export and real-time tests are required.

## Provenance and licensing
Generalized from an independent private character production case, mathematical methods in construction/pose mapping/visual QA and lessons from iterative user feedback. No private project files, names, exact character profiles, art, proprietary models, motion files, credentials or third-party skill code are included. The separately [public Blender Production Skills suite](https://github.com/XliuXjianX/blender-production-skills) helped organize the originating task; its code is not vendored and license must be checked before any redistribution. Blender, NumPy and Pillow are separate dependencies. This is independently testable reusable workflow technology, not a claim of fully automated reference-to-character or proven cross-model advantages.

## Test & export audit
    python tests/smoke_blender.py
    blender -b candidate.blend --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/blender_export_audit.py -- candidate.glb export-check.json

The smoke test uses temporary default primitives, validates source snapshots, clay and material images, same-image metric, fractional-frame BVH, an injected prohibited intersection failure, and GLB reimport. Basic export counts and names can differ legitimately when changing representation (e.g. hair curves), so inspect every difference and compare target rendering. No demo avatar, image or model is bundled.
