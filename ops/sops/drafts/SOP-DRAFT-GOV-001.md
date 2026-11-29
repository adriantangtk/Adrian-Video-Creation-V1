# SOP-DRAFT-GOV-001 · AI agent approvals & emergency stop
**Status: DRAFT, awaiting management approval** · Owner: Managing Director

1. Every connector action is classified by `ops/config/approval_matrix.yaml` (L1 read, L2 SOP-controlled, L3 human approval, L4 prohibited).
2. Enforcement is the PreToolUse hook `ops/scripts/gate_hook.py`: L3 always produces a Claude Code permission prompt for the owner; L4 is denied; nothing can be "pre-approved" by an agent.
3. L2 actions run without a prompt only when listed in `ops/config/standing_authorisations.yaml` with `approved_by` (a named manager). No standing authorisations exist yet.
4. Approvals for business decisions are recorded with `ttos.py approval decide <id> approved|rejected --by <name>`; agents cannot record decisions and a rejected approval cannot be re-decided.
5. **STOP ALL:** `ttos.py stop` (or say "STOP ALL"). All L2/L3 connector actions are denied until `ttos.py resume --by <name>`. Scheduled tasks must also be paused in claude.ai; the stop command lists which.
6. Audit: every gated action, task change, approval and workflow run is written to a hash-chained log (`ttos.py audit-verify`). Logs are never edited.
7. Changing this SOP, the matrix or budgets is itself an L3 action.
