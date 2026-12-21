"""v001: Shell TSOKL Away Day, Connect, Learn, & Thrive Day (18 December 2026). Landscape, 121 BPM original score.
Speech captions are machine transcripts (whisper small) checked against word timings: verify before final delivery."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, "/home/user/Adrian-Video-Creation-V1/clients/kpj-healthcare/projects/care-in-action-2026-11-27/work")
import make_storyboards_v2 as base

B = 60 / 121
base.B = B
from make_storyboards_v2 import shot, tr, ov, sfx, finish, WHIP, SOFT

base.DUR.clear()
base.DUR.update({p.name: json.load(open(p / "index.json"))["probe"].get("duration", 0) for p in (ROOT / "index").iterdir() if (p / "index.json").exists()})
BRAND = {"accent": "#F5C400", "text": "#FFFFFF", "box": "#111111", "font": "Inter"}
GF = {"title": "ma480159f", "playlist": "mecb57911", "rojak": "mdc7b210e", "quotes": "me12f0d43", "end": "macd0bf90",
      "grid_a": "m743602b7", "grid_b": "m11fc7c2b"}
IMPACT = sfx("impact-bass-2", 0.0, -7)
POPS = [sfx("pop", 0.0), sfx("pop-2", 0.12), sfx("pop-3", 0.24), sfx("pop-4", 0.36)]
sections, S, leaks = [], [], []


def section(kind, name, shots):
    beats = sum(round(((s["out"] - s["in"]) / s.get("speed", 1.0) if "in" in s else s["dur"]) / B) for s in shots)
    assert beats % 4 == 0, f"{name}: {beats} beats"
    sections.append({"type": kind, "bars": beats // 4, "name": name})
    S.extend(shots)


def gfx(key, beats, **k):
    return shot(GF[key], 0, beats, gfx=True, **k)


def photo(mid, beats, **k):
    return shot(mid, 0, beats, photo=True, **k)


def tall(mid, tin, beats, **k):
    """Portrait phone footage: shown whole over a blurred copy of itself."""
    return shot(mid, tin, beats, fit="blur", **k)


def talk(mid, tin, beats, caps=None, gain=4, **k):
    return shot(mid, tin, beats, audio_gain_db=gain, speech=True, voice_fx=True, captions=caps or "none", **k)


def cap(text, start, end, tr_=None):
    c = {"text": text, "start": start, "end": end}
    if tr_:
        c["translation"] = tr_
    return c


def label(text, start=0.15, dur=1.8):
    return ov(text, "lower", start, dur)


def t_now():
    return sum(s["bars"] for s in sections) * 4 * B


# 1. COLD OPEN: three words over the day's biggest moments
leaks.append({"at": 0.0, "opacity": 0.35})
section("drop", "cold-open", [
    shot("mba5ffda2", 24.0, 2, purpose="hook: FIFA dance", sfx=[IMPACT], overlay=[ov("CONNECT.", "hook", 0.05, 0.9, highlight=["CONNECT."])]),
    shot("m5fd57b03", 48.0, 2, **tr("whip", 0.15), sfx=WHIP, purpose="hook: ball relay"),
    photo("ma4565b28", 2, fit="blur", zoom=1.0, zoom_to=1.06, **tr("flash", 0.12), overlay=[ov("LEARN.", "hook", 0.05, 0.9, highlight=["LEARN."])]),
    shot("me081b9e0", 2.0, 2, **tr("whip", 0.15), sfx=WHIP),
    shot("m362258ad", 120.0, 2),
    photo("md3937c76", 2, zoom=1.05, zoom_to=1.12, **tr("flash", 0.12), overlay=[ov("THRIVE.", "hook", 0.05, 0.9, highlight=["THRIVE."])]),
    shot("mc916e80b", 4.0, 2, **tr("whip", 0.15), sfx=WHIP),
    shot("m8e9e4d6c", 0.3, 2, sfx=[sfx("riser", 0.0, -14, 1.0)]),
])
leaks.append({"at": t_now(), "opacity": 0.6})
# 2. TITLE
section("sting", "title", [gfx("title", 8, **tr("flash", 0.15), sfx=[IMPACT])])
# 3. OPENING WORDS (verbatim from the opening address, clip m12172031)
section("intro", "opening", [
    talk("m12172031", 0.0, 30, [cap("For today, it's not so much about talking about our achievement,", 0.0, 4.1),
                                cap("but really talking about our community.", 4.2, 6.9),
                                cap("How we have enjoyed being in the TSO community.", 7.0, 11.9),
                                cap("And being in TSO KL is not only about us.", 12.0, 14.85)],
         fit="blur", gain=6, zoom=1.0, zoom_to=1.04, **tr("dissolve", 0.4), purpose="opening address"),
    shot("m26161417", 2.0, 2, purpose="the room"),
])
# 4. THE MORNING: mingling, sharing, the 'more fun' question
section("build", "morning", [
    shot("maada04d5", 12.0, 4, **tr("whip", 0.15), sfx=WHIP, purpose="icebreaker mingling"),
    tall("mbff7e32a", 40.0, 4, purpose="sharing with the mic"),
    shot("m92b49f08", 24.0, 4, purpose="facilitator talk"),
    talk("m3bf8c0ea", 37.0, 12, [cap("How many of you guys are interested in the more fun part?", 0.1, 3.0),
                                 cap("Yes or no?", 3.1, 4.0), cap("Yes.", 4.1, 5.0), cap("More fun.", 5.1, 5.95)],
         rotate=-90, gain=6, **tr("dissolve", 0.3), purpose="'more fun' question (filmed sideways: rotated)"),
])
# 5. FOUR GAMES
section("intro", "playlist", [gfx("playlist", 12, **tr("slide", 0.3), sfx=WHIP + [sfx("pop", 3 * B), sfx("pop-2", 5 * B), sfx("pop-3", 7 * B), sfx("pop-4", 9 * B)])])
leaks.append({"at": t_now(), "opacity": 0.55})
# 6. FIFA DANCING
section("drop", "fifa-dancing", [
    shot("mba5ffda2", 4.0, 4, **tr("flash", 0.12), sfx=[IMPACT], music_cue="drop", overlay=[label("FIFA DANCING")]),
    shot("me3a8b2b0", 0.5, 4, **tr("whip", 0.15), sfx=WHIP),
    shot("me081b9e0", 14.0, 4),
    shot("mc916e80b", 4.5, 4, **tr("whip", 0.15), sfx=WHIP),
    shot("mba5ffda2", 96.0, 4),
    shot("m53fa574e", 0.3, 4, **tr("whip", 0.15), sfx=WHIP),
    shot("m8b335d29", 20.0, 4),
    photo("m59df0046", 2, zoom=1.0, zoom_to=1.1, **tr("flash", 0.12)),
    photo("m74b4269c", 2, zoom=1.1, zoom_to=1.0),
])
# 7. ROJAK AR
section("intro", "rojak-stats", [gfx("rojak", 12, **tr("slide", 0.3), sfx=WHIP + [sfx("pop", 2 * B), sfx("pop-2", 3 * B), sfx("sparkle", 6 * B, -14)])])
TEAM_LABELS = [ov(f"TEAM {i + 1}", "callout", 0.2 + 0.12 * i, 3.6, anim="pop", pos=[240 + 480 * i, 1030]) for i in range(4)]
section("break", "rojak-teams", [
    gfx("grid_a", 8, **tr("dissolve", 0.3), sfx=POPS, overlay=TEAM_LABELS, purpose="one ingredient per team"),
    gfx("grid_b", 8, **tr("wipe", 0.3), sfx=SOFT),
    photo("ma066a88a", 2, fit="blur", **tr("flash", 0.12), purpose="team pose: Flour"),
    photo("m3f4c29e2", 2, fit="blur"),
    photo("mf4924df0", 2, fit="blur"),
    photo("m9ff88c43", 2, fit="blur", sfx=[sfx("riser", 0.0, -14, 1.0)]),
])
# 8. THE BRIDGE GAME
section("build", "bridge-game", [
    tall("m892a3701", 0.5, 4, **tr("flash", 0.12), purpose="planning on paper"),
    shot("m5bc7fabd", 8.0, 4, overlay=[label("THE BRIDGE GAME")]),
    shot("m5bc7fabd", 48.0, 4, **tr("whip", 0.15), sfx=WHIP),
    talk("m5bc7fabd", 58.1, 8, [cap("…2, 1, go!", 2.7, 3.9)], gain=5, purpose="countdown"),
    shot("m5bc7fabd", 104.0, 4, sfx=[sfx("riser", 0.0, -13, 1.9)]),
])
leaks.append({"at": t_now(), "opacity": 0.6})
# 9. BALL RELAY
section("drop", "ball-relay", [
    shot("m5fd57b03", 32.0, 4, **tr("flash", 0.12), sfx=[IMPACT], music_cue="drop", purpose="ball relay on paper half-pipes"),
    shot("m1639f1b0", 30.0, 4, **tr("whip", 0.15), sfx=WHIP),
    tall("m2a07ecbe", 40.0, 4),
    shot("m362258ad", 40.0, 4, **tr("whip", 0.15), sfx=WHIP),
    shot("m5fd57b03", 100.0, 4),
    photo("m309bb746", 2, zoom=1.0, zoom_to=1.1, **tr("flash", 0.12)),
    photo("mc8bdcbbf", 2, zoom=1.1, zoom_to=1.0),
    shot("m1639f1b0", 100.0, 4, **tr("whip", 0.15), sfx=WHIP),
    photo("m7c5ac0c7", 4, zoom=1.0, zoom_to=1.12),
])
# 10. IN THEIR OWN WORDS
section("break", "quotes", [gfx("quotes", 16, **tr("dissolve", 0.4), sfx=SOFT + [sfx("pop", 4 * B, -14), sfx("pop-2", 8 * B, -14), sfx("pop-3", 12 * B, -14)])])
section("break", "the-wins", [
    photo("m6fdaeb71", 4, zoom=1.0, zoom_to=1.08, **tr("dissolve", 0.3), purpose="prize moment"),
    photo("m0af86dae", 4, zoom=1.08, zoom_to=1.0),
    photo("m4fe34806", 2, fit="blur"),
    photo("m57cbeea9", 2, fit="blur"),
    photo("m6e274bc2", 4, zoom=1.0, zoom_to=1.1, sfx=[sfx("riser", 0.0, -13, 1.9)]),
])
leaks.append({"at": t_now(), "opacity": 0.75})
# 11. FINALE: the TSOKL chant
section("drop", "finale", [
    talk("mac742461", 0.0, 14, [cap("T-S-O-K-L!", 0.1, 1.9)], gain=3, **tr("flash", 0.15), sfx=[IMPACT], music_cue="drop",
         overlay=[ov("CONNECT. LEARN. THRIVE.", "kinetic", 2.2, 4.5, highlight=["THRIVE."])], purpose="group photo chant"),
    shot("m8e9e4d6c", 0.2, 2),
    photo("m42ad2938", 4, zoom=1.0, zoom_to=1.1, **tr("whip", 0.15), sfx=WHIP),
    shot("me081b9e0", 2.0, 4),
])
leaks.append({"at": t_now(), "opacity": 0.9})
section("sting", "end", [gfx("end", 12, **tr("flash", 0.12), sfx=[sfx("impact-bass-2", -0.36, -4), sfx("sparkle", 0.4, -10)])])

finish(S)
sb = {"format": "landscape", "fps": 30, "brand": BRAND, "captions": {"enabled": True, "max_words": 5, "size": 56}, "loudness": -14,
      "music": {"track": "shell-thrive-day", "start": 0, "gain_db": -10, "fade_out": 0.6, "duck_threshold": 0.015, "duck_ratio": 12},
      "leaks": leaks, "shots": S}
out = Path(sys.argv[1])
json.dump(sb, open(out / "sb-landscape.json", "w"), indent=1)
json.dump({"bpm": 121, "seed": 47, "progression": "anthem", "transpose": 2, "title": "Thrive Day", "tail": 1.2,
           "sections": sections}, open(out / "music-plan.json", "w"), indent=1)
print(f"{len(S)} shots, {sum(s['bars'] for s in sections)} bars = {sum(s['bars'] for s in sections) * 4 * B:.1f}s")
