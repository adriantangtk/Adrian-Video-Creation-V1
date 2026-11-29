#!/usr/bin/env python3
"""Claude Code PreToolUse hook: enforce the approval matrix in the execution layer.

L1 -> allow (audit-logged)   L2 -> allow only with a standing authorisation, else ask
L3 -> ask (the owner sees a permission prompt, in every permission mode)   L4 -> deny
STOP ALL active -> deny every L2/L3 action.
Fails closed for connector tools: if the matrix cannot be read, MCP calls are asked, not allowed.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def main():
    try:
        ev = json.load(sys.stdin)
    except Exception:
        return 0
    tool = ev.get("tool_name", "")
    if not tool.startswith("mcp__"):
        return 0  # local tools follow Claude Code's own permission rules
    try:
        import ttos
        decision, level, reason = ttos.gate(tool)
        if level != "L1" or decision != "allow":
            ttos.audit("agent", "gate", {"tool": tool, "level": level, "decision": decision})
    except Exception as ex:  # fail closed
        decision, level, reason = "ask", "L3", f"approval matrix unavailable ({ex})"
    if decision == "allow":
        return 0
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": f"[Thriving Talents OS {level}] {reason}"}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
