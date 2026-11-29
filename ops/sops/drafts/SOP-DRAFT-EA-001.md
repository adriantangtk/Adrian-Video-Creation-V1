# SOP-DRAFT-EA-001 · Daily management briefing
**Status: DRAFT, awaiting management approval** · Owner (proposed): Managing Director · Agent: executive-assistant · Level: L1 (read-only)

**Purpose:** give management one short read each working morning: programmes this week and their readiness, pipeline, items needing a decision.

**Inputs (read-only):** Training Days Google Calendar (next 14 days); Zoho CRM Deals (most recently modified 100+); Gmail unread + important (subject/sender only).

**Steps**
1. Fetch each source with its connector into `ops/private/inbox/<source>-<date>.json`.
2. `ttos.py dig calendar <file>` and `ttos.py dig deals <file>` (records what changed since yesterday).
3. `ttos.py run WF-001` writes `ops/private/reports/brief-<date>.md`.
4. The agent adds at most 5 lines of judgement (priorities, risks) clearly marked "Assessment".
5. QA: every number in the brief must trace to the snapshot; no external messages are sent.

**Outputs:** brief in reports/, optional summary to the owner in the session.
**Escalation:** any programme within 3 days with a red flag → top of the brief.
**KPIs:** brief ready by 08:00 MYT on working days; zero unverifiable figures.
**Exceptions:** connector failure → brief says which source is missing; never fills gaps with guesses.
