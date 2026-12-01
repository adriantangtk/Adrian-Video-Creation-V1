# S01E01 visual prompts & production plan — v01 (nothing generated)

Character refs: BD-CHAR-A and BD-CHAR-B design-approved (owner sheet v01, see 01_CHARACTERS/references/); BD-CHAR-B-NB not yet generated.

| ID | Prompt | Tool | Safety |
|---|---|---|---|
| VP01 | Extreme close-up of a simple analogue wall clock in a dark home kitchen, hands moving to 3:00, cool moonlight, shallow depth of field, documentary style, 9:16 | HeyGen text_to_video 5 s, or HyperFrames clock graphic (free) | — |
| VP02 | BLURDAD avatar (BD-CHAR-A: olive field shirt with BLURDAD patch, binoculars), dim hallway, clicks on a torch, whispering expression | HeyGen create_video_from_avatar | — |
| VP03 | Original fictional newborn (~1 month) in cream teddy-bear-print sleepsuit (matches BD-CHAR-B), awake, lying on back on a firm flat playmat, alert eyes, warm lamp light, slow push-in, wildlife-documentary framing, 9:16 | HeyGen image_to_video from approved BD-CHAR-B-NB still | Awake, on back, nothing loose around baby |
| VP04a/b/c | Same baby: (a) head turning to one side with mouth slightly open; (b) small lip-smacking movement; (c) small fist moving toward mouth. Extreme close-ups, shallow focus | HeyGen image_to_video ×3 | No bottle, no breast, no feeding shown |
| VP05 | BLURDAD avatar beside a tidy counter with a capped baby bottle and open notebook, deadpan resigned expression | HeyGen avatar + HyperFrames threat-meter overlay | Bottle capped, not in use |
| VP06 | Field-report card: kraft paper, olive/khaki palette, icons for rooting, lip smacking, hands to mouth; timeline ending in "crying = late cue" | HyperFrames (local, free) | Wording must match verified sources |
| VP07 | Warm lamp, silhouette of an adult cradling a calm newborn against the chest, faces not detailed, soft rim light | HeyGen image_to_video | No feeding, no sleep surface shown |
| VP08 | BLURDAD avatar MCU, closes notebook, looks into lens, tiny smile; then end card | HeyGen avatar + HyperFrames end card | — |

## HeyGen plan (needs Gate B before any credit is spent)
- Host: 3 avatar segments (SC02, SC05, SC08, ~17 s) with one avatar + one voice. Owner must choose an authorised avatar_id and voice_id (or approve a new prompt avatar).
- Narration over baby/graphic scenes: same voice via `create_speech`, so the whole voiceover is one consistent track.
- Baby: 5 short image_to_video clips from one approved still. Continuity is not guaranteed; if faces drift, replace with illustrated/silhouette inserts.
- Assembly, graphics, captions, SFX: local HyperFrames + `tools/render.js` (no credits).
- Credit estimate: check pricing with `get_account_info` / tool docs before Gate B; not quoted here because it was not verified.
