#!/usr/bin/env python3
"""BLURDAD tracker tool. Local only: no network, no publishing.

  python3 BLURDAD/06_AUTOMATION/blurdad.py registry   # rebuild episode_registry.json from season_tracker.csv
  python3 BLURDAD/06_AUTOMATION/blurdad.py validate   # check tracker, cast registry, S01E01 package
  python3 BLURDAD/06_AUTOMATION/blurdad.py status     # what's next
"""
import csv, json, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S1 = ROOT / "02_SEASONS" / "Season_01"
STATES = ["IDEA", "RESEARCH", "SCRIPT DRAFT", "SCRIPT APPROVED", "STORYBOARD APPROVED", "ASSETS READY",
          "VIDEO DRAFT", "REVIEW", "APPROVED", "READY TO PUBLISH", "PUBLISHED", "ANALYTICS REVIEW", "BLOCKED"]


def tracker():
    with open(S1 / "season_tracker.csv", newline="") as f:
        return list(csv.DictReader(f))


def build_registry():
    reg_path = S1 / "episode_registry.json"
    old = {e["episode_id"]: e for e in json.loads(reg_path.read_text())["episodes"]} if reg_path.exists() else {}
    eps = []
    for r in tracker():
        e = old.get(r["episode_id"], {
            "script_version": None, "reference_ids": [], "asset_ids": [], "source_urls": [], "rights": [],
            "qa": None, "approvals": [], "platform_ids": {}, "timestamps": {}})
        e.update({k: r[k] for k in ("episode_id", "title", "topic", "age_phase", "status")})
        e["blockers"] = [b.strip() for b in r["blockers"].split(";") if b.strip()]
        e["timestamps"].setdefault("created", str(date.today()))
        eps.append(e)
    reg_path.write_text(json.dumps({"season": 1, "name": "THE BABY HAS ARRIVED", "episodes": eps}, indent=2) + "\n")
    print(f"wrote {reg_path.relative_to(ROOT.parent)} ({len(eps)} episodes)")


def validate():
    errs = []
    rows = tracker()
    if len(rows) != 20:
        errs.append(f"season 1 has {len(rows)} episodes, need exactly 20")
    ids = [r["episode_id"] for r in rows]
    if ids != [f"S01E{i:02d}" for i in range(1, 21)]:
        errs.append("episode ids are not S01E01..S01E20 in order")
    if len({r["title"].lower() for r in rows}) != len(rows):
        errs.append("duplicate titles")
    for r in rows:
        if r["status"] not in STATES:
            errs.append(f"{r['episode_id']}: unknown status {r['status']!r}")
    cast = json.loads((ROOT / "01_CHARACTERS" / "character_registry.json").read_text())
    for c in cast["characters"]:
        if "APPROVED" not in c["approval_status"] and c["approved_reference"]:
            errs.append(f"{c['id']}: has a reference but is not approved")
    ep = S1 / "Episode_01"
    for name in ["research.md", "BD_S01E01_Script_v01.md", "storyboard.csv", "visual_prompts.md",
                 "captions.srt", "metadata.json", "qa.json"]:
        if not (ep / name).exists():
            errs.append(f"S01E01 missing {name}")
    srt = (ep / "captions.srt").read_text() if (ep / "captions.srt").exists() else ""
    last = 0.0
    for a, b in re.findall(r"(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)", srt):
        t = lambda s: int(s[:2]) * 3600 + int(s[3:5]) * 60 + int(s[6:8]) + int(s[9:]) / 1000
        if t(a) < last or t(b) <= t(a):
            errs.append(f"captions overlap or run backwards at {a}")
        last = t(b)
    if (ep / "storyboard.csv").exists():
        with open(ep / "storyboard.csv", newline="") as f:
            sb = list(csv.DictReader(f))
        end = 0.0
        for s in sb:
            if abs(float(s["start"]) - end) > 0.01:
                errs.append(f"storyboard gap/overlap before {s['scene_id']}")
            end = float(s["end"])
        if not 55 <= end <= 65:
            errs.append(f"storyboard runtime {end}s outside 55-65s target")
    print("\n".join(errs) if errs else "OK: tracker, cast registry and S01E01 package pass structural checks")
    return 1 if errs else 0


def status():
    for r in tracker():
        if r["status"] != "IDEA":
            print(f"{r['episode_id']} {r['title']}: {r['status']} | blockers: {r['blockers'] or 'none'}")
    print(f"{sum(r['status'] == 'IDEA' for r in tracker())} episodes at IDEA")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    sys.exit({"registry": build_registry, "validate": validate, "status": status}[cmd]() or 0)
