"""v001: Winnie Lim trainer reel. Vertical 9:16, 120 BPM original score.
Spoken captions: whisper medium machine transcripts of the cut segments, word-timed (re-checked against small.en): verify before final.
Rooms: Dutch Lady sales team (May 2023), Blueprint simulation (June 2025), SLB Tax Team Building (Oct 2025), Cagamas (Nov 2026)."""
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
GF = {"title": "m589dd58b", "rooms": "m8494461f", "end": "m1ba323f0"}
IMPACT = sfx("impact-bass-2", 0.0, -7)
sections, S, leaks = [], [], []


def section(kind, name, shots):
    beats = sum(round(((s["out"] - s["in"]) / s.get("speed", 1.0) if "in" in s else s["dur"]) / B) for s in shots)
    assert beats % 4 == 0, f"{name}: {beats} beats"
    sections.append({"type": kind, "bars": beats // 4, "name": name})
    S.extend(shots)


def gfx(key, beats, **k):
    return shot(GF[key], 0, beats, gfx=True, **k)


def talk(mid, tin, beats, caps, gain=4, **k):
    return shot(mid, tin, beats, audio_gain_db=gain, speech=True, voice_fx=True, captions=caps, **k)


def cap(text, start, end):
    return {"text": text, "start": round(start, 2), "end": round(end, 2)}


def caps(tin, rows):
    """rows of (text, source_start, source_end) -> captions relative to the shot's in-point"""
    return [cap(t, max(0.0, a - tin), b - tin) for t, a, b in rows]


def label(text, start=0.2, dur=2.2):
    return ov(text, "lower", start, dur, anim="slide")


def t_now():
    return sum(s["bars"] for s in sections) * 4 * B


# 1. HOOK: Winnie counts the room in (Blueprint simulation, m6134337e)
leaks.append({"at": 0.0, "opacity": 0.35})
section("drop", "hook", [
    talk("m6134337e", 8.9, 8, caps(8.9, [("3…", 9.06, 9.9), ("2…", 10.13, 10.88), ("1…", 10.88, 11.61), ("Let's go!", 11.61, 12.6)]), gain=5,
         purpose="hook: countdown (SLB)", sfx=[IMPACT], overlay=[ov("WINNIE LIM\\NIN ACTION", "hook", 0.05, 2.6, highlight=["WINNIE LIM"], pos=[540, 420])]),
    shot("m0ce6c8ec", 1.7, 4, **tr("whip", 0.15), sfx=WHIP, purpose="Dutch Lady: lift the table"),
    shot("m8455fc32", 36.0, 4, focus=[0.5, 0.5], **tr("flash", 0.12), purpose="Blueprint: everybody up", sfx=[sfx("riser", 0.0, -14, 1.9)]),
])
leaks.append({"at": t_now(), "opacity": 0.6})
# 2. TITLE
section("sting", "title", [gfx("title", 8, **tr("flash", 0.15), sfx=[IMPACT])])
# 3. HER MESSAGE: diversity, same goals (Dutch Lady, m07ae48f3)
section("intro", "same-goals", [
    talk("m07ae48f3", 0.0, 20, caps(0.0, [("We all come from a different background,", 0.0, 2.24),
                                          ("different races, different region,", 2.24, 5.34),
                                          ("different channel.", 5.34, 7.0),
                                          ("Yes, but we have the same goals.", 7.0, 10.0)]),
         **tr("whip", 0.2), sfx=WHIP, purpose="Winnie: same goals", overlay=[label("Dutch Lady · Sales team · 2023", 0.3, 3.0)]),
])
# 4. INFOGRAPHIC: the rooms she has led
section("intro", "rooms", [gfx("rooms", 12, **tr("slide", 0.3), sfx=SOFT + [sfx("pop", 3 * B), sfx("pop-2", 5 * B), sfx("pop-3", 7 * B), sfx("pop-4", 9 * B)])])
leaks.append({"at": t_now(), "opacity": 0.55})
# 5. BLUEPRINT: three types of people + the blindfold game
section("drop", "blueprint", [
    talk("m8455fc32", 13.2, 12, caps(13.2, [("They are the leader,", 13.39, 15.23), ("they are the goal getter,", 15.23, 17.21),
                                             ("they must make things happen.", 17.21, 19.2)]),
         focus=[0.5, 0.5], **tr("flash", 0.12), sfx=[IMPACT], music_cue="drop", purpose="Winnie: 3 types of people",
         overlay=[label("Blueprint · Business simulation · 2025")]),
    shot("m72c6caa0", 1.0, 4, **tr("whip", 0.15), sfx=WHIP, purpose="blindfold card game"),
])
# 6. HUMOUR: tea break (Blueprint room, m0c521e8a)
section("break", "okay-lah", [
    talk("m0c521e8a", 0.0, 20, caps(0.0, [("How is the tea break?", 0.04, 1.99), ("Good or no good?", 1.99, 4.0),
                                          ("Okay lah!", 4.04, 6.51), ("That's a very Malaysian way to answer.", 6.51, 10.0)]),
         gain=6, **tr("whip", 0.2), sfx=WHIP, purpose="Winnie: Malaysian humour"),
])
# 7. SLB: plan B + the energiser
section("build", "slb", [
    talk("m2a90866e", 13.9, 8, caps(13.9, [("…you need to tell them you cannot do it,", 14.1, 15.3),
                                            ("make sure you give them plan B,", 15.42, 16.64), ("contingency plan.", 16.64, 17.9)]),
         **tr("flash", 0.12), sfx=[sfx("impact-bass-2", 0.0, -10)], purpose="Winnie: plan B", overlay=[label("SLB · Tax Team Building · 2025")]),
    talk("m9d551686", 68.6, 12, caps(68.6, [("…is the energiser,", 69.4, 70.85), ("cheerful people.", 70.85, 72.64),
                                             ("The light in the room.", 72.64, 74.6)]),
         **tr("whip", 0.15), sfx=WHIP, purpose="Winnie: the energiser"),
])
leaks.append({"at": t_now(), "opacity": 0.6})
# 8. CAGAMAS
section("build", "cagamas", [
    shot("m21eab119", 4.0, 4, **tr("flash", 0.12), purpose="Cagamas: Winnie at the screen",
         overlay=[label("Cagamas · Aspiration & Development · 2026", 0.15, 1.9)]),
    shot("ma3225fe8", 18.0, 4, **tr("whip", 0.15), sfx=WHIP, purpose="Cagamas: scholars sharing"),
])
# 9. GRATITUDE ROUND (Dutch Lady, me613e212)
section("break", "gratitude", [
    talk("me613e212", 0.0, 16, caps(0.0, [("I want you to go back to a moment", 0.11, 2.94), ("that you feel so grateful.", 3.26, 7.9)]),
         gain=5, **tr("dissolve", 0.4), sfx=SOFT, purpose="Winnie: gratitude round", overlay=[label("Dutch Lady · Gratitude round", 0.3, 2.6)]),
])
leaks.append({"at": t_now(), "opacity": 0.9})
# 10. END CARD
section("sting", "end", [gfx("end", 12, **tr("flash", 0.12), sfx=[sfx("impact-bass-2", -0.36, -4), sfx("sparkle", 0.4, -10)])])

finish(S)
sb = {"format": "vertical", "fps": 30, "brand": BRAND, "captions": {"enabled": True, "max_words": 4, "y": 1200}, "loudness": -14,
      "music": {"track": "winnie-in-the-room", "start": 0, "gain_db": -10, "fade_out": 0.6, "duck_threshold": 0.015, "duck_ratio": 12},
      "leaks": leaks, "shots": S}
out = Path(sys.argv[1])
json.dump(sb, open(out / "sb-vertical.json", "w"), indent=1)
json.dump({"bpm": 120, "seed": 53, "progression": "anthem", "transpose": 0, "title": "In the Room", "tail": 1.2,
           "sections": sections}, open(out / "music-plan.json", "w"), indent=1)
print(f"{len(S)} shots, {sum(s['bars'] for s in sections)} bars = {sum(s['bars'] for s in sections) * 4 * B:.1f}s")
