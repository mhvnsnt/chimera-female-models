# Physics / facial animation — what the Save Garage assets actually contain (2026-12-17)

Checked directly in the GLB headers (joint names, animations, morph targets),
not assumed.

## Present in every body GLB (639 joints Lucia/people, 672 joints NPC cast)
- Full skeleton by prefix: SKEL 78 (core), BM 131 (body/muscle deformation:
  BM_L/R_Breast, BM_L/R_Butt, BM_L/R_Cheek, thigh inner/outer...),
  MH 151 (muscle/helper: MH_L/R_Butt, MH_L/R_JawFlexIn/Out...),
  PH 52 (physics bones), RB 22 (rigid-body bones), SEC 4 (secondary motion:
  SEC_L/R_Full_Breast, SEC_L/R_Mid_Breast), HH 23, OH 41-42, XH 5,
  IK 4, EO 4, EarRig 10, Ponytail 1, Capsule 1, Camera 1.
- Facial rig: FB 90 (Lucia/people) to 115 (NPC cast) facial bones —
  FB_Jaw, FB_L/R_Eyeball + _Roll, FB_Tongue_Root/00/01/02 (+L/R),
  FB_Retargeting_* lips (upper/lower C/L/R), eyebrows (inner/outer L/R),
  cheeks, nose/nose tip; plus FACIAL 1-2, Face_C_LookAt_Body/Primary,
  EarJaw_L/R. So the facial BONE rig is in the files and skinned.
- Body-shape system: 35 slider pose files (assets/poses/gc*.json, per-bone
  TRS at +/-1) + neutral + named builds (named_dancerfemale, named_heavy...).
  Shape is bone-TRS driven, matching the save's slider kits.
- Hair GLBs: strand line primitives (mode 1, 6-8 meshes), vertex colours,
  NO skin/joints — strands are static in these exports, not simulated here.

## NOT present (honest gaps)
- Zero animations in every GLB (animations: 0) — no facial animation clips,
  no body motion clips, no expression/viseme tracks in Save Garage data.
- Zero morph targets / blendshapes on any primitive — face/body shape is
  bones only in these exports.
- No physics solver parameters (no jiggle/cloth stiffness, damping, collision
  shapes beyond the Capsule bone name), no cloth simulation data, no
  Euphoria-style behaviour data. PH/RB/SEC bones exist as rig hooks only;
  the game-side solver that drives them is not in Save Garage assets.
- Save Garage source (engine/ + ui/viewer3d.js) likewise holds no physics or
  facial-animation system: viewer applies static pose TRS (setPose) only;
  charlooks.py references facial HAIR kits, not facial animation.

Bottom line: rigs (body, physics-hook, secondary, facial bones) YES;
animation clips, blendshapes, solver settings NO — those would have to come
from game files beyond Save Garage's wardrobe exports.
