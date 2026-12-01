#!/usr/bin/env python3
"""Post-production for a HeyGen Digital Twin episode (FFmpeg + libass, no browser).

  python3 tools/post.py TT-DB-S01E01 --video media/raw.mp4 --srt media/raw.srt [--draft]

Reads episodes/<id>/post.json:
  {"keywords": [{"text": "THE 2-MINUTE RULE", "at": "two-minute rule", "hold": 2.2}, ...],
   "end_cta": "Follow for practical workplace insights"}
and writes exports/<id>.mp4 (repo root) with:
  - burned-in captions, 2-4 words per line, in the lower safe zone
  - animated keyword cards in the upper safe zone, each with a soft whoosh
  - a 2.5 s branded end card
  - loudness normalised to -14 LUFS, H.264 sized for mobile
Brand colours come from BRAND below (placeholders until brand.md has real values).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

TT = Path(__file__).resolve().parent.parent
REPO = TT.parent
BRAND = {"box": "&H00402A13", "accent": "&H0000A9F2", "white": "&H00FFFFFF",  # ASS colours are &HAABBGGRR
         "end_bg": "0x132A40", "end_accent": "0xF2A900"}
FONT = "Inter"
SFX = REPO / "kit" / "sfx" / "sx-whoosh-soft.wav"
END_SECONDS = 2.5


def ts(s):
    h, rem = divmod(max(s, 0), 3600)
    m, sec = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{sec:05.2f}"


def parse_srt(path):
    cues = []
    for block in re.split(r"\n\s*\n", Path(path).read_text(encoding="utf-8-sig").strip()):
        lines = block.strip().splitlines()
        t = next((l for l in lines if "-->" in l), None)
        if not t:
            continue
        a, b = [x.strip().replace(",", ".") for x in t.split("-->")]
        to_s = lambda x: sum(float(p) * m for p, m in zip(x.split(":"), (3600, 60, 1)))
        text = " ".join(l for l in lines[lines.index(t) + 1:]).strip()
        if text:
            cues.append((to_s(a), to_s(b), text))
    return cues


def words_with_times(cues):
    """Spread each cue's duration over its words in proportion to their length."""
    out = []
    for a, b, text in cues:
        ws = text.split()
        weights = [len(w) + 2 for w in ws]
        total, t = sum(weights), a
        for w, wt in zip(ws, weights):
            d = (b - a) * wt / total
            out.append([w, t, t + d])
            t += d
    return out


def caption_lines(words, max_words=4, max_chars=22):
    lines, cur = [], []
    for w in words:
        cur.append(w)
        text = " ".join(x[0] for x in cur)
        sentence_end = re.search(r"[.?!]$", w[0])
        comma = w[0].endswith(",") and len(cur) >= 2
        if len(cur) >= max_words or len(text) >= max_chars or sentence_end or comma:
            lines.append(cur)
            cur = []
    if cur:
        lines.append(cur)
    return [(" ".join(x[0] for x in l), l[0][1], l[-1][2]) for l in lines]


def find_time(words, phrase):
    target = re.sub(r"[^a-z0-9 ]", "", phrase.lower()).split()
    flat = [re.sub(r"[^a-z0-9]", "", w[0].lower()) for w in words]
    for i in range(len(flat) - len(target) + 1):
        if flat[i:i + len(target)] == target:
            return words[i][1]
    sys.exit(f"Keyword anchor not found in captions: '{phrase}'")


def build_ass(words, keywords, out):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{FONT},66,{BRAND['white']},{BRAND['white']},{BRAND['box']},&H64000000,-1,0,0,0,100,100,0,0,3,18,0,2,80,80,420,1
Style: Key,{FONT},70,{BRAND['accent']},{BRAND['accent']},{BRAND['box']},&H00000000,-1,0,0,0,100,100,1,0,3,26,0,2,80,80,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for text, a, b in caption_lines(words):
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{text}")
    times = []
    for k in keywords:
        t = find_time(words, k["at"])
        hold = k.get("hold", 2.2)
        times.append(t)
        anim = r"{\fad(120,180)\t(0,160,\fscx104\fscy104)\t(160,300,\fscx100\fscy100)}"
        ev.append(f"Dialogue: 1,{ts(t)},{ts(t + hold)},Key,,0,0,0,,{anim}{k['text']}")
    Path(out).write_text(head + "\n".join(ev) + "\n", encoding="utf-8")
    return times


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("episode_id")
    p.add_argument("--video", required=True)
    p.add_argument("--srt", required=True)
    p.add_argument("--draft", action="store_true")
    a = p.parse_args()

    cfg = json.loads((TT / "episodes" / a.episode_id / "post.json").read_text(encoding="utf-8"))
    work = TT / "episodes" / a.episode_id / "media"
    work.mkdir(exist_ok=True)
    words = words_with_times(parse_srt(a.srt))
    ass = work / "captions.ass"
    key_times = build_ass(words, cfg["keywords"], ass)

    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", a.video]).decode().strip())
    crf = "30" if a.draft else "21"
    out = REPO / "exports" / f"{a.episode_id}{'-draft' if a.draft else ''}.mp4"

    # Main body: scale to 1080x1920, captions + keyword cards, whoosh under each card, loudnorm.
    body = work / "body.mp4"
    inputs = ["-i", a.video] + sum((["-i", str(SFX)] for _ in key_times), [])
    mix = "".join(f"[{i+1}:a]adelay={int(t*1000)}|{int(t*1000)},volume=0.22[s{i}];" for i, t in enumerate(key_times))
    amix_in = "[0:a]" + "".join(f"[s{i}]" for i in range(len(key_times)))
    fc = (f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,"
          f"ass={ass}[v];{mix}{amix_in}amix=inputs={len(key_times)+1}:normalize=0:duration=first,"
          f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    run(["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{dur:.3f}",
         "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-maxrate", "3M", "-bufsize", "6M", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", str(body)])

    # End card.
    end = work / "end.mp4"
    cta = cfg.get("end_cta", "Follow for practical workplace insights").replace("'", "’").replace(":", "\\:")
    dt = lambda text, size, y, color, f="Medium": (f"drawtext=fontfile=/usr/share/fonts/opentype/inter/Inter-{f}.otf:fontsize={size}:fontcolor={color}:text='{text}':"
                                       f"x=(w-text_w)/2:y={y}:alpha='min(1,t/0.4)'")
    vf = ",".join([dt("THRIVING TALENTS", 96, 820, BRAND["end_accent"], "Bold"),
                   "drawbox=x=340:y=950:w=400:h=8:color=" + BRAND["end_accent"] + ":t=fill",
                   dt(cta, 50, 1010, "white")])
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c={BRAND['end_bg']}:s=1080x1920:r=30:d={END_SECONDS}",
         "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo", "-t", str(END_SECONDS), "-vf", vf,
         "-c:v", "libx264", "-crf", crf, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", str(end)])

    lst = work / "concat.txt"
    lst.write_text(f"file '{body}'\nfile '{end}'\n")
    out.parent.mkdir(exist_ok=True)
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(out)])
    size = out.stat().st_size / 1e6
    print(f"{out.relative_to(REPO)}  {dur + END_SECONDS:.1f} s  {size:.1f} MB")


if __name__ == "__main__":
    main()
