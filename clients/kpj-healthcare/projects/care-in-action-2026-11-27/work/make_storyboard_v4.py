"""v4: two-day film (27-28 Nov 2026), landscape only. Cold open -> title -> Day 1 -> Day 2 -> Padlet -> finale -> BANG.
Every section is a whole number of bars at 124 BPM; the music plan is emitted from the same section list."""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_storyboards_v2 as base
from make_storyboards_v2 import shot, tr, ov, sfx, value_ov, finish, B, GRADE, ENDGRADE, BRAND, WHIP, SOFT

GF = {"title": "m4a2d0bb7", "ch1": "m72f0a182", "ch2": "m7b6cd7f6", "padlet": "m23b8e9d1", "bang": "m0ab145d4",
      "programme": "mcff1ad2a", "care": "me32b8112", "mirror": "m81d20c93",
      "g_games": "m0884c8fe", "g_stage": "m3c594f98", "g_finale": "m42e97001"}
IMPACT = sfx("impact-bass-2", 0.0, -7)
sections, S, leaks = [], [], []


def section(kind, name, shots):
    beats = 0
    for s in shots:
        beats += round(((s["out"] - s["in"]) / s.get("speed", 1.0) if "in" in s else s["dur"]) / B)
    assert beats % 4 == 0, f"{name}: {beats} beats is not whole bars"
    sections.append({"type": kind, "bars": beats // 4, "name": name})
    S.extend(shots)


def gfx(key, beats, **k):
    return shot(GF[key], 0, beats, gfx=True, **k)


def photo(mid, beats, **k):
    return shot(mid, 0, beats, photo=True, **k)


def t_now():
    return sum(s["bars"] for s in sections) * 4 * B


# 1 COLD OPEN (16 beats, drop)
leaks.append({"at": 0.0, "opacity": 0.3})
section("drop", "cold-open", [
    shot("m8bc3d072", 13.6, 2, focus=[0.5, 0.52], purpose="hook: box-car race, rider laughing", sfx=[IMPACT],
         overlay=[ov("TWO DAYS.", "hook", 0.05, 1.8, highlight=["DAYS."])]),
    shot("m3177d22d", 7.5, 2, purpose="hook: Day 2 laughter", **tr("whip", 0.15), sfx=WHIP),
    shot("m401b129b", 300.0, 2, zoom=1.25, zoom_to=1.32, focus=[0.45, 0.45], purpose="hook: stage under blue lights",
         overlay=[ov("ONE HEART.", "hook", 0.05, 1.8, highlight=["HEART."])]),
    shot("m53a9b5ec", 6.0, 2, purpose="hook: ONE HEART shirts", **tr("flash", 0.12)),
    shot("md79baa13", 86.5, 2, purpose="hook: gratitude tunnel", **tr("whip", 0.15), sfx=WHIP,
         overlay=[ov("ONE MISSION.", "hook", 0.05, 1.8, highlight=["MISSION."])]),
    shot("mef072d17", 44.0, 2, purpose="hook: dance line"),
    shot("mb50f86e1", 8.5, 2, purpose="hook: champions display", **tr("zoom", 0.2), sfx=SOFT),
    photo("me75d1695", 2, zoom=1.1, zoom_to=1.0, purpose="hook: Day 2 group photo"),
])
# 2 TITLE (8 beats)
leaks.append({"at": t_now(), "opacity": 0.6})
section("sting", "title", [gfx("title", 8, **tr("flash", 0.15), sfx=[IMPACT])])
# 3 DAY 1 (chapter + arrival 20 beats -> intro 5 bars; programme 12 -> intro 3 bars)
section("intro", "day1-arrival", [
    gfx("ch1", 4, **tr("slide", 0.3), sfx=WHIP),
    shot("m298798b7", 1.0, 4, focus=[0.4, 0.5], focus_to=[0.6, 0.5], **tr("dissolve", 0.4)),
    shot("mf764b2dc", 0.0, 4, speed=0.5, zoom=1.0, zoom_to=1.06, focus=[0.85, 0.5], **tr("zoom", 0.2), sfx=SOFT),
    shot("m33d8b7ec", 4.3, 6, zoom=1.35, zoom_to=1.42, focus=[0.6, 0.5], audio_gain_db=0, speech=True,
         captions=[{"text": "We have to have action.", "translation": "Kita mesti bertindak.", "start": 0.12, "end": 2.75}],
         overlay=[ov("Muhaini\\NTrainer", "lower", 0.3, 2.4, anim="slide")], purpose="trainer: Muhaini"),
    shot("m33d8b7ec", 13.4, 2, purpose="C.A.R.E IN ACTION screen"),
])
section("intro", "day1-programme", [gfx("programme", 12, **tr("slide", 0.3),
        sfx=WHIP + [sfx("pop", 3 * B), sfx("pop-2", 5 * B), sfx("pop-3", 7 * B)])])
section("build", "day1-sessions", [
    shot("m33d8b7ec", 20.0, 2, speed=1.5, **tr("whip", 0.2), sfx=WHIP),
    shot("m6dda40ef", 10.0, 2), photo("mc427ad1e", 2, zoom=1.0, zoom_to=1.1), shot("mcb2640b4", 0.3, 2, focus=[0.5, 0.33]),
    gfx("care", 8, **tr("whip", 0.2), sfx=WHIP + [sfx("pop", 0.0), sfx("pop-2", B), sfx("pop-3", 2 * B), sfx("pop-4", 3 * B), sfx("sparkle", 6 * B, -12)]),
])
d1v = [
    shot("m89c1e919", 4.0, 4, **tr("flash", 0.12), overlay=[value_ov(0, False)], sfx=[sfx("pop", 0.15), IMPACT], music_cue="drop"),
    shot("ma3abb7f7", 8.0, 4, speed=1.5),
    shot("m7904d089", 30.0, 4, zoom=1.08, zoom_to=1.15, **tr("whip", 0.2), overlay=[value_ov(1, False)], sfx=WHIP + [sfx("pop-2", 0.15)]),
    gfx("mirror", 12, **tr("slide", 0.3), sfx=SOFT + [sfx("click-hi", 3 * B, -12), sfx("click-hi", 5 * B, -12), sfx("click-hi", 7 * B, -12)]),
    shot("m5e0e4909", 2.0, 4, audio_gain_db=-8, **tr("whip", 0.2), overlay=[value_ov(2, False)], sfx=WHIP + [sfx("pop-3", 0.15)]),
    shot("m62ddce82", 28.0, 4, focus=[0.5, 0.4]),
    shot("m792b212d", 20.0, 4, zoom=1.08, zoom_to=1.15, **tr("whip", 0.2), overlay=[value_ov(3, False)], sfx=WHIP + [sfx("pop-4", 0.15)]),
    shot("mb8f104bd", 3.6, 4, zoom=1.1, zoom_to=1.04, audio_gain_db=-4, speech=True,
         captions=[{"text": "One Heart Mission!", "translation": "Misi Satu Hati!", "start": 0.12, "end": 1.95}]),
]
for k, (cid, pp) in enumerate([("m466f6022", "pop"), ("me8f3bee0", "pop-2"), ("m7ff99f4a", "pop-3"), ("mb0f460d5", "pop-4")]):
    d1v.append(photo(cid, 1, zoom=1.0, zoom_to=1.0, focus=[0.5, 0.0], sfx=[sfx(pp, 0.02, -11)],
                     overlay=[ov("Team creations", "callout", 0.05, 1.85, anim="slide", pos=[960, 940])] if k == 0 else []))
section("drop", "day1-values", d1v)
caps = [[{"text": "We are the shield", "translation": "Kamilah perisai", "start": 0.1, "end": 2.9},
         {"text": "that protect our nation", "translation": "yang melindungi negara kita", "start": 2.9, "end": 3.87}],
        [{"text": "that protect our nation", "translation": "yang melindungi negara kita", "start": 0.0, "end": 3.2},
         {"text": "with respect", "translation": "dengan rasa hormat", "start": 3.2, "end": 3.87}],
        [{"text": "with respect and care.", "translation": "dengan rasa hormat dan prihatin.", "start": 0.0, "end": 3.4}]]
anthem = []
for j, (z, f) in enumerate([((1.0, 1.06), [0.5, 0.5]), ((1.3, 1.36), [0.5, 0.6]), ((1.12, 1.2), [0.45, 0.5])]):
    anthem.append(shot("m5fa6dffe", round(23.05 + j * 8 * B, 3), 8, zoom=z[0], zoom_to=z[1], focus=f, audio_gain_db=0, speech=True,
                       captions=caps[j], purpose="anthem: Team 3 'Respect Shield'", **(tr("dissolve", 0.5) if j == 0 else {})))
section("break", "day1-anthem", anthem[:2])
section("lift", "day1-anthem-lift", anthem[2:])
section("drop", "day1-close", [
    photo("m506a5205", 2, zoom=1.0, zoom_to=1.1, **tr("flash", 0.12), sfx=[IMPACT]), photo("m1598a19c", 2, zoom=1.1, zoom_to=1.0),
    shot("m53a9b5ec", 0.2, 4, overlay=[ov("ONE TEAM. ONE HEART.", "kinetic", 0.1, 1.8, highlight=["ONE HEART."])]),
])
# 4 DAY 2
leaks.append({"at": t_now(), "opacity": 0.6})
section("build", "day2-morning", [
    gfx("ch2", 4, **tr("flash", 0.15), sfx=[IMPACT]),
    shot("m3177d22d", 3.0, 4, purpose="morning laughter", **tr("whip", 0.2), sfx=WHIP),
    shot("m9225fdf3", 0.5, 2, purpose="huddles"), shot("mef072d17", 44.0, 4, purpose="dance line"), shot("mef072d17", 52.0, 2),
])
section("drop", "day2-outdoor", [
    shot("md7367e7f", 1.0, 4, **tr("whip", 0.2), sfx=WHIP + [IMPACT], purpose="outdoor games", music_cue="drop"),
    shot(GF["g_games"], 0, 4, gfx=True, purpose="grid: outdoor games", sfx=[sfx("pop", 0.0), sfx("pop-2", 0.12), sfx("pop-3", 0.24)]),
    shot("m8bc3d072", 13.0, 4, focus=[0.5, 0.52], purpose="box-car race",
         overlay=[ov("The box-car race", "callout", 0.1, 1.8, anim="slide", pos=[960, 940])]),
    shot("mcffc3520", 10.5, 4, focus=[0.5, 0.45]), shot("m8bc3d072", 5.0, 2, speed=1.5, focus=[0.5, 0.38]), shot("mcffc3520", 15.0, 2, focus=[0.5, 0.45]),
    shot("m422f0518", 36.0, 4, **tr("whip", 0.2), sfx=WHIP, purpose="building challenge, timer running"),
    shot("m46682fea", 30.0, 4),
])
section("drop", "day2-stage", [
    shot(GF["g_stage"], 0, 8, gfx=True, **tr("zoom", 0.25), sfx=SOFT, purpose="grid: four teams on stage"),
    shot("m401b129b", 300.0, 4, zoom=1.3, zoom_to=1.38, focus=[0.45, 0.45], purpose="stage performance"),
])
section("break", "day2-gratitude", [
    shot("mcac8aec0", 220.0, 4, **tr("dissolve", 0.5), purpose="Reflection, Recognition & Gratitude",
         overlay=[ov("Reflection, Recognition\\N& Gratitude", "lower", 0.2, 1.7, anim="slide")]),
    shot("md79baa13", 20.0, 4, purpose="gratitude tunnel"),
    shot("md79baa13", 85.6, 4, speed=0.6, purpose="gratitude tunnel, slow motion"),
    shot("md79baa13", 120.0, 4, purpose="second tunnel, clapping"),
    shot("md79baa13", 124.0, 4, speed=0.6),
])
section("lift", "day2-champions", [
    shot("md79baa13", 100.0, 4, focus=[0.5, 0.5], purpose="champions crowned"),
    shot("mb50f86e1", 8.5, 4, purpose="champions display"), shot("m5fac323c", 15.0, 4, sfx=[sfx("riser", 0.0, -14, 1.9)]),
])
# 5 PADLET (24 beats)
section("break", "padlet", [gfx("padlet", 24, **tr("slide", 0.35), sfx=SOFT + [sfx("pop", (7 + 2 * j) * B, -12) for j in range(6)])])
# 6 FINALE build + BANG
section("build", "finale-build", [
    shot(GF["g_finale"], 0, 4, gfx=True, **tr("whip", 0.2), sfx=WHIP),
    photo("m56aa1154", 2, zoom=1.0, zoom_to=1.1), shot("md79baa13", 122.0, 2), shot("m53a9b5ec", 19.6, 2),
    shot("mef072d17", 1.0, 2), shot("m3177d22d", 9.0, 2), shot("m401b129b", 503.0, 2, zoom=1.25, focus=[0.45, 0.45]),
])
leaks.append({"at": t_now(), "opacity": 0.7})
section("drop", "finale-drop", [
    photo("me75d1695", 4, zoom=1.15, zoom_to=1.0, **tr("flash", 0.15), sfx=[IMPACT],
          overlay=[ov("THIS IS C.A.R.E IN ACTION.", "kinetic", 0.1, 1.85, highlight=["C.A.R.E"])]),
    photo("m1ad92a9e", 1, zoom=1.0, zoom_to=1.0), photo("m56aa1154", 1, zoom=1.0, zoom_to=1.0),
    photo("m5f1766cf", 1, zoom=1.0, zoom_to=1.0), photo("m76a80bff", 1, zoom=1.0, zoom_to=1.0),
    shot("md79baa13", 124.6, 4, speed=0.6, purpose="slow motion joy"),
    shot("m53a9b5ec", 20.0, 4, purpose="selfie energy"),
])
leaks.append({"at": t_now(), "opacity": 0.9})
section("sting", "bang", [gfx("bang", 12, **tr("flash", 0.12), sfx=[sfx("impact-bass-2", -0.36, -4), sfx("sparkle", 0.4, -10)])])

finish(S)
sb = {"format": "landscape", "fps": 30, "brand": BRAND, "captions": {"enabled": True, "max_words": 4, "size": 60}, "loudness": -14,
      "music": {"track": "care-anthem-v4", "start": 0, "gain_db": -9, "fade_out": 0.6, "duck_threshold": 0.03, "duck_ratio": 6},
      "leaks": leaks, "shots": S}
out = Path(sys.argv[1])
json.dump(sb, open(out / "sb4-landscape.json", "w"), indent=1)
plan = {"bpm": 124, "seed": 11, "title": "C.A.R.E in Action: two-day film", "tail": 1.2, "sections": sections}
json.dump(plan, open(out / "music-v4-plan.json", "w"), indent=1)
print(f"{len(S)} shots, {sum(s['bars'] for s in sections)} bars = {sum(s['bars'] for s in sections) * 4 * B:.1f}s; leaks at",
      [round(l['at'], 2) for l in leaks])
for s in sections:
    print(f"  {s['name']:20s} {s['type']:6s} {s['bars']} bars")
