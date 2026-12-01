#!/usr/bin/env python3
"""Thriving Talents content engine.

The episode database is db/episodes.csv (one row per episode). Every command
reads and writes that file, so the tracker stays the single source of truth.

  python3 tools/tt.py init                      seed Season 1 (120 episodes) from seed/season1.json
  python3 tools/tt.py next [--series TB]        show the next planned episode (all series or one)
  python3 tools/tt.py calendar --start 2026-12-07 [--days 30] [--write-dates] [--skip 2026-12-25,...]
                                                build calendar/<start>.csv (weekday slots, 80/15/5 mix)
  python3 tools/tt.py package TT-TB-S01E01      create episodes/<id>/ with script, plan and social templates
  python3 tools/tt.py duration TT-TB-S01E01     estimate the spoken length of an episode script
  python3 tools/tt.py heygen TT-TB-S01E01       write episodes/<id>/heygen-request.json from the script
  python3 tools/tt.py set TT-TB-S01E01 status=scripted heygen_video_id=...
  python3 tools/tt.py dupes [--threshold 0.72]  flag titles/hooks that repeat a topic
  python3 tools/tt.py report                    production and performance summary -> reports/latest.md
"""
import argparse
import csv
import datetime as dt
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "db" / "episodes.csv"
SEED = ROOT / "seed" / "season1.json"
TWIN = ROOT / "config" / "twin.json"
EPISODES = ROOT / "episodes"

WPM = 185  # measured: 122 words = 38.8 s on the Adrian voice; 30-60 s scripts = about 95-185 words

FIELDS = [
    "episode_id", "series_code", "series", "season", "episode", "title", "content_type",
    "target_audience", "learning_objective", "key_takeaway", "hook", "style", "verify_required",
    "status", "planned_date", "script_path", "word_count", "est_seconds", "research_sources",
    "video_assets", "heygen_video_id", "export_path", "published_urls",
    "views", "avg_watch_s", "likes", "comments", "shares", "saves",
    "enquiries", "qualified_enquiries", "follow_ups", "notes",
]
STATUSES = ["planned", "researched", "scripted", "approved_script", "generated", "qc_passed",
            "packaged", "approved_publish", "published", "archived"]
SERIES_ORDER = ["TB", "WS", "KS", "LL", "HR", "DB"]


def load():
    if not DB.exists():
        sys.exit("No database yet. Run: python3 tools/tt.py init")
    with DB.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save(rows):
    DB.parent.mkdir(parents=True, exist_ok=True)
    with DB.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})


def find(rows, eid):
    for r in rows:
        if r["episode_id"] == eid:
            return r
    sys.exit(f"Unknown episode {eid}")


def cmd_init(a):
    if DB.exists() and not a.force:
        sys.exit("db/episodes.csv already exists (use --force to overwrite).")
    seed = json.loads(SEED.read_text(encoding="utf-8"))
    rows = []
    for p in seed["pillars"]:
        for i, (title, hook, obj, take) in enumerate(p["episodes"], 1):
            rows.append({
                "episode_id": f"TT-{p['code']}-S01E{i:02d}", "series_code": p["code"],
                "series": p["series"], "season": 1, "episode": i, "title": title,
                "content_type": "educational", "target_audience": p["audience"],
                "learning_objective": obj, "key_takeaway": take, "hook": hook,
                "style": p["styles"][1] if i % 4 == 0 else p["styles"][0],
                "verify_required": "yes" if p.get("verify_required") else "no",
                "status": "planned",
            })
    save(rows)
    print(f"Seeded {len(rows)} episodes into {DB.relative_to(ROOT)}")


def cmd_next(a):
    rows = load()
    for r in rows:
        if r["status"] == "planned" and (not a.series or r["series_code"] == a.series):
            print(f"{r['episode_id']}  {r['title']}\n  hook: {r['hook']}\n  style: {r['style']}")
            return
    print("No planned episodes left. Run PLAN NEXT SEASON.")


def cmd_calendar(a):
    """Weekday posting. Rotation keeps every series visible each week; every 7th slot is a
    story/BTS slot and the last slot of the period is a soft-promo slot, giving roughly
    80% educational, 15% story, 5% promotion. Story slots need Adrian's real material."""
    rows = load()
    start = dt.date.fromisoformat(a.start)
    queue = {c: [r for r in rows if r["series_code"] == c and r["status"] in ("planned", "researched", "scripted", "approved_script")]
             for c in SERIES_ORDER}
    rotation = ["DB", "TB", "LL", "HR", "WS", "DB", "KS", "LL", "TB", "DB", "HR", "WS"]
    slots, day, n = [], start, 0
    while day < start + dt.timedelta(days=a.days):
        if day.weekday() < 5 and day.isoformat() not in a.skip.split(","):
            slots.append(day)
        day += dt.timedelta(days=1)
    out = []
    for i, d in enumerate(slots):
        if i == len(slots) - 1:
            out.append([d.isoformat(), d.strftime("%a"), "PROMO", "", "Soft promotion: how Thriving Talents scopes a programme (needs Adrian's approval of claims)", "promo"])
            continue
        if (i + 1) % 7 == 0:
            out.append([d.isoformat(), d.strftime("%a"), "STORY", "", "Story / behind-the-scenes slot - needs Adrian's real story or footage (never invented)", "story"])
            continue
        code = rotation[n % len(rotation)]
        n += 1
        ep = queue[code].pop(0) if queue[code] else None
        if ep:
            out.append([d.isoformat(), d.strftime("%a"), code, ep["episode_id"], ep["title"], "educational"])
            if a.write_dates:
                ep["planned_date"] = d.isoformat()
    path = ROOT / "calendar" / f"{start.isoformat()}.csv"
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "day", "series", "episode_id", "title", "content_type"])
        w.writerows(out)
    if a.write_dates:
        save(rows)
    mix = {t: sum(1 for o in out if o[5] == t) for t in ("educational", "story", "promo")}
    total = len(out)
    print(f"{path.relative_to(ROOT)}: {total} posts | " + ", ".join(f"{k} {v} ({v*100//total}%)" for k, v in mix.items()))


SCRIPT_TMPL = """# {episode_id} - {title}

Series: {series} | Style {style} | Audience: {target_audience}
Learning objective: {learning_objective}
Key takeaway: {key_takeaway}
Verify facts before publishing: {verify_required}

## Hook options
1. {hook}
2.
3.
Chosen: 1 - (why)

## Spoken script
<!-- Only the words Adrian says go between the SPOKEN markers. No stage directions here. -->
<!-- SPOKEN -->

<!-- /SPOKEN -->

## Delivery notes (not spoken)
-

## Research sources
-
"""


def cmd_package(a):
    rows = load()
    r = find(rows, a.episode_id)
    d = EPISODES / a.episode_id
    d.mkdir(parents=True, exist_ok=True)
    script = d / "script.md"
    if not script.exists():
        script.write_text(SCRIPT_TMPL.format(**r), encoding="utf-8")
    r["script_path"] = str(script.relative_to(ROOT))
    save(rows)
    print(f"Ready: {d.relative_to(ROOT)}/script.md")


def spoken_text(eid):
    path = EPISODES / eid / "script.md"
    if not path.exists():
        sys.exit(f"No script at {path.relative_to(ROOT)} (run package first)")
    m = re.search(r"<!-- SPOKEN -->(.*?)<!-- /SPOKEN -->", path.read_text(encoding="utf-8"), re.S)
    if not m or not m.group(1).strip():
        sys.exit("Spoken script block is empty.")
    lines = [ln.strip() for ln in m.group(1).strip().splitlines()]
    return "\n".join(ln for ln in lines if ln)


def estimate(text):
    words = len(re.findall(r"[A-Za-z0-9'%-]+", text))
    pauses = text.count("...") * 0.4 + len(re.findall(r"\n", text)) * 0.3
    return words, round(words / WPM * 60 + pauses, 1)


def cmd_duration(a):
    rows = load()
    r = find(rows, a.episode_id)
    words, secs = estimate(spoken_text(a.episode_id))
    r["word_count"], r["est_seconds"] = words, secs
    save(rows)
    flag = "OK" if 30 <= secs <= 60 else "OUTSIDE 30-60 s"
    print(f"{a.episode_id}: {words} words, about {secs} s ({flag})")


def cmd_heygen(a):
    rows = load()
    r = find(rows, a.episode_id)
    twin = json.loads(TWIN.read_text(encoding="utf-8"))
    text = spoken_text(a.episode_id)
    engine = twin["engine"]["quality" if a.quality else "default"]
    payload = {
        "title": f"{a.episode_id}_{re.sub(r'[^A-Za-z0-9]+', '-', r['title']).strip('-')[:40]}_v{a.version:02d}",
        "avatarId": twin["looks_by_style"].get(r["style"], twin["host_look"])["id"],
        "voiceId": twin["voice"]["id"],
        "script": " ".join(text.splitlines()),
        "aspectRatio": twin["output"]["aspect_ratio"],
        "resolution": twin["output"]["resolution"],
        "engine": {k: v for k, v in engine.items() if k in ("type", "reference_look_id")},
        "motionPrompt": twin["motion"]["base_prompt"] + " " + twin["motion"]["per_style"].get(r["style"], ""),
        "voiceSettings": {"engine_settings": twin["voice"]["engine_settings"], "speed": a.speed},
        "caption": {"file_format": "srt"},
    }
    out = EPISODES / a.episode_id / "heygen-request.json"
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    words, secs = estimate(text)
    print(f"Wrote {out.relative_to(ROOT)} ({words} words, about {secs} s, engine {engine['type']})")


def cmd_set(a):
    rows = load()
    r = find(rows, a.episode_id)
    for kv in a.pairs:
        k, _, v = kv.partition("=")
        if k not in FIELDS:
            sys.exit(f"Unknown field {k}")
        if k == "status" and v not in STATUSES:
            sys.exit(f"Status must be one of: {', '.join(STATUSES)}")
        r[k] = v
    save(rows)
    print(f"Updated {a.episode_id}")


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower())


def cmd_dupes(a):
    rows = load()
    hits = []
    for i, x in enumerate(rows):
        for y in rows[i + 1:]:
            s = max(difflib.SequenceMatcher(None, norm(x["title"]), norm(y["title"])).ratio(),
                    difflib.SequenceMatcher(None, norm(x["key_takeaway"]), norm(y["key_takeaway"])).ratio())
            if s >= a.threshold:
                hits.append((s, x["episode_id"], x["title"], y["episode_id"], y["title"]))
    for s, a1, t1, a2, t2 in sorted(hits, reverse=True):
        print(f"{s:.2f}  {a1} '{t1}'  <>  {a2} '{t2}'")
    print(f"{len(hits)} possible overlaps at threshold {a.threshold}")


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def cmd_report(a):
    rows = load()
    lines = [f"# Thriving Talents content report ({dt.date.today().isoformat()})", "",
             "| Series | Planned | In production | Published | Views | Qualified enquiries |",
             "|---|---|---|---|---|---|"]
    for code in SERIES_ORDER:
        rs = [r for r in rows if r["series_code"] == code]
        if not rs:
            continue
        prod = sum(1 for r in rs if r["status"] not in ("planned", "published", "archived"))
        pub = [r for r in rs if r["status"] == "published"]
        lines.append(f"| {rs[0]['series']} | {sum(r['status']=='planned' for r in rs)} | {prod} | {len(pub)} | "
                     f"{int(sum(num(r['views']) for r in pub))} | {int(sum(num(r['qualified_enquiries']) for r in pub))} |")
    pub = [r for r in rows if r["status"] == "published" and num(r["views"]) > 0]
    if pub:
        lines += ["", "## Top episodes by qualified enquiries, then views"]
        for r in sorted(pub, key=lambda r: (num(r["qualified_enquiries"]), num(r["views"])), reverse=True)[:5]:
            lines.append(f"- {r['episode_id']} {r['title']}: {int(num(r['views']))} views, "
                         f"{int(num(r['qualified_enquiries']))} qualified enquiries, avg watch {r['avg_watch_s'] or '-'} s")
    else:
        lines += ["", "No published episodes with analytics yet."]
    out = ROOT / "reports" / "latest.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("init"); x.add_argument("--force", action="store_true"); x.set_defaults(f=cmd_init)
    x = s.add_parser("next"); x.add_argument("--series"); x.set_defaults(f=cmd_next)
    x = s.add_parser("calendar"); x.add_argument("--start", required=True); x.add_argument("--days", type=int, default=30)
    x.add_argument("--write-dates", action="store_true")
    x.add_argument("--skip", default="2026-12-25,2027-01-01", help="comma-separated dates to skip (public holidays)")
    x.set_defaults(f=cmd_calendar)
    x = s.add_parser("package"); x.add_argument("episode_id"); x.set_defaults(f=cmd_package)
    x = s.add_parser("duration"); x.add_argument("episode_id"); x.set_defaults(f=cmd_duration)
    x = s.add_parser("heygen"); x.add_argument("episode_id"); x.add_argument("--quality", action="store_true")
    x.add_argument("--version", type=int, default=1); x.add_argument("--speed", type=float, default=1.0); x.set_defaults(f=cmd_heygen)
    x = s.add_parser("set"); x.add_argument("episode_id"); x.add_argument("pairs", nargs="+"); x.set_defaults(f=cmd_set)
    x = s.add_parser("dupes"); x.add_argument("--threshold", type=float, default=0.72); x.set_defaults(f=cmd_dupes)
    x = s.add_parser("report"); x.set_defaults(f=cmd_report)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
