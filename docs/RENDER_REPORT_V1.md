# GTA VI female model renders + mesh measurements (2026-12-17)

Engine: Blender 4.0.2, Eevee, headless Linux. Models: Save Garage wardrobe 3D assets
(savegarage.dev/assets3d, GTA VI game-file exports), meshopt-decoded with gltfpack.
Front/back/side PNG per model in this folder + `contact_sheet.png` (labels carry hip/thigh/bust numbers).

## How shape was applied (honest limits)

- NPC base GLBs all share one generic female body mesh + own head; each woman's build lives in her
  body-slider kits. I decoded each kit (same method as FEMALE_MODEL_MEASUREMENTS_2026-12-17.md) and
  applied the matching Save Garage slider pose files (per-bone TRS at +1) as interpolated bone deltas,
  damped x0.35: full-strength stacking compounds parent-bone scales and explodes the mesh (verified by
  eye), because the game applies kits and the viewer applies one shape pose, not 20 stacked poses.
  So renders/measurements show the right direction and ranking, compressed toward base. They are a
  comparison approximation, not the exact in-game silhouette.
- Lucia v2: butt/hip/thigh key sliders only (Butt shape 0.4, Thigh width 0.7, Muscle+Weight
  butt/hip/thigh 1.0), damped x0.6. Chest sliders excluded from the render (stacking exploded the
  chest/arms); her v2 chest volume 1.0 is in the save package, just not visualised here.
- Hair strand files import as curves and do not render in Eevee here: heads show scalp only.
- NPC upper-body skin layer renders pale with a midriff gap (region/skin layering from the wardrobe
  export); legs/head carry correct skin. Shape comparison is unaffected.
- People models (stripclub dancers, Nine1Nine dancer) have empty body kits: they render on the
  generic body, identical measurements to Lucia base. Their in-game thickness is outfit/mesh only.

## Mesh measurements (metres, glTF Y-up; height 1.720 m for every model)

Method: evaluated skinned vertices exported from Blender; horizontal cross-section slices
(1.2 cm band) scanned over height; bust = max depth slice at 66-80% height, waist = min
circumference 56-68%, hip/butt = max circumference 44-58%, thigh = max one-leg circumference
36-48%. Circumference = convex-hull perimeter of slice points. Bust width/circumference include
upper arms touching the torso in A-pose, so bust depth is the reliable bust number.

| Model | Bust W | Bust D | Bust C | Waist C | Hip W | Hip D | Hip C | Thigh C |
|---|---|---|---|---|---|---|---|---|
| Lucia v2 build | 49.1 | 23.5 | 121.3 | 73.2 | 48.1 | 32.2 | 135.5 | 90.1 |
| Zaria Luckett | 64.6 | 27.5 | 148.3 | 92.1 | 45.9 | 29.8 | 121.6 | 75.1 |
| Roxy | 61.3 | 23.4 | 138.3 | 72.8 | 43.3 | 23.9 | 114.4 | 70.0 |
| Bae-Luxe | 49.0 | 23.6 | 121.0 | 71.9 | 42.3 | 24.4 | 113.6 | 70.6 |
| Mandy | 48.7 | 23.4 | 120.1 | 70.0 | 41.8 | 23.7 | 111.7 | 67.9 |
| Vicki | 48.7 | 24.2 | 121.6 | 63.3 | 40.8 | 24.5 | 110.6 | 66.1 |
| Sexyy Red | 48.7 | 24.2 | 121.6 | 63.3 | 40.8 | 24.5 | 110.6 | 66.1 |
| Valentina | 48.7 | 24.0 | 122.1 | 70.0 | 40.3 | 23.6 | 108.9 | 65.7 |
| Strip Club Dancers (people) | 49.1 | 23.5 | 121.7 | 71.3 | 39.7 | 24.1 | 108.3 | 67.1 |
| Lucia base | 49.1 | 23.5 | 121.3 | 71.2 | 39.6 | 24.2 | 108.1 | 67.1 |
| Dancer Nine1Nine (people) | 49.1 | 23.5 | 121.3 | 71.2 | 39.6 | 24.2 | 108.1 | 67.1 |

(cm; ranked by hip circumference)

Mesh ranking vs slider ranking: agrees at the top. Zaria is thickest NPC by both
(slider score 4.30, hip C 121.6 cm, thigh 75.1 cm, bust depth 27.5 cm — biggest bust depth too).
Roxy (1.90) and Bae-Luxe (1.70) next by both methods. Mandy (1.80) sits just under Bae-Luxe on mesh
despite a slightly higher slider score — small disagreement, within damping noise.
Sexyy Red and Vicki identical on mesh (same kits, score 0.00) — confirms slider finding that
Sexyy Red is not thick in the data. Lucia v2 build beats Zaria on hip/thigh mesh numbers
(135.5 / 90.1 cm) even damped, as the slider math predicted.

## Bae-Luxe decoded (cs_nastydimez_baelux)

Slider score 1.70. Butt shape +0.4, Weight butt +0.3, Muscle butt +0.4, Thigh upper width +0.2,
Weight thigh +0.4, Muscle thigh +0.2, Hip height -0.2. Chest volume +0.1, Chest lift +0.8,
Chest height -0.4, Weight chest +0.2. Also Muscle calf +0.6, obliques muscle +0.4/weight -0.1,
belly weight +0.2. Full values in `npc_slider_values.json`.

## Named club strippers/dancers in data

All people-kind, empty body kits (no slider measurements exist):
Strip Club Dancers PG (s_f_x_pg_stripclubdancers_00, face variants #2-#11),
Dancer Nine1Nine (s_f_y_aa_dancernine1nine_00), Dancer Nine1Nine Cuban,
Strip Club Bar Staff PG. No named individual strippers (no Delights/Jack of Hearts named dancers
in charlooks). Rendered: stripclub_dancers, dancer_nine1nine (generic body).

Files: `<model>_front/back/side.png` x11 models, `contact_sheet.png`, `measurements.json`,
`npc_slider_values.json`, scripts `render_models.py`, `measure.py`, `make_npc_shapes.py`,
`make_lucia_v2.py`. Game GLBs under `assets/`+`decoded/` are local only, not for repo commit.
