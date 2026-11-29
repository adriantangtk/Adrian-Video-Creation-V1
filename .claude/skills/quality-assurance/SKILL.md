---
name: quality-assurance
description: Independent QA of Thriving Talents OS outputs and the AUDIT command: number traceability, SOP compliance, privacy/PDPA, proofreading, approval and audit-log integrity.
---
# Quality assurance (agent qa-compliance; never review your own output)
Checklist per output: (1) every figure traces to a snapshot in ops/private/data; (2) correct SOP and status used;
(3) no external send/publish without an approval record; (4) no personal data beyond need, nothing confidential
in git-tracked files (`git ls-files | xargs grep -l` for client names/emails if in doubt); (5) spelling and naming;
(6) estimates labelled. AUDIT adds: `ttos.py audit-verify`, `python3 -m pytest -q ops/tests`, check
`.claude/settings.json` still has the gate hook, and `git ls-files ops/private` is empty. Return PASS/FAIL + reasons.
