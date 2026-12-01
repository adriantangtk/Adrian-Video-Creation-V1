"""v002: speaking footage made audible (voice clean-up + deep ducking), bilingual captions on plausible lines,
Served Twice infographic, new 116 BPM score."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, "/home/user/Adrian-Video-Creation-V1/clients/kpj-healthcare/projects/care-in-action-2026-11-27/work")
import make_storyboards_v2 as base

B = 60 / 116
base.B = B
from make_storyboards_v2 import shot, tr, ov, sfx, finish, WHIP, SOFT

base.DUR.clear()
base.DUR.update({p.name: json.load(open(p / "index.json"))["probe"].get("duration", 0) for p in (ROOT / "index").iterdir() if (p / "index.json").exists()})
BRAND = {"accent": "#E3C27A", "text": "#FFFFFF", "box": "#2E3A24", "font": "Inter"}
GF = {"title": "mdb3a8d5c", "great": "m67d2d700", "served": "mbf87bd89", "end": "m306e183c", "g_flip": "m434ed79e", "g_role": "m31f3d087"}
IMPACT = sfx("impact-bass-2", 0.0, -7)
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


def talk(mid, tin, beats, caps=None, gain=4, **k):
    """A speaking moment: cleaned voice, loud enough to hear, music ducked under it."""
    return shot(mid, tin, beats, audio_gain_db=gain, speech=True, voice_fx=True, captions=caps or "none", **k)


def cap(text, tr_, start, end):
    return {"text": text, "translation": tr_, "start": start, "end": end}


def t_now():
    return sum(s["bars"] for s in sections) * 4 * B


leaks.append({"at": 0.0, "opacity": 0.3})
section("drop", "cold-open", [
    shot("m7126585e", 8.0, 2, purpose="hook: table laughter", sfx=[IMPACT], overlay=[ov("GREAT SERVICE.", "hook", 0.05, 1.0, highlight=["GREAT"])]),
    shot("mf9180654", 2.0, 2, **tr("whip", 0.15), sfx=WHIP, purpose="hook: role-play laughter"),
    talk("m4913055c", 22.0, 4, [cap("Ada energy transfer tak?", "Any energy transfer?", 0.0, 2.0)], purpose="hook: icebreaker question"),
    photo("m4a6cbccf", 2, zoom=1.1, zoom_to=1.0, **tr("flash", 0.12), overlay=[ov("OUR WAY.", "hook", 0.05, 1.0, highlight=["OUR WAY."])]),
    shot("mfdcdb4ac", 3.0, 2, **tr("whip", 0.15), sfx=WHIP),
    photo("m8eb97ae1", 2, zoom=1.0, zoom_to=1.12),
    photo("m8356f2ad", 2, zoom=1.12, zoom_to=1.0, **tr("zoom", 0.2), sfx=SOFT),
])
leaks.append({"at": t_now(), "opacity": 0.6})
section("sting", "title", [gfx("title", 8, **tr("flash", 0.15), sfx=[IMPACT])])
section("intro", "the-room", [
    shot("m17ea4875", 2.0, 4, focus=[0.5, 0.5], focus_to=[0.6, 0.5], **tr("dissolve", 0.4), purpose="the ballroom"),
    photo("maa01bda0", 2, zoom=1.0, zoom_to=1.08),
    talk("m0c0948d1", 0.15, 6, gain=9, purpose="speaker at the front (man in black) talking about food quality; Malay, not captioned: transcript unreliable"),
    photo("m0b1a6085", 4, zoom=1.08, zoom_to=1.0),
])
section("break", "icebreaker", [
    talk("m4913055c", 0.2, 8, [cap("Jalan, jalan, jalan…", "Walk, walk, walk…", 0.0, 3.9)], **tr("whip", 0.2), sfx=WHIP, purpose="icebreaker: walk"),
    talk("m4913055c", 15.1, 4, [cap("Jumpa setiap orang.", "Meet everyone.", 0.0, 1.95)], purpose="icebreaker: meet everyone"),
    shot("m86674e20", 6.0, 4, purpose="mingling"),
])
section("intro", "great-method", [gfx("great", 12, **tr("slide", 0.3), sfx=WHIP + [sfx("pop", 3 * B), sfx("pop-2", 4.5 * B), sfx("pop-3", 6 * B), sfx("pop-4", 7.5 * B), sfx("sparkle", 9 * B, -12)])])
section("intro", "served-twice", [gfx("served", 12, **tr("slide", 0.3), sfx=SOFT + [sfx("pop", 3 * B), sfx("pop-2", 5 * B), sfx("pop-3", 7 * B)])])
section("break", "role-plays", [
    talk("mc4b6cd40", 0.2, 8, [cap("Jadi, kita baru masuk kerja pagi-pagi jam 7,", "So, we've just started work early in the morning, at 7,", 0.0, 2.6),
                                cap("jam 7 atau 8?", "7 or 8?", 2.6, 3.9)], **tr("whip", 0.2), sfx=WHIP, purpose="role-play opener"),
    talk("m3427e8ad", 0.1, 4, [cap("Selamat pagi!", "Good morning!", 0.03, 1.9)], gain=13, zoom=1.15, zoom_to=1.22, focus=[0.45, 0.5], purpose="the greeting"),
    shot(GF["g_role"], 0, 4, gfx=True, sfx=[sfx("pop", 0.0), sfx("pop-2", 0.12), sfx("pop-3", 0.24)]),
])
section("build", "role-plays-2", [shot("mf9180654", 0.5, 4), shot("m4b5ddff5", 4.0, 4, sfx=[sfx("riser", 1.0, -14, 1.0)])])
leaks.append({"at": t_now(), "opacity": 0.55})
section("drop", "team-work", [
    shot("m7126585e", 0.5, 4, **tr("flash", 0.12), sfx=[IMPACT], music_cue="drop"),
    shot("m5d167318", 0.2, 2), shot("m49e108ec", 4.0, 4, focus=[0.5, 0.45]), shot("m864697a8", 4.0, 2),
    photo("m99ac1165", 2, zoom=1.0, zoom_to=1.1), photo("mcf9ea96d", 2, zoom=1.1, zoom_to=1.0),
    shot("m3837f669", 10.0, 4, **tr("whip", 0.2), sfx=WHIP), shot("m4913055c", 40.0, 4, focus=[0.5, 0.45]),
    shot(GF["g_flip"], 0, 4, gfx=True, sfx=[sfx("pop", 0.0), sfx("pop-2", 0.12), sfx("pop-3", 0.24)],
         overlay=[ov("Every team, its own playbook", "callout", 0.15, 1.75, anim="slide", pos=[960, 960])]),
    photo("m8eb97ae1", 4, zoom=1.0, zoom_to=1.12),
])
section("break", "presenting", [
    talk("m3e590af4", 0.2, 8, gain=6, **tr("dissolve", 0.4), purpose="presenting at the front (not captioned: words unclear)"),
    photo("mcbf98eb2", 8, zoom=1.05, zoom_to=1.3, focus=[0.5, 0.15], focus_to=[0.5, 0.5],
          overlay=[ov("In their own words", "callout", 0.3, 2.5, anim="slide", pos=[960, 960])]),
])
section("lift", "presentations", [photo("md085d7dd", 2), photo("ma74cbabb", 2), photo("m7538bb5c", 2),
                                   photo("m10baa9f6", 2, sfx=[sfx("riser", 0.0, -14, 1.0)])])
leaks.append({"at": t_now(), "opacity": 0.7})
section("drop", "finale", [
    photo("m8356f2ad", 4, zoom=1.15, zoom_to=1.0, **tr("flash", 0.15), sfx=[IMPACT],
          overlay=[ov("GREAT SERVICE. OUR WAY.", "kinetic", 0.1, 1.95, highlight=["OUR WAY."])]),
    photo("mec6580ed", 2, zoom=1.0, zoom_to=1.0), photo("ma9ae4c0a", 2, zoom=1.0, zoom_to=1.0),
    shot("mfdcdb4ac", 0.5, 4), shot("m7126585e", 16.0, 4),
])
leaks.append({"at": t_now(), "opacity": 0.9})
section("sting", "end", [gfx("end", 12, **tr("flash", 0.12), sfx=[sfx("impact-bass-2", -0.36, -4), sfx("sparkle", 0.4, -10)])])

finish(S)
sb = {"format": "landscape", "fps": 30, "brand": BRAND, "captions": {"enabled": True, "max_words": 4, "size": 58}, "loudness": -14,
      "music": {"track": "amah-great-service-v2", "start": 0, "gain_db": -10, "fade_out": 0.6, "duck_threshold": 0.015, "duck_ratio": 12},
      "leaks": leaks, "shots": S}
out = Path(sys.argv[1])
json.dump(sb, open(out / "sb2-landscape.json", "w"), indent=1)
json.dump({"bpm": 116, "seed": 31, "progression": "pop", "transpose": 3, "title": "Great Service, Our Way (v2)", "tail": 1.2,
           "sections": sections}, open(out / "music-plan-v2.json", "w"), indent=1)
print(f"{len(S)} shots, {sum(s['bars'] for s in sections)} bars = {sum(s['bars'] for s in sections) * 4 * B:.1f}s")
