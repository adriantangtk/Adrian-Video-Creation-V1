# Thriving Talents Content Operating System

Educate. Engage. Build Trust. Convert.

## Host
Adrian's existing HeyGen Digital Twin is the only recurring host. Do not create a new avatar or voice unless Adrian asks for one.
The IDs, engine, voice and motion prompts per style are in `config/twin.json`.

## Six series (Season 1 = 20 episodes each, 120 total)
| Code | Series | Default style / alternate |
|---|---|---|
| TB | Team Building Unpacked | B / D |
| WS | Workshops That Work: Short-Term & Long-Term Development | B / A |
| KS | Keynote Speaking & Corporate Events | E / A |
| LL | Leadership Lab | C / A |
| HR | HRDC Explained (every claim verified against hrdcorp.gov.my before publishing) | A / D |
| DB | Daily Business & Workplace Insights | D / C |

Styles: A Corporate Insider · B Workshop Consultant · C Leadership Conversation · D Quick Tip · E Event Expert.

## Files
- `db/episodes.csv`: the episode database and tracker (status, research, assets, HeyGen ID, publishing URLs, analytics, enquiries, follow-ups).
- `seed/season1.json`: the original Season 1 plan.
- `calendar/<start>.csv`: posting calendars (weekdays, about 80% educational / 15% story / 5% promotion; public holidays skipped).
- `episodes/<id>/`: `script.md` (hooks, spoken script, delivery notes, sources), `package.md` (production plan + five platform packages), `heygen-request.json`.
- `tools/tt.py`: the automation CLI (see its header for every command).

## Status flow
planned → researched → scripted → approved_script → generated → qc_passed → packaged → approved_publish → published

Adrian's approval is required at **approved_script** (before credits are spent) and **approved_publish** (before anything is posted). Nothing is published, scheduled or paid for without it.

## Script rules
- 30-60 s (about 75-150 words), short spoken sentences, one idea per sentence.
- Structure: hook → workplace problem → insight → practical recommendation → memorable close → optional soft CTA.
- Only spoken words go in the SPOKEN block; delivery notes stay outside it.
- Natural Malaysian conversational English: colleague-to-colleague, not presenter, guru or salesperson.
- Never invent Adrian's personal experiences or client stories. Story slots need his real material.
- HRDC: verify on the official HRD Corp site and circulars at time of production, and cite the source in the script.
- Proofread all on-screen text, captions and posts.

## Quick commands → what runs
| Command | Steps |
|---|---|
| TODAY'S TIP | `tt.py next --series DB` → research → `package` → script → `duration` → present |
| PRODUCE NEXT EPISODE | `tt.py next` → research → script (3 hooks) → `duration` → `heygen` payload → approval → generate → QC → package |
| BATCH 6 | `next --series` for each of TB WS KS LL HR DB → same as above ×6 |
| PLAN NEXT SEASON | draft `seed/season2.json` → `dupes` check against the database → append rows |
| GENERATE VIDEO | send `episodes/<id>/heygen-request.json` to HeyGen `create_video_from_avatar` → poll → `set heygen_video_id=… status=generated` |
| PREPARE TO PUBLISH | finish `package.md` → present for approval |
| REVIEW PERFORMANCE | enter platform numbers in the CSV → `tt.py report` |
| RUN CONTENT ENGINE | all of the above for this week's calendar slots; report completed actions, blockers and next steps |

## Publishing
HeyGen has a `publish_video_to_social` tool, but no social accounts are connected yet. Publishing stays manual, or goes through a connected account once Adrian connects one and approves each post.
