"""Tests for the Thriving Talents OS engine. Uses synthetic sample data only (no company data).
Run: python3 -m pytest -q ops/tests"""
import json, os, subprocess, sys
from pathlib import Path

import pytest

OPS = Path(__file__).resolve().parents[1]
ROOT = OPS.parent
sys.path.insert(0, str(OPS / "scripts"))


@pytest.fixture()
def T(tmp_path, monkeypatch):
    monkeypatch.setenv("TTOS_PRIVATE", str(tmp_path))
    monkeypatch.setenv("TTOS_NOW", "2026-12-01T08:00:00+08:00")
    import importlib, ttos
    importlib.reload(ttos)
    return ttos


CAL = {"events": [
    {"id": "e1", "summary": "(C) 2611001 Acme Leadership - Jane", "start": "2026-12-02", "end": "2026-12-03",
     "location": "Hotel A", "description": "AM: Alex", "updated": "u1",
     "attendees": [["jane@trainer.example", "accepted"]]},
    {"id": "e2", "summary": "(T) 2611002 Beta Workshop - MT or Reinald", "start": "2026-12-03", "end": "2026-12-04",
     "location": "", "description": "", "updated": "u1", "attendees": []},
    {"id": "e3", "summary": "[C] 2611003 Gamma TB 2 Days", "start": "2026-12-20", "end": "2026-12-22",
     "location": "", "description": "AM: Sam", "updated": "u1",
     "attendees": [["x@trainer.example", "declined"]]},
]}
DEALS = {"columns": ["id", "name", "stage", "amount", "probability", "closing_date", "owner", "modified", "created"], "rows": [
    ["d1", "2611001 Acme Leadership", "Closed Won", 10000, 100, "2026-11-20", "A", "2026-11-25", "2026-11-10"],
    ["d2", "2611002 Beta Workshop", "Qualification", 13000, 0, None, "B", "2026-11-11", "2026-11-11"],
    ["d3", "2611003 Gamma TB 1 Day", "Negotiation/Review", 20000, 60, None, "A", "2026-11-28", "2026-11-20"],
    ["d4", "Delta Programme", "Closed Lost", 5000, 0, "2026-11-18", "B", "2026-11-18", "2026-09-01"],
]}


def write(tmp, name, obj):
    p = Path(tmp) / name
    p.write_text(json.dumps(obj))
    return p


def test_gate_levels(T):
    assert T.gate("mcp__Gmail__send_message")[0] == "ask"
    assert T.gate("mcp__Gmail__trash_thread")[0] == "deny"
    assert T.gate("mcp__Zoho_CRM__getRecords")[0] == "allow"
    assert T.gate("mcp__Zoho_CRM__updateRecords")[0] == "ask"
    assert T.gate("mcp__Google_Calendar__list_events")[0] == "allow"
    assert T.gate("mcp__Google_Calendar__create_event")[0] == "ask"
    assert T.gate("mcp__Unknown__anything")[0] == "ask"      # unknown connector -> needs approval
    assert T.gate("Bash")[0] == "allow"                      # local tools follow Claude Code permissions


def test_stop_all_blocks_writes_not_reads(T):
    T.ensure_dirs(); T.STOP.write_text("x")
    assert T.gate("mcp__Gmail__send_message")[0] == "deny"
    assert T.gate("mcp__Gmail__create_draft")[0] == "deny"
    assert T.gate("mcp__Zoho_CRM__getRecords")[0] == "allow"
    with pytest.raises(SystemExit):
        T.run_workflow("WF-001")


def test_hook_output_format(tmp_path):
    env = dict(os.environ, TTOS_PRIVATE=str(tmp_path))
    out = subprocess.run([sys.executable, str(OPS / "scripts/gate_hook.py")], input='{"tool_name":"mcp__Gmail__send_message"}',
                         capture_output=True, text=True, env=env).stdout
    assert json.loads(out)["hookSpecificOutput"]["permissionDecision"] == "ask"
    out = subprocess.run([sys.executable, str(OPS / "scripts/gate_hook.py")], input='{"tool_name":"mcp__Gmail__search_threads"}',
                         capture_output=True, text=True, env=env).stdout
    assert out.strip() == ""


def test_tasks_idempotent_and_verified(T):
    a, c1 = T.task_add("Sales", "sales-bd", "Follow up Beta", idem_key="deal:d2")
    b, c2 = T.task_add("Sales", "sales-bd", "Follow up Beta again", idem_key="deal:d2")
    assert a == b and c1 and not c2
    with pytest.raises(SystemExit):
        T.task_update(a, status="Completed")             # no verification -> refused
    T.task_update(a, status="Completed", verification="QA pass")
    with pytest.raises(SystemExit):
        T.task_update(a, status="Done")                  # invalid status


def test_approvals_human_only_and_final(T):
    aid = T.approval_request("send_quote", "Send quote to Beta")
    with pytest.raises(SystemExit):
        T.approval_decide(aid, "approved", by="claude")
    T.approval_decide(aid, "rejected", by="Adrian")
    with pytest.raises(SystemExit):
        T.approval_decide(aid, "approved", by="Adrian")  # rejected approval cannot be overridden


def test_audit_chain_detects_tampering(T):
    T.audit("t", "a1"); T.audit("t", "a2"); T.audit("t", "a3")
    assert T.audit_verify()[0]
    lines = T.AUDIT.read_text().splitlines()
    rec = json.loads(lines[1]); rec["action"] = "edited"; lines[1] = json.dumps(rec, sort_keys=True)
    T.AUDIT.write_text("\n".join(lines) + "\n")
    assert not T.audit_verify()[0]


def test_dig_incremental(T, tmp_path):
    f = write(tmp_path, "cal.json", CAL)
    r1 = T.dig("calendar", f)
    assert r1["first_run"] and len(r1["new"]) == 3
    cal2 = json.loads(json.dumps(CAL)); cal2["events"][0]["updated"] = "u2"; cal2["events"].pop()
    r2 = T.dig("calendar", write(tmp_path, "cal2.json", cal2))
    assert r2["changed"] == ["e1"] and r2["new"] == [] and r2["not_in_latest"] == ["e3"]


def test_readiness_flags(T, tmp_path):
    T.dig("calendar", write(tmp_path, "cal.json", CAL))
    ev = {e["id"]: e for e in T.readiness(30)}
    assert ev["e1"]["flags"] == []
    assert any("trainer not decided" in f for f in ev["e2"]["flags"])
    assert any(f.startswith("status tentative") for f in ev["e2"]["flags"])
    assert ev["e2"]["risk"] > ev["e3"]["risk"] > 0       # near-term weighting
    assert any("declined" in f for f in ev["e3"]["flags"])


def test_pipeline_and_crosscheck(T, tmp_path):
    T.dig("calendar", write(tmp_path, "cal.json", CAL))
    T.dig("deals", write(tmp_path, "deals.json", DEALS))
    p = T.pipeline()
    assert len(p["open"]) == 2 and p["open_value"] == 33000 and p["weighted"] == 12000
    flags = {r["id"]: r["flags"] for r in p["flagged"]}
    assert "no closing date" in flags["d2"] and any("Qualification" in f for f in flags["d2"])
    issues = " ".join(x["issue"] for x in T.crosscheck())
    assert "calendar confirmed but CRM stage is 'Negotiation/Review'" in issues   # e3 vs d3
    assert "delivery date held for an unwon deal" in issues                       # e2 vs d2
    assert "duration differs" in issues                                           # 2 Days vs 1 Day


def test_reports_and_dashboard(T, tmp_path):
    T.dig("calendar", write(tmp_path, "cal.json", CAL))
    T.dig("deals", write(tmp_path, "deals.json", DEALS))
    out, st = T.run_workflow("WF-001")
    assert st == "ok" and "CEO brief" in Path(out).read_text()
    html = T.dashboard().read_text()
    assert "Open pipeline" in html and "RM33,000" in html and "not connected" in html


def test_agents_match_permissions():
    import yaml
    perm = yaml.safe_load((OPS / "config/permissions.yaml").read_text())["agents"]
    files = {p.stem for p in (ROOT / ".claude/agents").glob("*.md")}
    assert files == set(perm)
    hr = (ROOT / ".claude/agents/hr-people.md").read_text()
    assert "Zoho" not in hr.split("---")[1] and "Gmail" not in hr.split("---")[1]


def test_settings_has_gate_hook():
    s = json.loads((ROOT / ".claude/settings.json").read_text())
    cmds = [h["command"] for m in s["hooks"]["PreToolUse"] for h in m["hooks"]]
    assert any("gate_hook.py" in c for c in cmds)


def test_private_data_not_tracked():
    out = subprocess.run(["git", "ls-files", "ops/private"], cwd=ROOT, capture_output=True, text=True).stdout
    assert out.strip() == ""
