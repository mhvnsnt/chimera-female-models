# Fixed female model renders — report (2026-12-17, Lane 2)

## What was fixed vs v1 (rejected)
- Matched skin/texture upper+lower per model (donor body + per-model tint in
  Save Garage's own viewer; NPC chest-plate defect found by zoom eye-check and
  fixed in the source_true HQ pass).
- No midriff gap. Hair rendered on every model (strand hair; Vicki bald as shipped).
- Clean hip-waist-bust transition, incl. Lucia v2 (waist blends into hips/legs;
  small hip muffin-roll remains = max Weight sliders, honest).
- Full body in frame (v1/sibling fixed2 cropped feet), front/back/side.
- Separate LARGE individual images: final/individual/<model>_<view>.png
  960x1590 with big name + HIP/THIGH/BUST-D label bar. 13 models x 3 = 39.
- 3 comparison sheets, front+back, big readable labels, correct aspect:
  final/comparison_sheet_1.png (Lucia base/v2/max-butt/max-bust/Zaria),
  _2 (Bae-Luxe/Roxy/Mandy/Sexyy Red), _3 (Vicki/Valentina/Strip Club/Nine1Nine).
- HQ closeups (face/chest/hips/pelvis/thigh, 1200x1800) in source_true/hq/.

Models: Lucia base, Lucia v2 (body code + max Muscle/Weight), Lucia
MAX-BUTT preset (Butt shape/Weight+Muscle butt/hip/thigh + Thigh width = 1.0),
Lucia MAX-BUST preset (Chest volume/Weight+Muscle chest = 1.0, lift 0.4),
Zaria Luckett, Bae-Luxe, Roxy, Mandy, Sexyy Red, Vicki, Valentina,
Strip Club Dancers, Dancer Nine1Nine.

## Remaining defects (honest, per model)
- All: shape is damped slider-pose composition — direction/ranking right,
  compressed vs in-game; eyes gaze slightly off; strand hair sparse at scalp.
- Lucia v2: hip muffin-roll, back horizontal banding, shoulder seam dots.
- Lucia max-butt: hip shelf at waist transition (extreme preset).
- Lucia max-bust: underbust fold/step.
- Zaria: knee seam step, hip shelf.
- Bae-Luxe/Roxy/Mandy/Sexyy/Valentina: neck seam line; Mandy/Sexyy hair
  strands fall over face.
- Vicki: bald (hair as shipped in export), pale face vs body.
- Strip Club Dancers: teal body-paint/tattoo texture on hips/thighs (source
  texture), generic body (empty body kit).
- Dancer Nine1Nine: underwear texture remnant at pelvis, generic body.

## Private repo
https://github.com/mhvnsnt/chimera-female-models — PRIVATE (verified
isPrivate=true). Contains: models/ GLBs (body+hair, HD NPC), models/shaped/,
poses/ (35 slider + neutral + named + composed per-model + presets),
data/ (measurements, npc_slider_values, preset_slider_values, outfit_kits,
npc-index, source manifest), docs/ (measurements, Lucia body options,
physics/facial notes, v1 report), scripts/, renders/ (individuals, sheets,
hq_closeups), MANIFEST.sha256 (253 files).

## Physics / facial (honest)
Present: full rigs — PH 52 physics bones, RB 22, SEC secondary (breast),
BM/MH deformation, FB 90-115 facial bones (jaw, eyeballs, tongue, lips,
brows, cheeks, nose), look-at bones. NOT present: zero animation clips,
zero blendshapes/morphs, no solver parameters (jiggle/cloth), hair strands
unskinned/static. Detail: docs/PHYSICS_FACIAL_NOTES.md in repo.
