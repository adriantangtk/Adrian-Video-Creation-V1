#!/usr/bin/env python3
"""Immersive composite: Adrian (transparent HeyGen webm) in front of the Thriving Talents office,
with scene clips that fade in behind him on the lines they illustrate.

  python3 tools/compose.py TT-DB-S01E01 --avatar media/avatar.webm --srt media/avatar.srt --out media/composite.mp4

episodes/<id>/post.json may hold:
  "scenes": [{"file": "media/scene-inbox.mp4", "from": "Here's what usually happens", "to": "There's a simple fix"}]
  "avatar": {"scale": 1.0, "x": 0, "y": 0}      # placement of the 1080x1920 avatar layer
  "background": "assets/tt-office.png", "bg_focus_x": 0.18   # 0 = left edge, 1 = right edge of the still
The output then goes through tools/post.py for captions, keyword cards and the end card.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from post import find_time, parse_srt, words_with_times  # noqa: E402

TT = Path(__file__).resolve().parent.parent
FADE = 0.4


def main():
    p = argparse.ArgumentParser()
    p.add_argument("episode_id")
    p.add_argument("--avatar", required=True)
    p.add_argument("--srt", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    ep = TT / "episodes" / a.episode_id
    cfg = json.loads((ep / "post.json").read_text(encoding="utf-8"))
    words = words_with_times(parse_srt(ep / a.srt if not Path(a.srt).is_absolute() else a.srt))
    avatar = ep / a.avatar if not Path(a.avatar).is_absolute() else Path(a.avatar)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", str(avatar)]).decode().strip())
    bg = TT / cfg.get("background", "assets/tt-office.png")
    fx = cfg.get("bg_focus_x", 0.18)
    av = {"scale": 1.0, "x": 0, "y": 0, **cfg.get("avatar", {})}

    inputs = ["-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", str(bg),
              "-c:v", "libvpx-vp9", "-i", str(avatar)]
    # Background still: cover 1080x1920, slow 4% push-in so it never looks frozen.
    f = [f"[0:v]scale=-2:2000,crop=1080*(1-0.04*t/{dur:.2f})*1.0:1920*(1-0.04*t/{dur:.2f}):"
         f"(iw-ow)*{fx}:(ih-oh)/2,scale=1080:1920,setsar=1,format=yuv420p[bg0]"]
    last = "bg0"
    for i, s in enumerate(cfg.get("scenes", [])):
        t0 = find_time(words, s["from"])
        t1 = find_time(words, s["to"]) if s.get("to") else t0 + s.get("hold", 6)
        inputs += ["-i", str(ep / s["file"])]
        idx = 2 + i
        f.append(f"[{idx}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,"
                 f"format=yuva420p,trim=duration={t1 - t0 + FADE:.3f},setpts=PTS-STARTPTS+{t0:.3f}/TB,"
                 f"fade=in:st={t0:.3f}:d={FADE}:alpha=1,fade=out:st={t1 - FADE:.3f}:d={FADE}:alpha=1[sc{i}]")
        f.append(f"[{last}][sc{i}]overlay=0:0:eof_action=pass[bg{i+1}]")
        last = f"bg{i+1}"
        print(f"scene {s['file']}: {t0:.1f}-{t1:.1f} s")
    f.append(f"[1:v]format=yuva420p,scale=iw*{av['scale']}:-2[av]")
    f.append(f"[{last}][av]overlay=x=(W-w)/2+{av['x']}:y=H-h+{av['y']}:shortest=1,format=yuv420p[v]")
    out = ep / a.out if not Path(a.out).is_absolute() else Path(a.out)
    cmd = ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(f), "-map", "[v]", "-map", "1:a",
           "-t", f"{dur:.3f}", "-r", "30", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2500:])
    print(f"{out}  {dur:.1f} s")


if __name__ == "__main__":
    main()
