# chimera-female-models (PRIVATE — game-derived assets, never make public)

GTA VI female models from Save Garage wardrobe 3D exports: fixed renders,
measurements, slider values, model GLBs, render scripts, physics/facial notes.
Created 2026-12-17. Source workspace: `~/workspace/chimera-save-garage/model-renders-2026-12-17/`.

## Models (13 render sets, front/back/side each)
Lucia base · Lucia v2 (current save build: body code + all Muscle/Weight
sliders max 1.0) · Lucia MAX-BUTT preset · Lucia MAX-BUST preset ·
Zaria Luckett · Bae-Luxe · Roxy · Mandy · Sexyy Red · Vicki · Valentina ·
Strip Club Dancers · Dancer Nine1Nine.

## Layout
- `renders/individual/` — large labeled image per model per view (name +
  hip/thigh/bust-depth cm burned in)
- `renders/comparison_sheet_1..3.png` — front+back comparison, big labels
- `models/` — original meshopt GLBs (body + hair per model; HD NPC bodies)
- `models/shaped/` — Blender-shaped variants (lucia_v2_full, *_npc)
- `poses/` — 35 slider pose files + neutral + named builds + composed
  per-model poses (lucia_v2, zaria_luckett, ..., lucia_max_butt/bust)
- `data/` — measurements.json, npc_slider_values.json, preset_slider_values.json,
  outfit_kits.json, npc-index.json, manifest.json (source)
- `docs/` — FEMALE_MODEL_MEASUREMENTS, LUCIA_BODY_OPTIONS (v2 slider table),
  PHYSICS_FACIAL_NOTES, RENDER_REPORT_V1 (v1 defects + method)
- `scripts/` — render drivers (Save Garage viewer route + Blender route),
  preset pose composer, sheet maker, measurement/shape scripts
- `MANIFEST.sha256` — hash of every file in this repo

## Fixed vs v1 (rejected) renders
Matched skin/texture upper+lower (donor body + tint per NPC), no midriff gap,
hair rendered (strand hair via Save Garage's own viewer), clean
hip-waist-bust transition, full body in frame, large individual images,
big readable labels split across 3 sheets.

## Honest limits
- Shape = damped slider-pose composition (approximation of in-game
  silhouette; direction/ranking right, compressed toward base). See
  docs/RENDER_REPORT_V1.md.
- People models (Strip Club Dancers, Dancer Nine1Nine) have empty body kits:
  generic body, thickness is outfit/mesh only in game.
- Physics/facial: rigs present (PH/RB/SEC + FB facial bones), zero animation
  clips, zero blendshapes, no solver parameters. See docs/PHYSICS_FACIAL_NOTES.md.
