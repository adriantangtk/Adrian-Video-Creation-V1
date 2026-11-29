---
name: sales-pipeline
description: Thriving Talents sales pipeline review and CRM hygiene from Zoho CRM (read-only). Use for SALES, pipeline review, stalled deals, follow-ups, forecast.
---
# Sales pipeline (WF-002, SOP-DRAFT-SAL-001, agent sales-bd)
1. Fetch Deals as in `daily-management-briefing` step 2 (page through `page_token` if the owner wants the full book; say when only page 1 was used).
2. `python3 ops/scripts/ttos.py dig deals <file>` → `run WF-002` → read `ops/private/reports/pipeline-<date>.md`.
3. Per owner, draft follow-up suggestions (internal). CRM corrections = a list for the owner (CRM writes are L3).
4. Never quote prices, discounts or commitments; use the proposal templates in the SOP registry only once approved.
