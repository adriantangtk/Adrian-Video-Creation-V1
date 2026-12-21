"""v002: Winnie Lim trainer reel, landscape 16:9 for YouTube (~2 min), 120 BPM original score.
Structure: cold open -> title -> her intro + message -> rooms -> 01 Energy -> 02 Insight -> 03 Heart -> pillars recap -> finale -> CTA.
Spoken captions: whisper medium word-timed machine transcripts of the cut segments: verify before publishing.
Portrait phone footage is shown whole over a blurred copy (fit blur) or in split-screen grids."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, "/home/user/Adrian-Video-Creation-V1/clients/kpj-healthcare/projects/care-in-action-2026-11-27/work")
import make_storyboards_v2 as base

B = 60 / 120
base.B = B
from make_storyboards_v2 import shot, tr, ov, sfx, finish, WHIP, SOFT

base.DUR.clear()
base.DUR.update({p.name: json.load(open(p / "index.json"))["probe"].get("duration", 0) for p in (ROOT / "index").iterdir() if (p / "index.json").exists()})
BRAND = {"accent": "#FF9F43", "text": "#FFFFFF", "box": "#0F1622", "font": "Inter"}
GF = {"title": "m9c0896cd", "rooms": "mba91fa85", "pillars": "m13afc577", "end": "m0b199db3",
      "grid_energy": "med16e077", "grid_rooms": "mad668429", "grid_finale": "m83557ef6"}
IMPACT = sfx("impact-bass-2", 0.0, -7)
sections, S, leaks = [], [], []


def section(kind, name, shots):
    beats = sum(round(((s["out"] - s["in"]) / s.get("speed", 1.0) if "in" in s else s["dur"]) / B) for s in shots)
    assert beats % 4 == 0, f"{name}: {beats} beats"
    sections.append({"type": kind, "bars": beats // 4, "name": name})
    S.extend(shots)


def gfx(key, beats, **k):
    return shot(GF[key], 0, beats, gfx=True, **k)


def grid(key, beats, **k):
    return shot(GF[key], 0.1, beats, zoom=1.0, zoom_to=1.03, **k)


def tall(mid, tin, beats, **k):
    return shot(mid, tin, beats, fit="blur", **k)


def talk(mid, tin, beats, rows, gain=4, blur=True, **k):
    caps = [{"text": t, "start": round(max(0.0, a - tin), 2), "end": round(b - tin, 2)} for t, a, b in rows]
    if blur:
        k["fit"] = "blur"
    return shot(mid, tin, beats, audio_gain_db=gain, speech=True, voice_fx=True, captions=caps, **k)


def label(text, start=0.3, dur=2.6):
    return ov(text, "lower", start, dur, anim="slide", pos=[106, 150])  # top-left location tag: keeps the bottom free for captions


def pillar(n, word):
    return ov(f"{n} · {word}", "kinetic", 0.1, 2.2, highlight=[word], anim="pop", pos=[960, 300])


def t_now():
    return sum(s["bars"] for s in sections) * 4 * B


# 1. COLD OPEN: her countdown, then three words over the best moments
leaks.append({"at": 0.0, "opacity": 0.35})
section("drop", "cold-open", [
    talk("m6134337e", 8.9, 8, [("3…", 9.06, 9.9), ("2…", 10.13, 10.88), ("1…", 10.88, 11.61), ("Let's go!", 11.61, 12.6)], gain=5,
         purpose="hook: Winnie counts the room in (SLB)", sfx=[IMPACT]),
    grid("grid_energy", 4, **tr("flash", 0.12), sfx=[IMPACT], overlay=[ov("ENERGY.", "hook", 0.05, 1.9, highlight=["ENERGY."])]),
    shot("m8455fc32", 36.0, 4, **tr("whip", 0.15), sfx=WHIP, overlay=[ov("INSIGHT.", "hook", 0.05, 1.9, highlight=["INSIGHT."])]),
    shot("m42011cfd", 6.0, 4, **tr("whip", 0.15), sfx=WHIP, overlay=[ov("HEART.", "hook", 0.05, 1.9, highlight=["HEART."])]),
    shot("m58b7920f", 20.0, 4, **tr("flash", 0.12), sfx=[sfx("riser", 0.0, -14, 1.9)], purpose="SLB stage"),
])
leaks.append({"at": t_now(), "opacity": 0.6})
# 2. TITLE
section("sting", "title", [gfx("title", 8, **tr("flash", 0.15), sfx=[IMPACT])])
# 3. HER INTRO + HER MESSAGE
section("intro", "intro", [
    talk("mbf2b391d", 4.3, 16, [("Before we start,", 5.14, 6.14), ("I'll just take one minute to introduce a bit", 6.14, 9.0),
                                 ("on what we do and also about myself,", 9.0, 11.73), ("and then after that we will start.", 11.73, 12.55)],
         **tr("whip", 0.2), sfx=WHIP, purpose="Winnie opens the session (Blueprint)",
         overlay=[label("Winnie Lim · Facilitator, Thriving Talents", 0.4, 3.2)]),
    talk("m07ae48f3", 0.0, 20, [("We all come from a different background,", 0.0, 2.24), ("different races, different region,", 2.24, 5.34),
                                 ("different channel.", 5.34, 7.0), ("Yes, but we have the same goals.", 7.0, 10.0)],
         **tr("dissolve", 0.3), sfx=SOFT, purpose="Winnie: same goals", overlay=[label("Dutch Lady · Sales team · 2023")]),
])
# 4. THE ROOMS
section("build", "rooms", [
    gfx("rooms", 12, **tr("slide", 0.3), sfx=SOFT + [sfx("pop", 3 * B), sfx("pop-2", 5 * B), sfx("pop-3", 7 * B), sfx("pop-4", 9 * B)]),
    grid("grid_rooms", 8, **tr("flash", 0.12), sfx=[sfx("impact-bass-2", 0.0, -10)],
         overlay=[ov("FOUR ROOMS.\\NONE FACILITATOR.", "kinetic", 0.2, 3.4, highlight=["ONE FACILITATOR."])]),
])
leaks.append({"at": t_now(), "opacity": 0.55})
# 5. 01 ENERGY
section("drop", "energy", [
    tall("m43de861d", 14.1, 12, audio_gain_db=-6, **tr("flash", 0.12), sfx=[IMPACT], music_cue="drop", purpose="SLB energiser: walk and clap",
         overlay=[pillar("01", "ENERGY"), label("SLB · Tax Team Building · 2025", 2.6, 2.6)]),
    talk("m0c521e8a", 0.0, 20, [("How is the tea break?", 0.04, 1.99), ("Good or no good?", 1.99, 4.0), ("Okay lah!", 4.04, 6.51),
                                 ("That's a very Malaysian way to answer.", 6.51, 10.0)], gain=6, **tr("whip", 0.2), sfx=WHIP,
         purpose="Winnie: Malaysian humour (Blueprint)", overlay=[label("Blueprint · Business simulation · 2025", 0.3, 2.4)]),
])
# 6. 02 INSIGHT
section("break", "insight", [
    talk("m8455fc32", 13.2, 12, [("They are the leader,", 13.39, 15.23), ("they are the goal getter,", 15.23, 17.21),
                                  ("they must make things happen.", 17.21, 19.2)], blur=False, **tr("flash", 0.12),
         sfx=[sfx("impact-bass-2", 0.0, -9)], purpose="Winnie: 3 types of people (Blueprint)", overlay=[pillar("02", "INSIGHT")]),
    tall("m72c6caa0", 1.0, 4, **tr("whip", 0.15), sfx=WHIP, purpose="blindfold card game"),
    talk("m2a90866e", 3.4, 12, [("Don't tell them you cannot do it.", 3.42, 4.87), ("Or don't promise them you can do it.", 5.02, 9.38)],
         **tr("whip", 0.15), sfx=WHIP, purpose="Winnie: managing up (SLB)", overlay=[label("SLB · Tax Team Building · 2025")]),
    talk("m2a90866e", 14.0, 8, [("…you need to tell them you cannot do it,", 14.1, 15.3), ("make sure you give them plan B,", 15.42, 16.64),
                                 ("contingency plan.", 16.64, 17.9)], **tr("flash", 0.1), purpose="Winnie: plan B"),
    shot("m58b7920f", 30.0, 4, **tr("whip", 0.15), sfx=WHIP, purpose="SLB team presents"),
])
leaks.append({"at": t_now(), "opacity": 0.6})
# 7. 03 HEART
section("build", "heart", [
    talk("m21eab119", 4.0, 12, [("Just participate as many as you can", 4.11, 5.9), ("because you're going to have a different experience.", 6.03, 9.6)],
         gain=16, **tr("flash", 0.12), sfx=[sfx("impact-bass-2", 0.0, -10)], purpose="Winnie: participate (Cagamas)",
         overlay=[pillar("03", "HEART"), label("Cagamas · Aspiration & Development · 2026", 2.6, 3.0)]),
    tall("ma3225fe8", 18.0, 4, **tr("whip", 0.15), sfx=WHIP, purpose="Cagamas scholars sharing"),
    talk("me613e212", 0.0, 16, [("I want you to go back to a moment", 0.11, 2.94), ("that you feel so grateful.", 3.26, 7.9)], gain=5,
         **tr("dissolve", 0.4), sfx=SOFT, purpose="Winnie: gratitude round", overlay=[label("Dutch Lady · Gratitude round", 0.3, 2.6)]),
    talk("me613e212", 13.0, 20, [("I want you to make the picture brighter,", 13.02, 18.0), ("make the picture bigger.", 18.11, 22.0)], gain=5,
         **tr("dissolve", 0.4), purpose="Winnie: gratitude round 2"),
])
# 8. RECAP
section("sting", "pillars", [gfx("pillars", 12, **tr("slide", 0.3), sfx=SOFT + [sfx("pop", 3 * B), sfx("pop-2", 5.5 * B), sfx("pop-3", 8 * B)])])
leaks.append({"at": t_now(), "opacity": 0.85})
# 9. FINALE
section("drop", "finale", [
    grid("grid_finale", 8, **tr("flash", 0.12), sfx=[IMPACT], music_cue="drop"),
    shot("m42011cfd", 1.0, 4, **tr("whip", 0.15), sfx=WHIP, purpose="Dutch Lady ball game"),
    shot("m140af23a", 20.0, 4, **tr("whip", 0.15), sfx=WHIP + [sfx("riser", 0.0, -14, 1.9)], purpose="SLB room"),
])
leaks.append({"at": t_now(), "opacity": 0.9})
# 10. CTA END CARD
section("sting", "end", [gfx("end", 16, **tr("flash", 0.12), sfx=[sfx("impact-bass-2", -0.36, -4), sfx("sparkle", 0.4, -10)])])

finish(S)
sb = {"format": "landscape", "fps": 30, "brand": BRAND, "captions": {"enabled": True, "max_words": 6, "size": 56}, "loudness": -14,
      "music": {"track": "winnie-in-the-room-l", "start": 0, "gain_db": -10, "fade_out": 0.6, "duck_threshold": 0.015, "duck_ratio": 12},
      "leaks": leaks, "shots": S}
out = Path(sys.argv[1])
json.dump(sb, open(out / "sb-landscape.json", "w"), indent=1)
json.dump({"bpm": 120, "seed": 61, "progression": "anthem", "transpose": 0, "title": "In the Room (landscape)", "tail": 1.2,
           "sections": sections}, open(out / "music-plan-l.json", "w"), indent=1)
print(f"{len(S)} shots, {sum(s['bars'] for s in sections)} bars = {sum(s['bars'] for s in sections) * 4 * B:.1f}s")
