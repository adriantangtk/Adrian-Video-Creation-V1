# BLURDAD — Baby Wildlife. Dad Survival.

Workspace for the BLURDAD series. Source of truth: `00_BRAND_BIBLE/BD_Master_Prompt_v2.0.md`.

## Status (2026-12-01)
- Workspace, capability matrix, cast registry and Season 1 tracker: initialised.
- S01E01 The Milk Goblin: **SCRIPT DRAFT**. Full package drafted. Nothing generated, rendered or published.
- Open gates: **A** (cast identity), **B** (script, storyboard, generation budget). Research verification blocked by network.

## Map
| Path | What |
|---|---|
| `00_BRAND_BIBLE/` | Master prompt v2.0 |
| `01_CHARACTERS/` | `character_registry.json`, reference-sheet prompts |
| `02_SEASONS/Season_01/` | `season_tracker.csv` (20 eps), `episode_registry.json`, `Episode_01/` package |
| `06_AUTOMATION/` | `capability_matrix.md`, `blurdad.py` (registry / validate / status) |

```bash
python3 BLURDAD/06_AUTOMATION/blurdad.py validate
```

## Decision log
| Date | Decision | By |
|---|---|---|
| 2026-12-01 | Initialised from master prompt v2.0. Format 9:16 per bible (overrides the repo's landscape-by-default rule for client work). | Claude (default) |
| 2026-12-01 | Pilot uses a newborn variant of Specimen B (BD-CHAR-B-NB), since hunger-cue content is 0–3 months. | Claude (default, needs Gate A) |
| 2026-12-01 | Dropped the unsourced "small stomachs" line from the pilot. | Claude (default) |
| 2026-12-01 | Graphics, captions and assembly will be local (HyperFrames); HeyGen only for host and baby clips. | Claude (default) |
| 2026-12-01 | Adopted owner's character sheet v01 as canonical cast (BLURDAD, Specimen B 6–9 m, croc mascot). Crops in `01_CHARACTERS/references/`. | Owner |
| 2026-12-01 | Sheet's "Sleepy" panel not to be reused for sleep scenes (soft bedding). | Claude (safety) |
| 2026-12-01 | BLURDAD face = character-sheet AI face (`BD-CHAR-A_host_portrait_v08_1.png`); voice = owner's clone at -3.5 semitones, enthusiastic delivery (energy inspired by classic wildlife presenters, no imitation). | Owner |
| 2026-12-01 | BLURDAD host switched to owner's own photo with camo vest (`BD-CHAR-A_camo_v09_2.png`, HeyGen look `bd5c99fa…`). Test clip v02 rendered. | Owner |
| 2026-12-01 | Host look switched to explorer + patch; HeyGen Avatar 6 Pro with owner digital twin as motion reference, motion "less" (owner: previous motion looked too AI). TTS spelling "Blur Dad" for correct pronunciation. | Owner |
