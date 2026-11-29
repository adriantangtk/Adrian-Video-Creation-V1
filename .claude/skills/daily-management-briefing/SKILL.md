---
name: daily-management-briefing
description: Build the Thriving Talents morning / CEO brief from the Training Days calendar, Zoho CRM deals and Gmail (read-only). Use for CEO BRIEF, RUN COMPANY, morning briefing, daily management report.
---
# Daily management briefing (WF-001, SOP-DRAFT-EA-001, Level 1)

1. Calendar: `mcp__Google_Calendar__list_calendars` → the calendar named "Training Days"; `list_events` on it, today → +14 days, orderBy startTime. Write a compact JSON to `ops/private/inbox/calendar-training-days-<date>.json` in the format of the existing inbox files (id, summary, start, end, location, description, updated, attendees [[email, responseStatus]]).
2. CRM: `mcp__Zoho_CRM__getRecords` module Deals, fields `Deal_Name,Stage,Amount,Closing_Date,Owner,Modified_Time,Created_Time,Probability`, sort Modified_Time desc, per_page 100. Save columnar JSON (see existing `zoho-deals-*.json`).
3. `python3 ops/scripts/ttos.py dig calendar <file>` and `... dig deals <file>`; then `... run WF-001`, `run WF-002`, `run WF-003`.
4. Optional: Gmail `search_threads` query `is:unread is:important newer_than:2d`, view THREAD_VIEW_SUMMARY: list senders/subjects only.
5. Read `ops/private/reports/brief-<date>.md`; add ≤5 lines labelled **Assessment**. `python3 ops/scripts/ttos.py dashboard` to refresh the dashboard.
6. Reply to the owner in ≤12 lines (phone). Name the report path. Nothing is sent externally.
