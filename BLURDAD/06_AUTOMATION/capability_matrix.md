# BLURDAD capability matrix — v01 (checked 2026-12-01)

Status key: VERIFIED = checked with a real call this session. AVAILABLE = tool is listed but not exercised. NOT AVAILABLE = no tool or blocked. Nothing paid was run.

| Tool | Supported actions (documented) | Permissions / limits | Cost | Status | Fallback |
|---|---|---|---|---|---|
| HeyGen (MCP connector) | Avatar video (`create_video_from_avatar`), TTS (`create_speech`), voices, photo/prompt avatars, `create_image`, short model video (`text_to_video` / `image_to_video` / `reference_to_video`, 5–30 s), Video Agent | Pro plan, owner's account. 801 premium credits, reset 2026-12-29 | Credits per render (check `get_account_info` before each batch) | VERIFIED (account read only) | No avatar selected yet → Gate A. Baby action scenes: continuity NOT guaranteed; fallback = illustrated/prop inserts |
| HeyGen social publishing (`publish_video_to_social`, `connect_social_account`) | Listed by connector | No social account connected or checked | — | AVAILABLE, not verified | Manual upload by owner |
| TikTok direct connector | — | None in this session | — | NOT AVAILABLE | Manual upload from `04_PUBLISHING/` package |
| YouTube direct connector | — | None in this session | — | NOT AVAILABLE | Manual upload; Composio YouTube toolkit could be checked later (needs owner connection) |
| Web search | `WebSearch` | Works | Low | VERIFIED | — |
| Direct page fetch (cdc.gov, healthychildren.org, nhs.uk) | WebFetch | Blocked by this environment's network policy (DNS fails) | — | NOT AVAILABLE | Allow these hosts in the environment, then re-verify sources |
| OpenArt / Canva (MCP) | Image & video generation, design | Not exercised | Credits | AVAILABLE, not verified | Alternative for cast reference sheets |
| Storage | This GitHub repo, branch `claude/tender-rubin-404lee` | Push allowed to this branch only | Free | VERIFIED | — |
| Python 3 + FFmpeg | Manifests, validation, SRT, assembly | Local container | Free | VERIFIED | — |
| HyperFrames + `tools/render.js` | Graphics overlays (field report, specimen ID, threat meter), captions, final 9:16 assembly | Local; never `hyperframes render` (see CLAUDE.md) | Free | VERIFIED (installed) | — |
| Scheduler | Claude scheduled tasks exist, none created | Needs explicit owner request | — | AVAILABLE, unused | No background automation claimed |

Defaults: every external action is dry-run first; no spend, publish, schedule, delete or settings change without the specific gate approval.
