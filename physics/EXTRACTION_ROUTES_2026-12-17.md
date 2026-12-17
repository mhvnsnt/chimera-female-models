# GTA VI animation/physics extraction routes — hunted 2026-12-17

## What exists now (open-source tools, all need YOUR OWN game files)
Game data lives in RPF9 archives (161GB, 22 archives per rage-tools-vi). Every tool below reads key material at runtime from your own executable (`game_scarlett_master.exe` Xbox / `eboot.bin` PS5); none ship keys or game data.

| Tool | Animation/physics capability | Source |
|---|---|---|
| SixNG (holdmysocks, GPL-3.0) | **Exports character + animal animations to GLB**, rigged characters, hair to Alembic, hair/cloth/soft-body physics previews (v0.49-0.50) | github.com/holdmysocks/SixNG |
| leonida-forge (GPL-3.0) | Parses animation clips/blocks, drawables, PSIN; CLI+desktop | github.com/leonidaforge/leonida-forge |
| rage-tools-vi (lynxnathan, MIT) | Models/textures/skeletons/**animations** workbench, RPF9 indexing whole corpus, writes back | github.com/lynxnathan/rage-tools-vi |
| Chomp (MIT/Apache) | Experimental human animations on reference skeleton, 3000+ character models, GLB export | github.com/dhannyell/chomp |
| OpenSix | Ped animation player, modular characters, GLB/FBX export | github.com/cyberpulse2077/OpenSix |
| OpenVI / openrage / Two-Play openRAGE | Browse/preview animations in RPF9, extract | github |
| gta6-explorer (HolyRoses, MIT) | RPF9/textures/audio/shaders; models via SixNG backend | github.com/HolyRoses/gta6-explorer |
| forge9 / vicerpf / rpf9-explorer | RPF9 decrypt/list/extract/repack, glTF drawables | github |
| ViceViewerVI | First PS5 RPF9 explorer, keys from own eboot.bin | github.com/rpfexplorer/ViceViewerVI |
| awesome-gta6-reverse-engineering (CC0) | Curated index of all above, updated daily | github.com/Ahmet-Dedeler/awesome-gta6-reverse-engineering |

## The one missing input: a readable game-file copy
- Xbox Series X install: encrypted, no file export route. Cloud save route (proven) gives saves only.
- PS5: jailbroken PS5 can dump own copy; ViceViewerVI/openrage read it.
- PC: no official PC release; community translation layers (VIctory forks, VODKA, larp, AME) run Xbox build on PC from a dumped copy — many DMCA-taken-down Dec 2026, survivors listed in awesome list.
- Community dumps of game files = copyrighted leak distribution; not fetched. Tools above are the legal route with an own-copy dump.

## Pipeline ready to run the day a dump lands
1. SixNG export female character animations -> GLB clips onto our 639-joint rigs (SEC/PH jiggle bones already mapped in rig_bones_hierarchy.json.gz).
2. leonida-forge/rage-tools-vi parse animation blocks + PSIN physics structs (solver values: stiffness/damping/mass live in PSIN/metadata, schema DB 6710 structs via forge9).
3. Hair Alembic + cloth/soft-body params from SixNG previews.
4. Verify clips on Lucia/Zaria/Bae-Luxe renders, gate: source-true, no squash.

## Save Garage status
v1.63.1 (2026-12-15) current; wardrobe idle animations in preview only, no clip export. Recheck each release: github.com/NotHGM/save-garage/releases

## Already in this repo
PH 52 physics bones, SEC 4 jiggle bones, FB facial, BM/MH deformation — full hierarchy extracted. Spring recreation layer for Blender/Godot/Unity until real solver values land.
