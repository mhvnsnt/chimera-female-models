# GTA VI female physics / animation — what is extracted, what is absent
Date: 2026-12-17. Private research repo. Source: Save Garage wardrobe GLB assets already in this repo + public web sources below.

## Game-extracted (in repo)
Per female model GLB (639 joints standard, 672 Mandy/Zaria with duplicated facial set):
- SKEL 78 core skeleton (pelvis/spine/neck/head, arms, fingers, legs, toes)
- BM 131 body-morph/deformation bones (breast top/bot, butt, thigh, calf, stomach, spine layers, neck/throat)
- MH 151 muscle/helper deformation bones (pec, butt, hip, bicep/tricep bulge, knee/elbow crease, bra strap, belt loop, necklace, bracelet, wrist volume)
- FB 90 facial bones (115 Mandy/Zaria): jaw, eyeballs/iris/pupil/roll, lips/cheeks/brows retargeting, teeth per-tooth, tongue 00-03 L/R, mouth bag, earring roots, mask
- EarRig 10, Face/LookAt drivers, LOC eye drivers
- PH 52 physics/attach bones: PH_L/R_Breast, hat/glasses/headphone, backpack/duffle/carriable, tote straps, strap hip/shoulder, footwear/heel, rifle support, scuba mask, wrist/hand/foot ground reference
- SEC 4 secondary-motion breast bones: SEC_L/R_Full_Breast, SEC_L/R_Mid_Breast — the jiggle layer bones
- RB 22 roll/twist bones (shoulder/thigh/wrist/hip roll)
- IK 4 (hands/feet), OH 41 orientation/aim/look-at/mover helpers, HH 23 holster/hold helpers, CH/WH/XH hand helpers, Ponytail_Root
- Full bone hierarchy + node transforms: rig_bones_hierarchy.json
- Hair GLBs: static meshes, 0 joints, 0 animations (strand hair in game is not in wardrobe export)
- Body slider poses (35 controls) already in poses/

## Absent from every available source (proven, not guessed)
- Animation clips: 0 in all 20 GLBs. Save Garage catalogue has no animation-clip data. No walk/run/dance/facial clip files obtainable without game-file extraction from a PC/PS5 install (user has Xbox only; Xbox install not extractable here).
- Solver parameters: no stiffness/damping/mass/collision values in GLBs or Save Garage. RAGE physics params live in game data files not in wardrobe export.
- Cloth/hair simulation params: absent; hair static, garments bone-weighted only.
- Blendshapes/morph targets: 0 in GLBs.
- Euphoria behaviour data: not in save/wardrobe data; Rockstar has not confirmed Euphoria in GTA VI publicly.

## Public-source method (labelled speculation, not game data)
- Soft-body secondary motion visible since trailer 2; ex-Rockstar animator Mike York: extra physics-driven bones over hand animation + pre-calculated cloth. Rockstar no official breakdown. https://gta6walk.com/guides/jiggle-physics/ https://www.gtaboom.com/former-rockstar-animator-pulls-back-curtain-on-gta-6-physics-d7ea
- This matches extracted SEC/PH/BM breast+butt bones: physics bones exist in rig, solver values do not ship in export.

## Recreation layer (ours, clearly not Rockstar values)
spring_bone_recreation.json: spring-bone params for SEC/PH breast, BM butt/thigh, ponytail, earrings, necklace/bracelet MH bones, tuned to trailer-style secondary motion for Blender/Godot/Unity spring systems. Use to make models move/jiggle in our engines until real solver data is extractable.

## To get the rest
PC/PS5 game-file extraction (animation .ycd-equivalents, physics archetypes) — needs a PC install or a public extractor release for GTA VI files. Re-check Save Garage releases; wardrobe asset updates may add clips.
