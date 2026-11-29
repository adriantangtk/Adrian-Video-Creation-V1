---
name: company-dig
description: DIG for the company (not a video project): incremental refresh of calendar, CRM and Drive SOP/document changes since the last run. Use when the owner says DIG for the company or a department.
---
# Company DIG (incremental)
1. Ask which scope if unclear: company-wide, a department, or a video project (→ cinematic-video-production).
2. Fetch the same sources as the briefing; `ttos.py dig <source> <file>` prints only new/changed ids against the stored manifest. Process only those.
3. Drive documents: `search_files` with `modifiedTime > '<last dig time>'` and SOP-type titles; register new SOP candidates in `ops/sops/registry.yaml` as `found_unverified`. Never open credential/password documents.
4. `not_in_latest` ids are reported, never treated as deletions.
5. Route follow-ups with `ttos.py task add ... --idem <source:id>`; report ≤10 lines.
