#!/usr/bin/env python3
"""ttos: Thriving Talents operating-system engine (script-first, no AI calls).

Deterministic work lives here: task registry, approvals, audit log, emergency stop,
SOP registry, connector snapshots with change detection (DIG), readiness / pipeline /
cross-check analysis, briefings and the HTML dashboard. Claude fetches connector data
into ops/private/inbox/*.json and calls these commands; it spends tokens only on judgement.

All company data and runtime state live in ops/private/ (git-ignored: this repo is public).
"""
from __future__ import annotations

import argparse, datetime as dt, hashlib, html, json, os, re, sqlite3, sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("pyyaml missing: pip install pyyaml")

OPS = Path(__file__).resolve().parents[1]
CFG = OPS / "config"
PRIV = Path(os.environ.get("TTOS_PRIVATE", OPS / "private"))
STATE, DATA, INBOX, REPORTS, DASH = (PRIV / d for d in ("state", "data", "inbox", "reports", "dashboards"))
DB = STATE / "ttos.db"
AUDIT = STATE / "audit.jsonl"
STOP = STATE / "STOP"
KL = dt.timezone(dt.timedelta(hours=8), "MYT")

TASK_STATUSES = ["New", "Queued", "In Progress", "Waiting for Information", "Waiting for Approval",
                 "Blocked", "Quality Review", "Completed", "Failed", "Cancelled"]
OPEN_STAGES = {"Qualification", "Needs Analysis", "Value Proposition", "Proposal/Price Quote",
               "Negotiation/Review", "Highly Confirmed", "Deals Postponed"}
WON_STAGES = {"Closed Won", "Deals Servicing", "Deals Completed"}
LOST_STAGES = {"Closed Lost", "Closed Lost to Competition"}


def now() -> dt.datetime:
    fixed = os.environ.get("TTOS_NOW")  # tests pin the clock
    return dt.datetime.fromisoformat(fixed) if fixed else dt.datetime.now(KL)


def today() -> dt.date:
    return now().date()


def ensure_dirs():
    for d in (STATE, DATA, INBOX, REPORTS, DASH):
        d.mkdir(parents=True, exist_ok=True)


def load_yaml(name):
    return yaml.safe_load((CFG / name).read_text())


# ------------------------------------------------------------------ audit log (hash-chained)
def audit(actor: str, action: str, detail: dict | None = None, outcome: str = "ok"):
    ensure_dirs()
    prev = "0" * 64
    if AUDIT.exists() and AUDIT.stat().st_size:
        with AUDIT.open("rb") as f:
            f.seek(max(0, AUDIT.stat().st_size - 4096))
            last = f.read().splitlines()[-1]
        prev = json.loads(last)["hash"]
    rec = {"ts": now().isoformat(timespec="seconds"), "actor": actor, "action": action,
           "detail": detail or {}, "outcome": outcome, "prev": prev}
    rec["hash"] = hashlib.sha256((prev + json.dumps(rec, sort_keys=True)).encode()).hexdigest()
    with AUDIT.open("a") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")
    return rec


def audit_verify() -> tuple[bool, int, str]:
    if not AUDIT.exists():
        return True, 0, "no audit log yet"
    prev, n = "0" * 64, 0
    for n, line in enumerate(AUDIT.read_text().splitlines(), 1):
        rec = json.loads(line)
        h = rec.pop("hash")
        if rec["prev"] != prev or hashlib.sha256((prev + json.dumps(rec, sort_keys=True)).encode()).hexdigest() != h:
            return False, n, f"chain broken at line {n}"
        prev = h
    return True, n, f"{n} records, chain intact"


# ------------------------------------------------------------------ database
SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks(
  id TEXT PRIMARY KEY, department TEXT, agent TEXT, description TEXT, objective TEXT,
  priority TEXT, sop TEXT, dependencies TEXT, approvals TEXT, due TEXT, status TEXT,
  deliverable TEXT, result TEXT, verification TEXT, errors TEXT DEFAULT '[]',
  idem_key TEXT UNIQUE, created TEXT, updated TEXT);
CREATE TABLE IF NOT EXISTS approvals(
  id TEXT PRIMARY KEY, task_id TEXT, action TEXT, level TEXT, summary TEXT, requested_by TEXT,
  status TEXT, decided_by TEXT, decided_at TEXT, note TEXT, created TEXT);
CREATE TABLE IF NOT EXISTS runs(
  id INTEGER PRIMARY KEY AUTOINCREMENT, workflow TEXT, started TEXT, finished TEXT,
  status TEXT, output TEXT, notes TEXT);
"""


def db():
    ensure_dirs()
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def next_id(con, table, prefix):
    n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] + 1
    return f"{prefix}-{today():%y%m%d}-{n:04d}"


def task_add(dept, agent, desc, priority="Normal", sop=None, due=None, deliverable=None,
             objective=None, approvals=None, idem_key=None, status="New"):
    con = db()
    if idem_key:
        row = con.execute("SELECT id FROM tasks WHERE idem_key=?", (idem_key,)).fetchone()
        if row:
            return row["id"], False
    tid = next_id(con, "tasks", "T")
    ts = now().isoformat(timespec="seconds")
    con.execute("INSERT INTO tasks(id,department,agent,description,objective,priority,sop,approvals,due,status,"
                "deliverable,idem_key,created,updated) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (tid, dept, agent, desc, objective, priority, sop, approvals, due, status, deliverable,
                 idem_key, ts, ts))
    con.commit()
    audit(agent or "ttos", "task.add", {"id": tid, "desc": desc[:120]})
    return tid, True


def task_update(tid, status=None, result=None, verification=None, error=None):
    if status and status not in TASK_STATUSES:
        raise SystemExit(f"bad status {status!r}; one of {TASK_STATUSES}")
    con = db()
    row = con.execute("SELECT * FROM tasks WHERE id=?", (tid,)).fetchone()
    if not row:
        raise SystemExit(f"no task {tid}")
    if status == "Completed" and not (verification or row["verification"]):
        raise SystemExit("refused: a task is only Completed once its output is verified (pass --verification)")
    errs = json.loads(row["errors"] or "[]")
    if error:
        errs.append({"ts": now().isoformat(timespec="seconds"), "error": error})
    con.execute("UPDATE tasks SET status=COALESCE(?,status), result=COALESCE(?,result), "
                "verification=COALESCE(?,verification), errors=?, updated=? WHERE id=?",
                (status, result, verification, json.dumps(errs), now().isoformat(timespec="seconds"), tid))
    con.commit()
    audit("ttos", "task.update", {"id": tid, "status": status})


# ------------------------------------------------------------------ approvals & gate
def classify(tool: str):
    m = load_yaml("approval_matrix.yaml")
    for r in m["rules"]:
        if re.search(r["pattern"], tool, re.IGNORECASE):
            return r["level"], r["reason"]
    if tool.startswith("mcp__"):
        return m.get("default_for_unmatched_mcp", "L3"), "unclassified connector tool"
    return "L1", "local tool"


def authorised_l2(tool: str) -> bool:
    """L2 runs without a prompt only if a standing authorisation names this tool."""
    f = CFG / "standing_authorisations.yaml"
    if not f.exists():
        return False
    auth = yaml.safe_load(f.read_text()) or {}
    return any(re.fullmatch(a["tool"], tool) for a in auth.get("authorisations", []) if a.get("approved_by"))


def gate(tool: str) -> tuple[str, str, str]:
    """Return (decision, level, reason). decision in allow|ask|deny."""
    level, reason = classify(tool)
    if level == "L4":
        return "deny", level, f"prohibited: {reason}"
    if STOP.exists() and level in ("L2", "L3"):
        return "deny", level, "STOP ALL is active (run `ttos.py resume` after management clears it)"
    if level == "L3":
        return "ask", level, f"human approval required: {reason}"
    if level == "L2":
        return ("allow" if authorised_l2(tool) else "ask"), level, reason
    return "allow", level, reason


def approval_request(action, summary, level="L3", task_id=None, by="coo"):
    con = db()
    aid = next_id(con, "approvals", "A")
    con.execute("INSERT INTO approvals(id,task_id,action,level,summary,requested_by,status,created) "
                "VALUES(?,?,?,?,?,?,?,?)", (aid, task_id, action, level, summary, by, "pending",
                                            now().isoformat(timespec="seconds")))
    con.commit()
    audit(by, "approval.request", {"id": aid, "action": action})
    return aid


def approval_decide(aid, decision, by, note=None):
    if decision not in ("approved", "rejected"):
        raise SystemExit("decision must be approved|rejected")
    if by.lower() in ("claude", "coo", "agent", "ttos"):
        raise SystemExit("refused: approvals are recorded for a named human decision-maker, not an agent")
    con = db()
    row = con.execute("SELECT status FROM approvals WHERE id=?", (aid,)).fetchone()
    if not row:
        raise SystemExit(f"no approval {aid}")
    if row["status"] != "pending":
        raise SystemExit(f"refused: {aid} is already {row['status']} (a rejected approval cannot be overridden)")
    con.execute("UPDATE approvals SET status=?, decided_by=?, decided_at=?, note=? WHERE id=?",
                (decision, by, now().isoformat(timespec="seconds"), note, aid))
    con.commit()
    audit(by, "approval.decide", {"id": aid, "decision": decision})


# ------------------------------------------------------------------ snapshots / DIG manifest
def load_snapshot(path: Path):
    d = json.loads(Path(path).read_text())
    if "rows" in d:  # columnar
        d["records"] = [dict(zip(d["columns"], r)) for r in d["rows"]]
    elif "events" in d:
        d["records"] = d["events"]
    return d


def dig(source: str, path: Path):
    """Compare a fresh connector snapshot with the last manifest; return new/changed/removed ids."""
    ensure_dirs()
    snap = load_snapshot(path)
    recs = snap["records"]
    key = "updated" if source == "calendar" else "modified"
    cur = {str(r["id"]): str(r.get(key)) for r in recs}
    mf = DATA / f"manifest-{source}.json"
    old = json.loads(mf.read_text())["items"] if mf.exists() else {}
    new = sorted(k for k in cur if k not in old)
    changed = sorted(k for k in cur if k in old and old[k] != cur[k])
    # removal is only inferred inside the same date window, and reported, never acted on
    removed = sorted(k for k in old if k not in cur)
    mf.write_text(json.dumps({"source": source, "snapshot": str(path), "at": now().isoformat(timespec="seconds"),
                              "items": cur}, indent=0))
    (DATA / f"latest-{source}.json").write_text(Path(path).read_text())
    res = {"source": source, "total": len(cur), "new": new, "changed": changed, "not_in_latest": removed,
           "first_run": not old}
    audit("ttos", "dig", {k: (len(v) if isinstance(v, list) else v) for k, v in res.items()})
    return res


def latest(source):
    f = DATA / f"latest-{source}.json"
    return load_snapshot(f) if f.exists() else None


# ------------------------------------------------------------------ analysis: calendar readiness
STATUS_RX = [(r"^\W*(\(C\)|\[C\]|\[confirmed\])", "confirmed"), (r"\(C\)", "confirmed"),
             (r"^\W*(\(T\)|\[T\]|\[tentative\])", "tentative"), (r"^\W*\[P\]", "P (meaning unverified)")]


def parse_event(e):
    s = e["summary"]
    status = next((lab for rx, lab in STATUS_RX if re.search(rx, s, re.I)), "unmarked")
    job = re.search(r"\b(P?\d{7})\b", s)
    am = re.search(r"\bAM\s*[:\-]\s*([A-Za-z][A-Za-z ]+)", e.get("description", ""))
    trainer = re.search(r"Trainer\s*:\s*([^/\n]+)", e.get("description", ""))
    tail = s.rsplit(" - ", 1)[-1].strip() if " - " in s else ""
    start = dt.date.fromisoformat(e["start"][:10])
    flags = []
    if status != "confirmed":
        flags.append(f"status {status}")
    if re.search(r"\bor\b", tail, re.I):
        flags.append(f"trainer not decided ({tail})")
    if not (e.get("location") or "").strip():
        flags.append("no venue in calendar")
    if not am:
        flags.append("no AM noted")
    for email, resp in e.get("attendees", []):
        if resp == "declined":
            flags.append(f"{email} declined")
        elif resp == "needsAction" and not email.endswith("@thrivingtalents.com"):
            flags.append(f"external {email} has not responded")
        elif resp == "needsAction":
            flags.append(f"{email.split('@')[0]} has not responded")
    if not e.get("attendees"):
        flags.append("no people assigned")
    days = (start - today()).days
    severity = sum(3 if ("declined" in f or "trainer not decided" in f or f.startswith("status")) else 1 for f in flags)
    if days <= 3:
        severity *= 2
    return {"id": e["id"], "title": s.strip(), "start": str(start), "days_out": days, "status": status,
            "job": job.group(1) if job else None, "am": am.group(1).strip() if am else None,
            "trainer": trainer.group(1).strip() if trainer else (tail or None), "location": e.get("location") or "",
            "flags": flags, "risk": severity}


def readiness(horizon=14):
    snap = latest("calendar")
    if not snap:
        return None
    ev = [parse_event(e) for e in snap["records"]]
    ev = [e for e in ev if 0 <= e["days_out"] <= horizon]
    seen = {}
    for e in ev:  # same day + same title = probable double entry
        k = (e["start"], re.sub(r"\W+", " ", e["title"]).strip().lower())
        if k in seen:
            for x in (e, seen[k]):
                if "possible duplicate calendar entry" not in x["flags"]:
                    x["flags"].append("possible duplicate calendar entry"); x["risk"] += 1
        seen[k] = e
    return sorted(ev, key=lambda e: (e["start"], -e["risk"]))


# ------------------------------------------------------------------ analysis: pipeline
def pipeline(stale_days=14):
    snap = latest("deals")
    if not snap:
        return None
    t = today()
    rows = snap["records"]
    for r in rows:
        r["job"] = (re.search(r"\b(P?\d{7})\b", r["name"]) or [None, None])[1]
        r["age_days"] = (t - dt.date.fromisoformat(r["modified"])).days
    open_ = [r for r in rows if r["stage"] in OPEN_STAGES]
    flags = []
    for r in open_:
        f = []
        if not r["closing_date"]:
            f.append("no closing date")
        elif dt.date.fromisoformat(r["closing_date"]) < t:
            f.append(f"closing date passed ({r['closing_date']})")
        if r["amount"] in (None, 0):
            f.append("no amount")
        if r["age_days"] > stale_days:
            f.append(f"no CRM update for {r['age_days']} days")
        if r["stage"] == "Qualification" and r["age_days"] > 7:
            f.append("still in Qualification after a week")
        r["flags"] = f
        if f:
            flags.append(r)
    by_owner, by_stage = {}, {}
    for r in open_:
        a = r["amount"] or 0
        w = a * (r["probability"] or 0) / 100
        for d, k in ((by_owner, r["owner"]), (by_stage, r["stage"])):
            x = d.setdefault(k, {"n": 0, "value": 0.0, "weighted": 0.0})
            x["n"] += 1; x["value"] += a; x["weighted"] += w
    since = t - dt.timedelta(days=30)
    recent = [r for r in rows if dt.date.fromisoformat(r["modified"]) >= since]
    won = [r for r in recent if r["stage"] in WON_STAGES and r["created"] >= str(since)]
    lost = [r for r in recent if r["stage"] in LOST_STAGES]
    return {"note": snap.get("note", ""), "open": open_, "flagged": sorted(flags, key=lambda r: -(r["amount"] or 0)),
            "by_owner": by_owner, "by_stage": by_stage,
            "open_value": sum(r["amount"] or 0 for r in open_),
            "weighted": sum((r["amount"] or 0) * (r["probability"] or 0) / 100 for r in open_),
            "won_30d_created": len(won), "won_30d_value": sum(r["amount"] or 0 for r in won),
            "lost_30d_touched": len(lost), "lost_30d_value": sum(r["amount"] or 0 for r in lost),
            "top_open": sorted(open_, key=lambda r: -(r["amount"] or 0))[:8]}


def crosscheck():
    """Calendar job numbers vs CRM stage: things that need a human to reconcile."""
    cal, deals = readiness(45) or [], latest("deals")
    if not deals:
        return []
    by_job = {}
    for r in deals["records"]:
        j = re.search(r"\b(P?\d{7})\b", r["name"])
        if j:
            by_job.setdefault(j.group(1), []).append(r)
    out = []
    for e in cal:
        if not e["job"]:
            continue
        ds = by_job.get(e["job"])
        if not ds:
            out.append({"event": e["title"], "date": e["start"], "issue": "job no. not among the 100 most recently modified CRM deals (check CRM)"})
            continue
        for d in ds:
            if e["status"] == "confirmed" and d["stage"] not in WON_STAGES:
                out.append({"event": e["title"], "date": e["start"], "issue": f"calendar confirmed but CRM stage is '{d['stage']}' ({d['name']})"})
            if e["status"] != "confirmed" and d["stage"] in OPEN_STAGES | LOST_STAGES:
                out.append({"event": e["title"], "date": e["start"], "issue": f"calendar {e['status']}, CRM '{d['stage']}' {d['probability']}%: delivery date held for an unwon deal"})
        m_cal = re.search(r"(\d+(?:\.\d)?)\s*Days?", e["title"], re.I)
        m_crm = [re.search(r"(\d+(?:\.\d)?)\s*Days?", d["name"], re.I) for d in ds]
        if m_cal and any(m and m.group(1) != m_cal.group(1) for m in m_crm):
            out.append({"event": e["title"], "date": e["start"], "issue": "duration differs between calendar and CRM deal name"})
    return out


# ------------------------------------------------------------------ reports
def rm(x):
    return f"RM{x:,.0f}"


def report_readiness(horizon=14):
    ev = readiness(horizon)
    if ev is None:
        return "No calendar snapshot. Fetch the Training Days calendar into ops/private/inbox and run `ttos.py dig calendar <file>`."
    L = [f"# Programme readiness, next {horizon} days (as of {today()})", "",
         "Source: Training Days calendar (read-only). Flags are rule-based; a human confirms each.", ""]
    for e in ev:
        mark = "🔴" if e["risk"] >= 6 else ("🟠" if e["risk"] >= 3 else "🟢")
        L.append(f"- {mark} **{e['start']}** (in {e['days_out']}d) {e['title']}")
        if e["flags"]:
            L.append(f"  - {'; '.join(e['flags'])}")
    return "\n".join(L)


def report_pipeline():
    p = pipeline()
    if p is None:
        return "No CRM snapshot. Fetch Zoho Deals into ops/private/inbox and run `ttos.py dig deals <file>`."
    L = [f"# Sales pipeline review ({today()})", "", f"_{p['note']}_", "",
         f"- Open deals: **{len(p['open'])}**, value **{rm(p['open_value'])}**, probability-weighted **{rm(p['weighted'])}** (weights are the CRM's stage probabilities)",
         f"- Last 30 days: {p['won_30d_created']} deals created and won ({rm(p['won_30d_value'])}); {p['lost_30d_touched']} deals marked lost ({rm(p['lost_30d_value'])})", "",
         "## By owner", "| Owner | Open | Value | Weighted |", "|---|---:|---:|---:|"]
    for k, v in sorted(p["by_owner"].items(), key=lambda kv: -kv[1]["value"]):
        L.append(f"| {k} | {v['n']} | {rm(v['value'])} | {rm(v['weighted'])} |")
    L += ["", "## Biggest open opportunities"]
    for r in p["top_open"]:
        L.append(f"- {r['name']} · {r['stage']} · {rm(r['amount'] or 0)} · {r['owner']} · updated {r['age_days']}d ago")
    L += ["", "## Needs attention (CRM hygiene / follow-up)"]
    for r in p["flagged"]:
        L.append(f"- {r['name']} ({r['owner']}): {'; '.join(r['flags'])}")
    return "\n".join(L)


def report_brief():
    ev = readiness(7) or []
    p = pipeline()
    xc = crosscheck()
    con = db()
    pend = con.execute("SELECT COUNT(*) FROM approvals WHERE status='pending'").fetchone()[0]
    L = [f"# CEO brief · {today():%a %d %b %Y}", "",
         ("⛔ STOP ALL is active: automated actions are blocked." if STOP.exists() else "Automation state: normal (all scheduled workflows are proposals; none enabled)."), "",
         "## This week's programmes"]
    risky = [e for e in ev if e["risk"] >= 3]
    L.append(f"{len(ev)} programme(s) in the next 7 days; {len(risky)} need attention:")
    for e in sorted(risky, key=lambda e: -e["risk"])[:8]:
        L.append(f"- **{e['start']}** {e['title']}: {'; '.join(e['flags'][:3])}")
    if p:
        L += ["", "## Pipeline", f"- Open {len(p['open'])} deals, {rm(p['open_value'])} (weighted {rm(p['weighted'])}). Sample: 100 most recently updated deals.",
              f"- {sum(1 for r in p['open'] if not r['closing_date'])} of {len(p['open'])} open deals have no closing date, so forecasting by month is not possible yet."]
        for r in p["top_open"][:3]:
            L.append(f"- Big one: {r['name']} · {r['stage']} · {rm(r['amount'] or 0)}")
    if xc:
        L += ["", "## Calendar vs CRM (please reconcile)"] + [f"- {x['date']} {x['event']}: {x['issue']}" for x in xc[:8]]
    L += ["", "## Decisions needed", f"- Pending approvals in the system: {pend}", "- See ops/README.md › Open questions for management."]
    return "\n".join(L)


def save_report(name, text):
    ensure_dirs()
    f = REPORTS / f"{name}-{today()}.md"
    f.write_text(text + "\n")
    return f


# ------------------------------------------------------------------ dashboard (static HTML, zero tokens to view)
def dashboard():
    con = db()
    tasks = con.execute("SELECT status, COUNT(*) n FROM tasks GROUP BY status").fetchall()
    appr = con.execute("SELECT * FROM approvals WHERE status='pending' ORDER BY created").fetchall()
    runs = con.execute("SELECT * FROM runs ORDER BY id DESC LIMIT 10").fetchall()
    ev = readiness(14) or []
    p = pipeline()
    xc = crosscheck()
    wf = load_yaml("workflows.yaml")["workflows"]
    ok, n, msg = audit_verify()
    e = html.escape

    def card(label, value, note=""):
        return f'<div class="card"><div class="lbl">{e(label)}</div><div class="val">{e(str(value))}</div><div class="note">{e(note)}</div></div>'

    kpis = ""
    if p:
        kpis += card("Open pipeline", rm(p["open_value"]), f"{len(p['open'])} deals · verified from CRM sample")
        kpis += card("Weighted pipeline", rm(p["weighted"]), "CRM stage probabilities")
        kpis += card("Won (created & won, 30d)", rm(p["won_30d_value"]), f"{p['won_30d_created']} deals")
    kpis += card("Programmes next 14d", len(ev), f"{sum(1 for x in ev if x['risk'] >= 3)} flagged")
    kpis += card("Pending approvals", len(appr), "")
    kpis += card("Automation", "STOPPED" if STOP.exists() else "Normal", f"{sum(1 for w in wf if w.get('enabled'))} of {len(wf)} workflows enabled")
    rows_ev = "".join(f"<tr class='r{min(x['risk'] // 3, 2)}'><td>{e(x['start'])}</td><td>{e(x['title'])}</td><td>{e('; '.join(x['flags']) or 'ok')}</td></tr>" for x in ev)
    rows_pipe = "".join(f"<tr><td>{e(r['name'])}</td><td>{e(r['stage'])}</td><td class='n'>{rm(r['amount'] or 0)}</td><td>{e(r['owner'])}</td><td>{e('; '.join(r.get('flags', [])))}</td></tr>" for r in (p["top_open"] if p else []))
    rows_own = "".join(f"<tr><td>{e(k)}</td><td class='n'>{v['n']}</td><td class='n'>{rm(v['value'])}</td><td class='n'>{rm(v['weighted'])}</td></tr>" for k, v in sorted((p or {}).get("by_owner", {}).items(), key=lambda kv: -kv[1]["value"]))
    rows_xc = "".join(f"<tr><td>{e(x['date'])}</td><td>{e(x['event'])}</td><td>{e(x['issue'])}</td></tr>" for x in xc)
    rows_wf = "".join(f"<tr><td>{e(w['id'])}</td><td>{e(w['name'])}</td><td>{e(w.get('schedule', ''))}</td><td>{'on' if w.get('enabled') else 'off'}</td><td>{e(w.get('status', ''))}</td></tr>" for w in wf)
    rows_ap = "".join(f"<tr><td>{e(a['id'])}</td><td>{e(a['action'])}</td><td>{e(a['summary'])}</td></tr>" for a in appr) or "<tr><td colspan=3>None</td></tr>"
    rows_t = "".join(f"<tr><td>{e(t['status'])}</td><td class='n'>{t['n']}</td></tr>" for t in tasks) or "<tr><td colspan=2>No tasks</td></tr>"
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Thriving Talents Ops</title><style>
:root{{--bg:#f7f7f5;--fg:#1d1d1b;--mut:#6b6b66;--card:#fff;--line:#e3e2dc;--acc:#0b6e4f;--warn:#b45309;--bad:#b91c1c}}
@media (prefers-color-scheme:dark){{:root{{--bg:#141413;--fg:#ecebe6;--mut:#a3a29b;--card:#1f1f1d;--line:#33332f;--acc:#34d399;--warn:#f59e0b;--bad:#f87171}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif}}main{{max-width:1100px;margin:auto;padding:16px}}
h1{{font-size:22px;margin:8px 0}}h2{{font-size:16px;margin:28px 0 8px}}.sub{{color:var(--mut);font-size:13px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}}.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px}}
.lbl{{color:var(--mut);font-size:12px}}.val{{font-size:22px;font-weight:600;margin:2px 0}}.note{{color:var(--mut);font-size:12px}}
.tbl{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;background:var(--card);border:1px solid var(--line);border-radius:10px;font-size:13px}}
td,th{{padding:7px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}.n{{text-align:right;white-space:nowrap}}
tr.r2 td:first-child{{border-left:4px solid var(--bad)}}tr.r1 td:first-child{{border-left:4px solid var(--warn)}}tr.r0 td:first-child{{border-left:4px solid var(--acc)}}
</style></head><body><main>
<h1>Thriving Talents · Operations dashboard</h1>
<div class="sub">Generated {e(now().strftime('%d %b %Y %H:%M'))} MYT by ttos.py from read-only connector snapshots. Figures are measured from the data shown; nothing is estimated unless labelled. Audit log: {e(msg)}.</div>
<h2>Executive overview</h2><div class="grid">{kpis}</div>
<h2>Programmes, next 14 days</h2><div class="tbl"><table><tr><th>Date</th><th>Programme</th><th>Readiness flags</th></tr>{rows_ev}</table></div>
<h2>Calendar vs CRM to reconcile</h2><div class="tbl"><table><tr><th>Date</th><th>Event</th><th>Issue</th></tr>{rows_xc or '<tr><td colspan=3>None</td></tr>'}</table></div>
<h2>Pipeline by owner</h2><div class="tbl"><table><tr><th>Owner</th><th class=n>Open</th><th class=n>Value</th><th class=n>Weighted</th></tr>{rows_own}</table></div>
<h2>Largest open opportunities</h2><div class="tbl"><table><tr><th>Deal</th><th>Stage</th><th class=n>Amount</th><th>Owner</th><th>Flags</th></tr>{rows_pipe}</table></div>
<h2>AI workforce</h2><div class="grid"><div class="tbl"><table><tr><th>Task status</th><th class=n>#</th></tr>{rows_t}</table></div>
<div class="tbl"><table><tr><th>Approval</th><th>Action</th><th>Summary</th></tr>{rows_ap}</table></div></div>
<h2>Workflows</h2><div class="tbl"><table><tr><th>ID</th><th>Workflow</th><th>Schedule (proposed)</th><th>On</th><th>Status</th></tr>{rows_wf}</table></div>
<p class="sub">Not shown (no verified data source yet): revenue & cash flow (accounting system not connected), marketing performance (no analytics connector), token usage & API spend (not exposed to this system), time saved (no baseline).</p>
</main></body></html>"""
    ensure_dirs()
    out = DASH / "index.html"
    out.write_text(page)
    return out


# ------------------------------------------------------------------ status & workflows
def status_text():
    con = db()
    t = con.execute("SELECT status, COUNT(*) n FROM tasks GROUP BY status").fetchall()
    a = con.execute("SELECT COUNT(*) FROM approvals WHERE status='pending'").fetchone()[0]
    wf = load_yaml("workflows.yaml")["workflows"]
    ok, n, msg = audit_verify()
    L = [f"STOP ALL: {'ACTIVE' if STOP.exists() else 'off'}",
         "Tasks: " + (", ".join("%s=%s" % (r["status"], r["n"]) for r in t) or "none"),
         f"Pending approvals: {a}",
         f"Workflows enabled: {sum(1 for w in wf if w.get('enabled'))}/{len(wf)}",
         f"Audit log: {msg}"]
    for s in ("calendar", "deals"):
        mf = DATA / f"manifest-{s}.json"
        L.append(f"Snapshot {s}: {json.loads(mf.read_text())['at'] if mf.exists() else 'none'}")
    return "\n".join(L)


def run_workflow(wid):
    if STOP.exists():
        audit("ttos", "workflow.run", {"id": wid}, "blocked_by_stop")
        raise SystemExit("STOP ALL is active; workflow not run")
    con = db()
    started = now().isoformat(timespec="seconds")
    fn = {"WF-001": ("brief", report_brief), "WF-002": ("pipeline", report_pipeline),
          "WF-003": ("readiness", report_readiness)}.get(wid)
    if not fn:
        raise SystemExit(f"{wid} has no scripted runner yet")
    try:
        out = save_report(fn[0], fn[1]())
        st = "ok"
    except Exception as ex:  # record failures, never hide them
        out, st = None, f"failed: {ex}"
    con.execute("INSERT INTO runs(workflow,started,finished,status,output) VALUES(?,?,?,?,?)",
                (wid, started, now().isoformat(timespec="seconds"), st, str(out)))
    con.commit()
    audit("ttos", "workflow.run", {"id": wid, "output": str(out)}, st)
    return out, st


# ------------------------------------------------------------------ SOP registry
def sops():
    return yaml.safe_load((OPS / "sops" / "registry.yaml").read_text())["sops"]


# ------------------------------------------------------------------ CLI
def main(argv=None):
    ap = argparse.ArgumentParser(prog="ttos", description=__doc__.split("\n")[0])
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("status")
    sp.add_parser("stop"); r = sp.add_parser("resume"); r.add_argument("--by", required=True)
    g = sp.add_parser("gate"); g.add_argument("tool")
    t = sp.add_parser("task"); ts = t.add_subparsers(dest="sub", required=True)
    a = ts.add_parser("add"); [a.add_argument(x) for x in ("department", "agent", "description")]
    for x in ("--priority", "--sop", "--due", "--deliverable", "--objective", "--idem"):
        a.add_argument(x)
    u = ts.add_parser("update"); u.add_argument("id")
    for x in ("--status", "--result", "--verification", "--error"):
        u.add_argument(x)
    ts.add_parser("list")
    p = sp.add_parser("approval"); ps = p.add_subparsers(dest="sub", required=True)
    q = ps.add_parser("request"); q.add_argument("action"); q.add_argument("summary"); q.add_argument("--task")
    d = ps.add_parser("decide"); d.add_argument("id"); d.add_argument("decision"); d.add_argument("--by", required=True); d.add_argument("--note")
    ps.add_parser("list")
    dg = sp.add_parser("dig"); dg.add_argument("source", choices=["calendar", "deals"]); dg.add_argument("file")
    rp = sp.add_parser("report"); rp.add_argument("kind", choices=["brief", "pipeline", "readiness", "crosscheck"]); rp.add_argument("--save", action="store_true")
    w = sp.add_parser("run"); w.add_argument("workflow")
    sp.add_parser("workflows"); sp.add_parser("sops"); sp.add_parser("dashboard"); sp.add_parser("audit-verify")
    args = ap.parse_args(argv)

    if args.cmd == "status":
        print(status_text())
    elif args.cmd == "stop":
        ensure_dirs(); STOP.write_text(now().isoformat()); audit("owner", "stop_all")
        wf = load_yaml("workflows.yaml")["workflows"]
        on = [w["id"] for w in wf if w.get("enabled")]
        print("STOP ALL active: L2/L3 connector actions are now denied by the gate hook.")
        print("Also delete or pause any Claude Code scheduled tasks for: " + (", ".join(on) if on else "none enabled"))
    elif args.cmd == "resume":
        STOP.unlink(missing_ok=True); audit(args.by, "resume"); print("STOP ALL cleared by", args.by)
    elif args.cmd == "gate":
        print(json.dumps(dict(zip(("decision", "level", "reason"), gate(args.tool)))))
    elif args.cmd == "task":
        if args.sub == "add":
            tid, created = task_add(args.department, args.agent, args.description, args.priority or "Normal",
                                    args.sop, args.due, args.deliverable, args.objective, idem_key=args.idem)
            print(tid, "created" if created else "already exists (idempotent)")
        elif args.sub == "update":
            task_update(args.id, args.status, args.result, args.verification, args.error); print("ok")
        else:
            for r in db().execute("SELECT id,status,priority,department,description,due FROM tasks ORDER BY created"):
                print(" | ".join(str(x or "") for x in r))
    elif args.cmd == "approval":
        if args.sub == "request":
            print(approval_request(args.action, args.summary, task_id=args.task))
        elif args.sub == "decide":
            approval_decide(args.id, args.decision, args.by, args.note); print("recorded")
        else:
            for r in db().execute("SELECT id,status,action,summary,decided_by FROM approvals ORDER BY created"):
                print(" | ".join(str(x or "") for x in r))
    elif args.cmd == "dig":
        print(json.dumps(dig(args.source, Path(args.file)), indent=1))
    elif args.cmd == "report":
        txt = (json.dumps(crosscheck(), indent=1) if args.kind == "crosscheck" else
               {"brief": report_brief, "pipeline": report_pipeline, "readiness": report_readiness}[args.kind]())
        print(txt)
        if args.save:
            print("saved:", save_report(args.kind, txt))
    elif args.cmd == "run":
        out, st = run_workflow(args.workflow); print(st, out)
    elif args.cmd == "workflows":
        for w in load_yaml("workflows.yaml")["workflows"]:
            print(f"{w['id']} | {'on ' if w.get('enabled') else 'off'} | {w.get('status')} | {w['name']} | {w.get('schedule')}")
    elif args.cmd == "sops":
        for s in sops():
            print(f"{s['id']} | {s['status']} | {s['department']} | {s['name']}")
    elif args.cmd == "dashboard":
        print(dashboard())
    elif args.cmd == "audit-verify":
        ok, n, msg = audit_verify(); print(msg); sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
