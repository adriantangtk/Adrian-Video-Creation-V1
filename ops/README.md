# Thriving Talents AI operating system (v0.1, foundation)

A script-first, approval-gated operating layer for Claude Code. Claude reads company systems through the
claude.ai connectors, deterministic Python does the counting, flagging, logging and reporting, and Claude
adds judgement. Nothing is sent, published or changed outside this repo without the owner's approval.

> **This repository is public.** Company and client data live only in `ops/private/` (git-ignored).
> Recommended next step: move `ops/` and `.claude/agents|skills` into a private repository (see open questions).

## Component status (2026-11-29)

| Component | Status |
|---|---|
| Engine `ops/scripts/ttos.py` (tasks, approvals, audit, STOP, DIG, reports, dashboard) | **Implemented and tested** (13 automated tests, synthetic data) |
| Approval gate hook (`gate_hook.py`, PreToolUse on every connector tool) | **Implemented and tested**; rules **awaiting management approval** |
| Google Calendar, Google Drive, Gmail, Zoho CRM connectors | **Operational**: real read-only calls succeeded |
| Pilot workflows WF-001 brief, WF-002 pipeline, WF-003 readiness | **Run once on real data, manually**; schedules **awaiting approval** |
| Management dashboard (static HTML, no tokens to view) | **Implemented and tested**; finance/marketing panels **blocked** (no data source) |
| 14 agent definitions (`.claude/agents/`) | **Implemented, not yet exercised individually** |
| Skills: company-orchestration, daily-management-briefing, sales-pipeline, event-operations, company-dig, quality-assurance | **Implemented**; briefing/pipeline/readiness paths tested |
| cinematic-video-production skill | **Preserved** (restored from branch `claude/adoring-ride-ob5spn`, unchanged) |
| SOP registry | **Implemented**: 10 documents found (unverified), 4 drafts, 10 gaps |
| Scheduled execution | **Proposed**: 8 workflows defined, 0 enabled |
| Finance, HR, Marketing analytics, Customer success data | **Blocked**: accounting / analytics / feedback sources not connected |
| Notion, Zoom, Miro connectors | **Awaiting authentication** (connect_incomplete in claude.ai) |
| Slack, HubSpot, Salesforce, MS365, etc. (sales plugin servers) | **Blocked** by this environment's network policy; only needed if the company uses them |

## Daily use (from the Claude app)

Say a command; the `company-orchestration` skill routes it:
`RUN COMPANY` · `CEO BRIEF` · `STATUS` · `DIG` · `SALES` · `OPERATIONS` · `MARKETING` · `FINANCE` · `HR` ·
`CREATE CONTENT` · `NEW CLIENT` · `NEW PROJECT` · `FIND OPPORTUNITIES` · `AUDIT` · `OPTIMISE` · `APPROVALS` ·
`SAVE SKILL` · `STOP ALL`.

## Engine commands

```bash
python3 ops/scripts/ttos.py status
```
```bash
python3 ops/scripts/ttos.py dig calendar ops/private/inbox/<file>.json   # or: dig deals <file>
```
```bash
python3 ops/scripts/ttos.py run WF-001          # WF-002 pipeline, WF-003 readiness
```
```bash
python3 ops/scripts/ttos.py report crosscheck   # calendar vs CRM
```
```bash
python3 ops/scripts/ttos.py dashboard           # writes ops/private/dashboards/index.html
```
```bash
python3 ops/scripts/ttos.py stop                # STOP ALL; resume with: resume --by <name>
```
```bash
python3 ops/scripts/ttos.py approval decide A-xxxx approved --by "<manager name>"
```

## How control works

1. **Autonomy levels** (`config/approval_matrix.yaml`): L1 read/analyse/draft internally → allowed and logged.
   L2 drafts and inbox organisation → asks unless a manager-signed standing authorisation exists.
   L3 send/publish/schedule/CRM write/paid generation/share → **always prompts the owner**. L4 delete mail,
   bulk delete, cancel subscriptions → **denied**. Unknown connector tools default to L3.
2. **Enforcement in the execution layer:** the PreToolUse hook in `.claude/settings.json` runs before every
   connector call. Agent prompts cannot bypass it. If the matrix is unreadable it fails closed (asks).
3. **STOP ALL** denies every L2/L3 action at once. Scheduled tasks (when enabled) must also be paused in
   claude.ai; `ttos.py stop` lists them.
4. **Audit log:** a hash-chained JSONL (`ops/private/state/audit.jsonl`); `ttos.py audit-verify` detects edits.
5. **Tasks** cannot be marked Completed without a verification note; idempotency keys stop duplicate tasks.
   Approval decisions need a named human; a rejected approval cannot be re-decided.
6. **Least privilege:** each agent has only the connector tools its role needs (`config/permissions.yaml`,
   checked by tests). Agents never open credential documents.

Limits, stated plainly: the hook governs connector tools. Shell commands (Bash) follow Claude Code's own
permission mode, so an agent with Bash could still run arbitrary code. Keep the session in a permission
mode that asks before network-reaching shell commands if that matters to you. Token use and connector spend
are not exposed to this system, so the dashboard does not show them.

## Script-first and token strategy

- Connector data is saved once to `ops/private/inbox/`; `dig` keeps a manifest and reports only new/changed ids.
- All counting, flagging, matching and formatting is Python (zero tokens); Claude reads the short reports
  and adds ≤5 lines of judgement.
- Model tiers in agent definitions: haiku for SOP lookup, sonnet for departmental work, opus for COO and strategy.
- Limits (`config/budgets.yaml`, proposed): ≤3 parallel subagents, no nested spawning, ≤2 retries, 20-min runs.

## Scheduling (proposed, not enabled)

Claude Code cloud scheduled tasks can run the skills on a cron (times in `config/workflows.yaml`, MYT).
A local session does not run when the laptop is off; cloud scheduled tasks do. Each enabled workflow gets one
scheduled task; pause = disable it or `STOP ALL`. Nothing is scheduled until management approves A-…0001.

## Backup and recovery

- Code, config, SOP drafts, agents and skills: git (push to GitHub after every change).
- `ops/private/` (snapshots, reports, task DB, audit log) is **not** in git. In a cloud session it disappears
  when the container is recycled. Until a private store is chosen, every report the owner needs is sent to them
  directly, and snapshots can be re-fetched from the source systems (they are read-only copies).
- Recovery: clone the repo, `pip install pyyaml pytest`, `python3 -m pytest -q ops/tests`, re-run `dig` on fresh
  snapshots. The source of truth stays in Google Workspace and Zoho.

## Open questions for management

1. **Where should the OS live?** This repo is public. Options: the existing private repo, or a new private
   repo; `ops/private` could then be committed (still no secrets).
2. **Approvals:** who may approve what (quotations, discounts, client emails, scheduling), and value limits?
3. **SOPs:** which of the 10 found documents are current and approved, and who owns each?
4. **Calendar conventions:** confirm (C)/(T)/[P] meanings, job-number format, "AM:" and trainer notation.
5. **CRM:** are closing dates mandatory? Meaning of "Deals Servicing" vs "Deals Completed" vs "Closed Won"?
6. **Finance:** which accounting system (Xero, SQL Account, AutoCount, other)? Read-only access possible?
7. **Budgets:** monthly cap for paid generation (HeyGen/OpenArt/Canva AI), token budget per day?
8. **Schedules:** approve WF-001..003 on weekdays? Who receives the output?
9. **Channels:** is WhatsApp Business, Slack or Teams used internally? Any social analytics access?
10. **PDPA:** who is the data-protection officer, and may participant data be processed by AI tools?
