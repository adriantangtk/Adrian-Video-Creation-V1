"""v003: Winnie Lim trainer reel, landscape 16:9 for YouTube/WhatsApp, 120 BPM original score.
Changes from v002 (owner feedback 21 Dec 2026): her speech was clipped at some edit points -> every spoken shot now
starts and ends on the quietest point next to its first/last word (word timings from whisper medium + audio energy), and
outgoing transitions are taken out of the shot so they never run into her next word; b-roll/graphics absorb the slack so
every section stays bar-aligned. Adds Shell (TSOKL Away Day, 18 Dec 2026), her most recent room (footage from the Shell project).
Spoken captions: machine transcripts, verify before publishing."""
import json, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, "/home/user/Adrian-Video-Creation-V1/clients/kpj-healthcare/projects/care-in-action-2026-11-27/work")
import make_storyboards_v2 as base

B = 60 / 120
BAR = 4 * B
base.B = B
from make_storyboards_v2 import shot, tr, ov, sfx, finish, WHIP, SOFT

base.DUR.clear()
base.DUR.update({p.name: json.load(open(p / "index.json"))["probe"].get("duration", 0) for p in (ROOT / "index").iterdir() if (p / "index.json").exists()})
DUR = base.DUR
MEDIA = {k: v["local"] for k, v in json.load(open(ROOT / "manifest.json"))["media"].items() if v.get("local")}
BRAND = {"accent": "#FF9F43", "text": "#FFFFFF", "box": "#0F1622", "font": "Inter"}
GF = {"title": "m9c0896cd", "rooms": "m5c84be35", "pillars": "m13afc577", "end": "m0b199db3",
      "grid_energy": "med16e077", "grid_rooms": "mad668429", "grid_finale": "m83557ef6"}
SHELL = {"countdown": "m5b9cbf94", "talk": "ma920f9da", "fifa": "m857ba047", "relay": "m11c90001", "chant": "md1a056d8"}
IMPACT = sfx("impact-bass-2", 0.0, -7)
SECS, leaks = [], []


def quiet(mid, a, b):
    """time (s, source clock) of the quietest 40 ms window in [a, b]"""
    a, b = max(0.0, a), min(DUR[mid] - 0.06, b)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(ROOT / MEDIA[mid]),
                          "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32)
    if len(x) < 1280:
        return (a + b) / 2
    win, hop = 640, 160
    e = [float(np.sqrt(np.mean(x[i:i + win] ** 2))) for i in range(0, len(x) - win, hop)]
    return a + (int(np.argmin(e)) * hop + win / 2) / 16000


def talk(mid, first, last, rows, gain=4, blur=True, pre=0.35, post=0.4, **k):
    """spoken shot from the word starting at `first` to the word ending at `last` (source seconds), cut in the quiet around them"""
    tin = round(max(0.0, quiet(mid, first - pre, first - 0.03)) if first > 0.08 else 0.0, 3)
    tout = round(quiet(mid, last + 0.03, last + post), 3)
    caps = [{"text": t, "start": round(max(0.0, a - tin), 2), "end": round(min(b, tout) - tin, 2)} for t, a, b in rows]
    if blur:
        k["fit"] = "blur"
    s = shot(mid, tin, 1, audio_gain_db=gain, speech=True, voice_fx=True, captions=caps, **k)
    s["out"] = tout
    return s


def gfx(key, beats, **k):
    return shot(GF[key], 0, beats, gfx=True, **k)


def grid(key, beats, **k):
    return shot(GF[key], 0.1, beats, zoom=1.0, zoom_to=1.03, **k)


def tall(mid, tin, beats, **k):
    return shot(mid, tin, beats, fit="blur", **k)


def label(text, start=0.3, dur=2.6):
    return ov(text, "lower", start, dur, anim="slide", pos=[106, 150])


def pillar(n, word):
    return ov(f"{n} · {word}", "kinetic", 0.1, 2.2, highlight=[word], anim="pop", pos=[960, 300])


def section(kind, name, shots, absorb):
    """absorb: index (or list) of non-speech shots in this section that stretch/shrink to keep the section on whole bars"""
    SECS.append({"type": kind, "name": name, "shots": shots, "absorb": absorb if isinstance(absorb, list) else [absorb]})


def slot(s):
    return (s["out"] - s["in"]) / s.get("speed", 1.0) if "in" in s else s["dur"]


def stretch(s, d):
    if "in" in s:
        s["out"] = round(s["out"] + d * s.get("speed", 1.0), 3)
        assert s["out"] <= DUR[s["clip"]] - 0.05, f"{s['clip']} absorber past clip end"
    else:
        s["dur"] = round(s["dur"] + d, 3)


def t_at(i):
    return sum(x["bars"] for x in SECS[:i]) * BAR


# 1. COLD OPEN
section("drop", "cold-open", [
    talk("m6134337e", 9.06, 12.22, [("3…", 9.06, 9.9), ("2…", 10.13, 10.88), ("1…", 10.88, 11.61), ("Let's go!", 11.61, 12.22)], gain=5,
         post=0.25, purpose="hook: Winnie counts the room in (SLB)", sfx=[IMPACT]),
    grid("grid_energy", 4, **tr("flash", 0.12), sfx=[IMPACT], overlay=[ov("ENERGY.", "hook", 0.05, 1.9, highlight=["ENERGY."])]),
    shot("m8455fc32", 36.0, 4, **tr("whip", 0.15), sfx=WHIP, overlay=[ov("INSIGHT.", "hook", 0.05, 1.9, highlight=["INSIGHT."])]),
    shot("m42011cfd", 6.0, 4, **tr("whip", 0.15), sfx=WHIP, overlay=[ov("HEART.", "hook", 0.05, 1.9, highlight=["HEART."])]),
    shot("m58b7920f", 20.0, 4, **tr("flash", 0.12), sfx=[sfx("riser", 0.0, -14, 1.9)], purpose="SLB stage"),
], absorb=4)
# 2. TITLE
section("sting", "title", [gfx("title", 8, **tr("flash", 0.15), sfx=[IMPACT])], absorb=0)
# 3. HER INTRO + MESSAGE + THE ROOMS
section("intro", "intro", [
    talk("mbf2b391d", 5.14, 11.5, [("Before we start,", 5.14, 6.14), ("I'll just take one minute to introduce a bit", 6.14, 9.0),
                                    ("on what we do and also about myself.", 9.0, 11.5)], post=0.2,
         **tr("whip", 0.2), sfx=WHIP, purpose="Winnie opens the session (Blueprint)",
         overlay=[label("Winnie Lim · Facilitator, Thriving Talents", 0.4, 3.2)]),
    talk("m07ae48f3", 0.0, 9.95, [("We all come from a different background,", 0.0, 2.24), ("different races, different region,", 2.24, 5.34),
                                   ("different channel.", 5.34, 7.0), ("Yes, but we have the same goals.", 7.0, 10.0)],
         pre=0.1, post=0.3, **tr("dissolve", 0.3), sfx=SOFT, purpose="Winnie: same goals", overlay=[label("Dutch Lady · Sales team · 2023")]),
    gfx("rooms", 12, **tr("slide", 0.3), sfx=SOFT + [sfx("pop", 2.5 * B), sfx("pop-2", 4.1 * B), sfx("pop-3", 5.7 * B), sfx("pop-4", 7.3 * B), sfx("pop-4", 8.9 * B, -12)]),
    grid("grid_rooms", 8, **tr("flash", 0.12), sfx=[sfx("impact-bass-2", 0.0, -10)],
         overlay=[ov("EVERY ROOM.\\NONE FACILITATOR.", "kinetic", 0.2, 3.4, highlight=["ONE FACILITATOR."])]),
], absorb=[2, 3])
# 4. 01 ENERGY
section("drop", "energy", [
    tall("m43de861d", 14.1, 12, audio_gain_db=-6, **tr("flash", 0.12), sfx=[IMPACT], music_cue="drop", purpose="SLB energiser: walk and clap",
         overlay=[pillar("01", "ENERGY"), label("SLB · Tax Team Building · 2025", 2.6, 2.6)]),
    talk("m0c521e8a", 0.04, 10.0, [("How is the tea break?", 0.04, 1.99), ("Good or no good?", 1.99, 4.0), ("Okay lah!", 4.04, 6.51),
                                    ("That's a very Malaysian way to answer.", 6.51, 10.0)], gain=6, pre=0.04, post=0.3, **tr("whip", 0.2), sfx=WHIP,
         purpose="Winnie: Malaysian humour (Blueprint)", overlay=[label("Blueprint · Business simulation · 2025", 0.3, 2.4)]),
], absorb=0)
# 5. 02 INSIGHT
section("break", "insight", [
    talk("m8455fc32", 13.39, 18.99, [("They are the leader,", 13.39, 15.23), ("they are the go-getter,", 15.23, 17.21),
                                      ("they must make things happen.", 17.21, 18.99)], blur=False, post=0.25, **tr("flash", 0.12),
         sfx=[sfx("impact-bass-2", 0.0, -9)], purpose="Winnie: 3 types of people (Blueprint)", overlay=[pillar("02", "INSIGHT")]),
    tall("m72c6caa0", 1.0, 4, **tr("whip", 0.15), sfx=WHIP, purpose="blindfold card game"),
    talk("m2a90866e", 3.42, 9.38, [("Don't tell them you cannot do it.", 3.42, 4.87), ("Or don't promise them you can do it.", 5.02, 9.38)],
         post=0.3, **tr("whip", 0.15), sfx=WHIP, purpose="Winnie: managing up (SLB)", overlay=[label("SLB · Tax Team Building · 2025")]),
    talk("m2a90866e", 13.44, 21.28, [("So if let's say you need to tell them you cannot do it,", 13.44, 15.28),
                                      ("make sure you give them plan B, contingency plan.", 15.42, 17.68),
                                      ("Tell them what works. They care what works.", 17.68, 21.28)], pre=0.25, **tr("flash", 0.1), purpose="Winnie: plan B"),
    shot("m58b7920f", 30.0, 4, **tr("whip", 0.15), sfx=WHIP, purpose="SLB team presents"),
], absorb=[1, 4])
# 6. 03 HEART
section("build", "heart", [
    talk("m21eab119", 4.11, 9.6, [("Just participate as many as you can", 4.11, 5.9), ("because you're going to have a different experience.", 6.03, 9.6)],
         gain=16, post=0.35, **tr("flash", 0.12), sfx=[sfx("impact-bass-2", 0.0, -10)], purpose="Winnie: participate (Cagamas)",
         overlay=[pillar("03", "HEART")]),
    tall("ma3225fe8", 18.0, 4, **tr("whip", 0.15), sfx=WHIP, purpose="Cagamas scholars sharing",
         overlay=[label("Cagamas · Aspiration & Development · 2026", 0.15, 2.2)]),
    talk("me613e212", 0.11, 8.75, [("I want you to go back to a moment", 0.11, 2.94), ("that you feel so grateful.", 3.26, 8.75)], gain=5,
         pre=0.11, post=0.1, **tr("dissolve", 0.4), sfx=SOFT, purpose="Winnie: gratitude round", overlay=[label("Dutch Lady · Gratitude round", 0.3, 2.6)]),
    talk("me613e212", 13.02, 21.92, [("I want you to make the picture brighter,", 13.02, 18.0), ("make the picture bigger.", 18.11, 21.92)], gain=5,
         pre=0.12, post=0.12, **tr("dissolve", 0.4), purpose="Winnie: gratitude round 2"),
    shot("m42011cfd", 1.0, 4, **tr("dissolve", 0.4), purpose="Dutch Lady ball game (breath)"),
], absorb=[1, 4])
# 7. RECAP
section("sting", "pillars", [gfx("pillars", 12, **tr("slide", 0.3), sfx=SOFT + [sfx("pop", 3 * B), sfx("pop-2", 5.5 * B), sfx("pop-3", 8 * B)])], absorb=0)
# 8. SHELL: her most recent room, into the finale
section("drop", "shell-finale", [
    talk(SHELL["countdown"], 0.47, 4.18, [("Okay,", 0.47, 1.88), ("three, two and one,", 2.44, 3.8), ("let's go!", 3.8, 4.18)], blur=False, gain=5,
         post=0.3, **tr("flash", 0.12), sfx=[IMPACT], music_cue="drop", purpose="Shell: Winnie starts the bridge game",
         overlay=[label("Shell · TSOKL Away Day · 2026", 0.2, 2.8)]),
    shot(SHELL["fifa"], 24.0, 4, **tr("whip", 0.15), sfx=WHIP, purpose="Shell: FIFA dancing"),
    shot(SHELL["relay"], 32.0, 4, **tr("whip", 0.15), sfx=WHIP, purpose="Shell: ball relay"),
    shot(SHELL["talk"], 24.0, 4, audio_gain_db=-30, **tr("flash", 0.12), purpose="Shell: Winnie leads the sharing"),
    grid("grid_finale", 8, **tr("flash", 0.12), sfx=[IMPACT]),
    shot(SHELL["chant"], 0.0, 4, audio_gain_db=-6, **tr("whip", 0.15), sfx=WHIP + [sfx("riser", 0.0, -14, 1.9)], purpose="Shell: the team chant"),
], absorb=[1, 2])
# 9. CTA END CARD
section("sting", "end", [gfx("end", 16, **tr("flash", 0.12), sfx=[sfx("impact-bass-2", -0.36, -4), sfx("sparkle", 0.4, -10)])], absorb=0)

# --- clean speech exits: the outgoing transition must not run past her last word
S = [s for sec in SECS for s in sec["shots"]]
for i, s in enumerate(S[:-1]):
    nxt = S[i + 1]
    td = nxt.get("transition_dur", 0) if nxt.get("transition", "cut") != "cut" else 0
    if s.get("speech") and td:
        s["out"] = round(s["out"] - td * s.get("speed", 1.0), 3)  # finish() adds td back, ending exactly at the quiet point
        for c in s["captions"]:
            c["end"] = round(min(c["end"], s["out"] + td - s["in"]), 2)
# --- bar alignment: stretch the absorbers
for sec in SECS:
    total = sum(slot(s) for s in sec["shots"])
    bars = max(1, round(total / BAR))
    d = bars * BAR - total
    for j in sec["absorb"]:
        stretch(sec["shots"][j], d / len(sec["absorb"]))
    for j in sec["absorb"]:
        assert slot(sec["shots"][j]) >= 1.0, f"{sec['name']}: absorber too short"
    sec["bars"] = bars
    assert abs(sum(slot(s) for s in sec["shots"]) - bars * BAR) < 0.01
t = 0.0
for sec in SECS:
    if sec["name"] in ("cold-open", "energy", "insight", "heart", "pillars", "shell-finale"):
        leaks.append({"at": round(t, 3), "opacity": 0.55 if sec["name"] != "shell-finale" else 0.85})
    sec["start"] = t
    t += sec["bars"] * BAR

finish(S)
sb = {"format": "landscape", "fps": 30, "brand": BRAND, "captions": {"enabled": True, "max_words": 6, "size": 56}, "loudness": -14,
      "music": {"track": "winnie-in-the-room-l3", "start": 0, "gain_db": -10, "fade_out": 0.6, "duck_threshold": 0.015, "duck_ratio": 12},
      "leaks": leaks, "shots": S}
out = Path(sys.argv[1])
json.dump(sb, open(out / "sb-landscape.json", "w"), indent=1)
sections = [{"type": s["type"], "bars": s["bars"], "name": s["name"]} for s in SECS]
json.dump({"bpm": 120, "seed": 61, "progression": "anthem", "transpose": 0, "title": "In the Room (v003)", "tail": 1.2,
           "sections": sections}, open(out / "music-plan-l3.json", "w"), indent=1)
for s in SECS:
    print(f"{s['start']:7.1f}s  {s['name']:13s} {s['bars']} bars")
print(f"{len(S)} shots, {sum(s['bars'] for s in SECS)} bars = {t:.1f}s")
