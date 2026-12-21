"""Reusable looks: multi-panel grid montages (registered as clips) and warm light-leak bursts (screen-blended by render)."""
import json
from pathlib import Path
from .common import active_project, rj, run, die, FORMATS, short_hash, now

LAYOUTS = {  # name: list of (x, y, w, h) as fractions of the frame
    "2x1": [(0, 0, .5, 1), (.5, 0, .5, 1)],
    "3x1": [(0, 0, 1 / 3, 1), (1 / 3, 0, 1 / 3, 1), (2 / 3, 0, 1 / 3, 1)],
    "2x2": [(0, 0, .5, .5), (.5, 0, .5, .5), (0, .5, .5, .5), (.5, .5, .5, .5)],
    "1+2": [(0, 0, .6, 1), (.6, 0, .4, .5), (.6, .5, .4, .5)],
    "4x1": [(i / 4, .1, 1 / 4, .8) for i in range(4)],  # four portrait panels (e.g. one per team), room for labels
}


def cmd_grid(a):
    """Build a synced multi-panel montage clip from footage and register it in the manifest (as a video clip)."""
    from .store import cmd_add_file
    import argparse
    pr = active_project(a.project)
    man = pr.manifest()
    W, H = FORMATS[a.format]
    boxes = LAYOUTS[a.layout]
    cells = []
    for c in a.cells:
        mid, tin = c.split(":")[0], float(c.split(":")[1]) if ":" in c else 0.0
        e = man["media"].get(mid) or die(f"unknown id {mid}")
        cells.append((e, tin))
    if len(cells) != len(boxes):
        die(f"layout {a.layout} needs {len(boxes)} cells")
    g = a.gap
    inputs, graph = [], [f"color=c={a.bg}:s={W}x{H}:r={a.fps}:d={a.dur:.3f}[base]"]
    cur = "[base]"
    for i, ((e, tin), (fx, fy, fw, fh)) in enumerate(zip(cells, boxes)):
        bw, bh = int(W * fw) - g, int(H * fh) - g
        bw, bh = bw - bw % 2, bh - bh % 2
        x, y = int(W * fx) + g // 2, int(H * fy) + g // 2
        src = pr.local_file(e)
        if e["kind"] == "photo":
            inputs += ["-loop", "1", "-framerate", str(a.fps), "-t", f"{a.dur:.3f}", "-i", str(src)]
        else:
            inputs += ["-ss", f"{tin:.3f}", "-t", f"{a.dur + 0.2:.3f}", "-i", str(src)]
        delay = i * a.stagger
        graph.append(f"[{i}:v]setpts=PTS-STARTPTS,scale={bw}:{bh}:force_original_aspect_ratio=increase:flags=lanczos,"
                     f"crop={bw}:{bh},fps={a.fps},{a.grade + ',' if a.grade else ''}format=yuva420p,"
                     f"fade=t=in:st={delay:.3f}:d=0.25:alpha=1[c{i}]")
        graph.append(f"{cur}[c{i}]overlay={x}:{y}:shortest=0:eof_action=repeat[o{i}]")
        cur = f"[o{i}]"
    graph.append(f"{cur}format=yuv420p,trim=0:{a.dur:.3f}[v]")
    out = pr.p("graphics", "renders", f"{a.name}.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-v", "error", "-nostdin", "-y", *inputs, "-f", "lavfi", "-t", f"{a.dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
         "-filter_complex", ";".join(graph), "-map", "[v]", "-map", f"{len(cells)}:a", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast",
         "-c:a", "aac", "-shortest", str(out)])
    cmd_add_file(argparse.Namespace(project=a.project, file=str(out)))
    print(f"grid {a.name}: {a.layout} {a.dur:.2f}s -> {out}")


def leak_burst(path, W=480, H=270, fps=30, dur=1.2, seed=3):
    """A warm light-leak burst on black (soft moving blobs), small and upscaled at use: screen-blend friendly."""
    import numpy as np
    rng = np.random.default_rng(seed)
    n = int(dur * fps)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    blobs = [(rng.uniform(-.2, .5) * W, rng.uniform(0, 1) * H, rng.uniform(.25, .5) * W, c)
             for c in ([1.0, .55, .15], [1.0, .35, .2], [1.0, .8, .45])]
    frames = []
    for i in range(n):
        t = i / (n - 1)
        env = np.sin(np.pi * t) ** 1.5
        img = np.zeros((H, W, 3), np.float32)
        for k, (bx, by, r, c) in enumerate(blobs):
            cx = bx + t * W * (0.6 + 0.2 * k)
            g = np.exp(-(((xx - cx) ** 2 + (yy - by) ** 2) / (2 * r * r)))
            img += g[..., None] * np.array(c, np.float32)
        frames.append((np.clip(img * env * 1.1, 0, 1) * 255).astype(np.uint8))
    raw = b"".join(f.tobytes() for f in frames)
    import subprocess
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                    "-vf", "gblur=sigma=6", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(path)], input=raw, check=True)
    return path
