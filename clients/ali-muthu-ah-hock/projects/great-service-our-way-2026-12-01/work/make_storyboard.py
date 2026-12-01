"""Ali, Muthu & Ah Hock: Great Service, Our Way (1 Dec 2026). Landscape highlight, 124 BPM, sections in whole bars.
Reuses the house shot/transition helpers (KPJ v2 generator) with this project's clip durations."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, "/home/user/Adrian-Video-Creation-V1/clients/kpj-healthcare/projects/care-in-action-2026-11-27/work")
import make_storyboards_v2 as base
from make_storyboards_v2 import shot, tr, ov, sfx, finish, B, WHIP, SOFT

base.DUR.clear()
base.DUR.update({p.name: json.load(open(p / "index.json"))["probe"].get("duration", 0) for p in (ROOT / "index").iterdir() if (p / "index.json").exists()})
BRAND = {"accent": "#E3C27A", "text": "#FFFFFF", "box": "#2E3A24", "font": "Inter"}
GF = {"title": "m7578fb31", "great": "m66a25962", "end": "m8e13eb35", "g_flip": "m434ed79e", "g_role": "m31f3d087"}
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


def t_now():
    return sum(s["bars"] for s in sections) * 4 * B


leaks.append({"at": 0.0, "opacity": 0.3})
section("drop", "cold-open", [
    shot("m7126585e", 8.0, 2, purpose="hook: table laughter", sfx=[IMPACT], overlay=[ov("GREAT SERVICE.", "hook", 0.05, 1.85, highlight=["GREAT"])]),
    shot("mf9180654", 2.0, 2, purpose="hook: role-play laughter", **tr("whip", 0.15), sfx=WHIP),
    photo("m3fce1ca0", 2, zoom=1.0, zoom_to=1.1, purpose="hook: facilitator with mic"),
    shot("m4b5ddff5", 2.0, 2, purpose="hook: role-play", **tr("flash", 0.12)),
    photo("m4a6cbccf", 2, zoom=1.1, zoom_to=1.0, purpose="hook: team presents", overlay=[ov("OUR WAY.", "hook", 0.05, 1.85, highlight=["OUR WAY."])]),
    shot("mfdcdb4ac", 3.0, 2, purpose="hook: front-of-room energy", **tr("whip", 0.15), sfx=WHIP),
    photo("m8eb97ae1", 2, zoom=1.0, zoom_to=1.12, purpose="hook: sticky-note wall"),
    photo("m8356f2ad", 2, zoom=1.12, zoom_to=1.0, purpose="hook: everyone", **tr("zoom", 0.2), sfx=SOFT),
])
leaks.append({"at": t_now(), "opacity": 0.6})
section("sting", "title", [gfx("title", 8, **tr("flash", 0.15), sfx=[IMPACT])])
section("intro", "the-room", [
    shot("m17ea4875", 2.0, 4, focus=[0.5, 0.5], focus_to=[0.6, 0.5], **tr("dissolve", 0.4), purpose="the ballroom, full house"),
    photo("maa01bda0", 4, zoom=1.0, zoom_to=1.08, purpose="the room"),
    shot("m0c0948d1", 4.0, 4, purpose="facilitator at the front"),
    photo("m0b1a6085", 4, zoom=1.08, zoom_to=1.0, purpose="facilitator engaging the room"),
])
section("intro", "great-method", [gfx("great", 12, **tr("slide", 0.3), sfx=WHIP + [sfx("pop", 3 * B), sfx("pop-2", 4.5 * B), sfx("pop-3", 6 * B), sfx("pop-4", 7.5 * B), sfx("sparkle", 9 * B, -12)])])
section("build", "role-plays", [
    shot("m3427e8ad", 0.1, 4, zoom=1.15, zoom_to=1.22, focus=[0.45, 0.5], audio_gain_db=0, speech=True, **tr("whip", 0.2), sfx=WHIP,
         captions=[{"text": "Selamat pagi!", "translation": "Good morning!", "start": 0.05, "end": 1.9}], purpose="role-play: the greeting",
         dialogue="Selamat pagi! (machine transcript, verify)"),
    shot(GF["g_role"], 0, 4, gfx=True, purpose="grid: three role-plays", sfx=[sfx("pop", 0.0), sfx("pop-2", 0.12), sfx("pop-3", 0.24)]),
    shot("mc4b6cd40", 2.0, 4, purpose="role-play"), shot("m4b5ddff5", 4.0, 4, purpose="role-play, applause"),
])
leaks.append({"at": t_now(), "opacity": 0.55})
section("drop", "team-work", [
    shot("m7126585e", 0.5, 4, **tr("flash", 0.12), sfx=[IMPACT], purpose="tables laughing", music_cue="drop"),
    shot("m5d167318", 0.2, 2), shot("m49e108ec", 4.0, 4, focus=[0.5, 0.45], purpose="discussion"),
    shot("m864697a8", 4.0, 2, focus=[0.5, 0.5], purpose="writing ideas"),
    photo("m99ac1165", 2, zoom=1.0, zoom_to=1.1), photo("mcf9ea96d", 2, zoom=1.1, zoom_to=1.0),
    shot("m3837f669", 10.0, 4, **tr("whip", 0.2), sfx=WHIP, purpose="up on their feet"),
    shot("m4913055c", 10.0, 4, focus=[0.5, 0.45]),
    shot(GF["g_flip"], 0, 4, gfx=True, purpose="grid: team flipcharts", sfx=[sfx("pop", 0.0), sfx("pop-2", 0.12), sfx("pop-3", 0.24)],
         overlay=[ov("Every team, its own playbook", "callout", 0.15, 1.75, anim="slide", pos=[960, 960])]),
    photo("m8eb97ae1", 4, zoom=1.0, zoom_to=1.12, purpose="sticky-note wall"),
])
section("break", "playbook", [
    photo("mcbf98eb2", 8, zoom=1.05, zoom_to=1.3, focus=[0.5, 0.15], focus_to=[0.5, 0.5], **tr("dissolve", 0.4),
          purpose="GREET flipchart, in their own words", overlay=[ov("In their own words", "callout", 0.3, 2.5, anim="slide", pos=[960, 960])]),
    photo("md085d7dd", 4, zoom=1.0, zoom_to=1.08, purpose="team presents"), photo("ma74cbabb", 4, zoom=1.08, zoom_to=1.0, purpose="presenting under the GREAT slide"),
])
section("lift", "presentations", [
    photo("me4678b4b", 2, zoom=1.0, zoom_to=1.08), photo("mde0f4246", 2, zoom=1.08, zoom_to=1.0),
    photo("m7538bb5c", 2, zoom=1.0, zoom_to=1.08), photo("m10baa9f6", 2, zoom=1.08, zoom_to=1.0, sfx=[sfx("riser", 0.0, -14, 0.95)]),
])
leaks.append({"at": t_now(), "opacity": 0.7})
section("drop", "finale", [
    photo("m8356f2ad", 4, zoom=1.15, zoom_to=1.0, **tr("flash", 0.15), sfx=[IMPACT],
          overlay=[ov("GREAT SERVICE. OUR WAY.", "kinetic", 0.1, 1.85, highlight=["OUR WAY."])]),
    photo("mec6580ed", 2, zoom=1.0, zoom_to=1.0), photo("ma9ae4c0a", 2, zoom=1.0, zoom_to=1.0),
    shot("mfdcdb4ac", 0.5, 4, purpose="laughter"), shot("m7126585e", 16.0, 4, purpose="tables cheering"),
])
leaks.append({"at": t_now(), "opacity": 0.9})
section("sting", "end", [gfx("end", 12, **tr("flash", 0.12), sfx=[sfx("impact-bass-2", -0.36, -4), sfx("sparkle", 0.4, -10)])])

finish(S)
sb = {"format": "landscape", "fps": 30, "brand": BRAND, "captions": {"enabled": True, "max_words": 4, "size": 60}, "loudness": -14,
      "music": {"track": "amah-great-service", "start": 0, "gain_db": -9, "fade_out": 0.6, "duck_threshold": 0.03, "duck_ratio": 6},
      "leaks": leaks, "shots": S}
out = Path(sys.argv[1])
json.dump(sb, open(out / "sb-landscape.json", "w"), indent=1)
json.dump({"bpm": 124, "seed": 23, "title": "Great Service, Our Way", "tail": 1.2, "sections": sections}, open(out / "music-plan.json", "w"), indent=1)
print(f"{len(S)} shots, {sum(s['bars'] for s in sections)} bars = {sum(s['bars'] for s in sections) * 4 * B:.1f}s")
