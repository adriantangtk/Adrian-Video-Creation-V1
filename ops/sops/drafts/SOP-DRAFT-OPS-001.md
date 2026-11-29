# SOP-DRAFT-OPS-001 · Programme readiness check
**Status: DRAFT, awaiting management approval** · Owner (proposed): Operations lead · Agent: project-event-ops · Level: L1

**Purpose:** catch unconfirmed trainers, venues and people before a programme runs.

**Calendar conventions observed (to be confirmed by management):** title prefix `(C)`/`[C]`/`[CONFIRMED]` = confirmed; `(T)`/`[tentative]` = tentative; `[P]` = meaning not yet confirmed; 7-digit job number (e.g. 26xxxxx, `P` prefix for third-party "TP" jobs); description `AM: <name>` = account manager; trailing "- <Name>" = trainer.

**Checks (`ttos.py report readiness`):** not confirmed; trainer undecided ("X or Y"); no venue; no AM; any attendee declined; external trainer/vendor not responded; no people assigned. Events ≤3 days out are weighted double. `ttos.py report crosscheck` compares calendar job numbers with the CRM stage.

**Escalation:** red items ≤3 days out → management the same morning. Safety concerns → always escalate.
**Not allowed:** editing calendar events or messaging trainers/clients without approval (L3).
