# SOP-DRAFT-SAL-001 · Sales pipeline review & CRM hygiene
**Status: DRAFT, awaiting management approval** · Owner (proposed): Head of Sales · Agent: sales-bd · Level: L1 (read-only; CRM writes are L3)

**Purpose:** find stalled deals, missing data and follow-ups so account managers act on them.

**Rules applied by `ttos.py report pipeline`:** open stages = Qualification, Proposal/Price Quote, Negotiation/Review, Highly Confirmed, Deals Postponed. Flags: no closing date; closing date passed; no amount; no CRM update for >14 days; Qualification for >7 days. Weighted value = amount × CRM stage probability.

**Steps:** fetch Deals → `ttos.py dig deals` → `ttos.py run WF-002` → agent drafts follow-up suggestions per owner (internal only) → QA.
**Not allowed:** changing CRM records, offering discounts, contacting clients. Proposed CRM fixes are listed for the owner to apply or approve (L3).
**Escalation:** deals ≥ RM100k with no update in 14 days → management.
**Open questions for management:** stage definitions and the meaning of 'Deals Servicing' vs 'Deals Completed'; whether closing dates are mandatory.
