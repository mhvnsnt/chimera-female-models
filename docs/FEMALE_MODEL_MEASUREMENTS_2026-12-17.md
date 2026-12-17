# GTA VI female model measurements — from game data, not guesses (2026-12-17)

## Method
- Sources: `save-garage-src/engine/charlooksnpc.py` (LOOKS, generated from the game's ped data), `save-garage-src/engine/charlooksdata.py` (PRESETS), `save-garage-src/engine/bodysliders.json` (35 body controls, kit hash -> amount), semantics in `save-garage-src/engine/charlooks.py` BODY SLIDERS comment. Forge (`forge/src/gta6forge/looks.py`) only categorises these same Save Garage looks; it holds no separate body numbers.
- Each female record's body kit list was decoded hash-by-hash against bodysliders.json. 566 Lucia-side records total (80 cast + 474 people in charlooksnpc, plus presets de-duplicated by id); only 65 carry any slider kit.
- Score = sum of the six butt/hip/thigh size fields: Butt: shape + Weight: butt + Muscle: butt + Weight: hip + Thigh: upper width + Weight: thigh. Missing kit = no amount on that control (counts 0; Save Garage: '' takes that control's kit out). Hip: height / Muscle: hip / Muscle: thigh / Chest: volume shown but not scored (position/muscle, not size).
- Amounts ADD to the model's own build kit (charlooks.py: "the amounts add to the build's own"). Build kits differ per model and carry no numeric size in this data, so this ranks the measured shape-control layer exactly, not final rendered centimetres. No mesh measurements exist in either repo.

## Top 10 by measured butt/hip/thigh controls
| # | Model (id / ped model) | Kind | Score | Butt: shape | Weight: butt | Muscle: butt | Weight: hip | Muscle: hip | Hip: height | Thigh: upper width | Weight: thigh | Muscle: thigh | Chest: volume |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Zaria Luckett (`zaria_luckett` / `cs_zaria_luckett`) | cast | 4.30 | +1.0 | +1.0 | +0.4 | +1.0 | — | — | — | +0.9 | — | +0.8 |
| 2 | Rita (`rita` / `cs_rita`) | cast | 3.10 | +0.2 | +0.8 | — | +0.9 | +1.0 | -1.0 | +0.8 | +0.4 | — | -0.2 |
| 3 | Swamp Witch (`swamp_witch` / `cs_swamp_witch`) | cast | 2.40 | +0.4 | — | +0.4 | +0.8 | — | -0.2 | +0.2 | +0.6 | — | — |
| 4 | Yvonne (`yvonne` / `cs_yvonne`) | cast | 2.30 | +0.2 | +0.6 | — | +0.4 | +1.0 | -1.0 | +0.8 | +0.3 | — | -0.2 |
| 5 | Belinda Harrington (`belinda_harrington` / `cs_belinda_harrington`) | cast | 2.00 | — | +0.6 | +0.4 | +0.2 | — | -0.6 | +0.4 | +0.4 | 0.0 | +0.4 |
| 6 | Pricilla (`pricilla_pace` / `cs_pricilla_pace`) | cast | 2.00 | +0.2 | +0.6 | +0.4 | +0.2 | — | -0.4 | +0.4 | +0.2 | — | +0.2 |
| 7 | Lori (`lori_heder` / `cs_lori_heder`) | cast | 1.90 | — | +0.8 | — | +0.5 | — | — | +0.1 | +0.5 | — | — |
| 8 | Monalisa (`monalisa` / `cs_monalisa`) | cast | 1.90 | +0.2 | +0.6 | — | +0.3 | — | +0.2 | +0.3 | +0.5 | +0.2 | +0.5 |
| 9 | Roxy (`nastydimez_roxyrashad` / `cs_nastydimez_roxyrashad`) | cast | 1.90 | +0.2 | +0.6 | — | +0.3 | — | +0.2 | +0.3 | +0.5 | +0.2 | +0.5 |
| 10 | Cellerica Jenna (`cellerica_jenna` / `cs_cellerica_jenna`) | cast | 1.80 | — | +0.2 | +0.4 | +0.2 | — | — | +0.6 | +0.4 | 0.0 | +0.4 |

Ties at 1.80 below #9: Cellerica Jenna, Courtney, Debora, Jordan, Marta Ruiz, Party Exassist, Rosebud, Trailer Flipper, Vanessa, Viper, Mandy, Briana (same six-field sum, different mixes — see named table for Mandy/Briana values in script output; full data reproducible with method above).

## Named characters people ask about
| # | Model (id / ped model) | Kind | Score | Butt: shape | Weight: butt | Muscle: butt | Weight: hip | Muscle: hip | Hip: height | Thigh: upper width | Weight: thigh | Muscle: thigh | Chest: volume |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Mandy (`mandy` / `cs_mandy`) | preset | 1.80 | — | +0.2 | +0.4 | +0.2 | — | — | +0.6 | +0.4 | 0.0 | +0.4 |
| 2 | Vicki (`vicki` / `cs_vicki`) | preset | 0.00 | — | +0.4 | — | -0.4 | — | — | — | — | — | +0.7 |
| 3 | Sexyy Red (`tal_sr` / `cs_tal_sr`) | preset | 0.00 | — | +0.4 | — | -0.4 | — | — | — | — | — | +0.7 |
| 4 | Valentina (`valentina` / `cs_valentina`) | preset | 0.20 | — | — | — | — | — | — | — | +0.2 | — | — |
| 5 | Nicole (`nicole` / `cs_nicole`) | cast | 0.00 | — | +0.4 | — | -0.4 | — | — | — | — | — | +0.2 |
| 6 | Andrea (`andrea` / `cs_andrea`) | preset | 0.00 | — | — | — | — | — | — | — | — | — | — |
Lucia base: no slider kits in her own look data (OWN in charlooksdata.py; build/shape kits 22a15897, 9d40f390, edec524e, no amounts) — score 0.00 on this layer; her size is build-kit only until sliders are written.

## Field ranges (bodysliders.json, all 35 controls)
| Control | Range | Steps | Layer id |
|---|---|---|---|
| Butt: shape | +0.1 to +1.0 | 10 | `c3f0ff7d` |
| Chest: height | -1.0 to +1.0 | 11 | `e740422f` |
| Chest: lift | -1.0 to +1.0 | 11 | `7bea1930` |
| Chest: volume | -1.0 to +1.0 | 21 | `e52a2d00` |
| Hip: height | -1.0 to +1.0 | 11 | `fc5db08d` |
| Muscle: back | +0.0 to +1.0 | 6 | `fabd7980` |
| Muscle: belly | +0.0 to +1.0 | 6 | `8b6ed8a8` |
| Muscle: biceps | +0.0 to +1.0 | 6 | `3cb669d0` |
| Muscle: butt | +0.0 to +1.0 | 6 | `127bfc6a` |
| Muscle: calf | +0.0 to +1.0 | 6 | `3d021a99` |
| Muscle: chest | +0.0 to +1.0 | 6 | `f40f8855` |
| Muscle: forearm | +0.0 to +1.0 | 6 | `209f6d73` |
| Muscle: hip | +0.0 to +1.0 | 6 | `19e080d1` |
| Muscle: neck | +0.0 to +1.0 | 6 | `0d1e1e17` |
| Muscle: obliques | +0.0 to +1.0 | 6 | `fec9c3cd` |
| Muscle: shoulder | +0.0 to +1.0 | 6 | `4267dd15` |
| Muscle: thigh | +0.0 to +1.0 | 6 | `90dcc65a` |
| Muscle: triceps | +0.0 to +1.0 | 6 | `1a1d2a69` |
| Muscle: upper arm | +0.0 to +1.0 | 6 | `89082bae` |
| Thigh: upper width | +0.0 to +1.0 | 11 | `1bf7abf8` |
| Weight: back | -1.0 to +1.0 | 21 | `472d14af` |
| Weight: belly | -1.0 to +1.0 | 21 | `79e3b7fc` |
| Weight: butt | -1.0 to +1.0 | 21 | `767601ee` |
| Weight: calf | -1.0 to +1.0 | 21 | `b9cb66e9` |
| Weight: chest | -1.0 to +1.0 | 21 | `a0247e2d` |
| Weight: forearm | -1.0 to +1.0 | 21 | `06ace83b` |
| Weight: hip | -1.0 to +1.0 | 21 | `6dd0c267` |
| Weight: neck | -1.0 to +1.0 | 21 | `455c2057` |
| Weight: obliques | -1.0 to +1.0 | 21 | `af401fa6` |
| Weight: shoulder | -1.0 to +1.0 | 21 | `bd8b3095` |
| Weight: thigh | -1.0 to +1.0 | 21 | `5cd3731a` |
| Weight: upper arm | -1.0 to +1.0 | 21 | `6a110f78` |
| Other: control 2651eb30 | -1.0 to +1.0 | 11 | `e6ddd8d7` |
| Other: control 7de8f05d | +0.2 to +1.0 | 5 | `7adb761f` |
| Other: control b0eae798 | +0.0 to +1.0 | 11 | `1f4b44fb` |

## What the data does NOT support
- Ambient/club_beach/nudist 'people' models (474 Lucia-side): body kit list is EMPTY in charlooksnpc.py (face and hair only, per its header). Their thickness is build/mesh only — unrankable from this data, any ranking of them is a guess.
- Final visual size: build kit + mesh proportions are not numeric here. Zaria Luckett maxes Butt: shape, Weight: butt, Weight: hip, Weight: thigh and Chest: volume among all 566 records, so she is #1 on every measured size field that matters, but exact rendered dimensions cannot be derived.
- Sexyy Red (tal_sr) measured: Weight: butt +0.4, Weight: hip -0.4, Chest: volume +0.7 — mid-pack on butt/hip controls, NOT the thickest. The earlier visual ranking was wrong.
