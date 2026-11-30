#!/usr/bin/env python3
"""Assemble a trilingual cut of the Thriving Talents long video (landscape).

Scenes rotate English -> Malay -> Mandarin. Picture for each scene is cut from that language's
finished render; the soundtrack is rebuilt so the music bed runs continuously: the voice of each
scene comes from that language's voice.wav, sound effects are taken from that language's
index.html (shifted to the new timeline), and the music plays straight through.

Usage: python3 trilingual.py <en.mp4> <ms.mp4> <zh.mp4> <out.mp4>
"""
import json, re, subprocess, sys, pathlib, tempfile

here = pathlib.Path(__file__).resolve().parent
proj = here.parent
renders = dict(zip(['en', 'ms', 'zh'], sys.argv[1:4]))
out = pathlib.Path(sys.argv[4]).resolve()
dirs = {'en': proj / 'thriving-talents-long-16x9', 'ms': proj / 'thriving-talents-long-16x9-ms', 'zh': proj / 'thriving-talents-long-16x9-zh'}
LEAD = 0.10  # cut a little before the first word of each scene, inside the pause

def scenes(lang):
    args = ['node', str(here / 'build.cjs'), 'h'] + ([] if lang == 'en' else [lang])
    txt = subprocess.run(args, capture_output=True, text=True, check=True).stdout
    return [(m[1], float(m[2]), float(m[3])) for m in re.finditer(r'^\s+(\w+)\s+([\d.]+)-([\d.]+)', txt, re.M)]

S = {l: scenes(l) for l in renders}
ids = [s[0] for s in S['en']]
order = ['en', 'ms', 'zh']
plan, t = [], 0.0
for k, sid in enumerate(ids):
    lang = order[k % 3]
    if sid == 'end': lang = plan[-1]['lang']  # call to action + end card form one closing scene (English)
    _, s, e = S[lang][k]
    a = 0.0 if k == 0 else s - LEAD
    b = e if k == len(ids) - 1 else S[lang][k + 1][1] - LEAD
    plan.append(dict(id=sid, lang=lang, a=a, b=b, t=t))
    t += b - a
total = t
for p in plan:
    print(f"{p['id']:6} {p['lang']}  src {p['a']:6.2f}-{p['b']:6.2f}  -> out {p['t']:6.2f}")
print(f'total {total:.2f}s')

tmp = pathlib.Path(tempfile.mkdtemp())
# ---- picture: frame-accurate cuts, then concat
lst = []
for i, p in enumerate(plan):
    seg = tmp / f'v{i:02d}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', renders[p['lang']], '-ss', f"{p['a']:.3f}", '-to', f"{p['b']:.3f}",
                    '-an', '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', str(seg)], check=True)
    lst.append(f"file '{seg}'")
(tmp / 'list.txt').write_text('\n'.join(lst))
video = tmp / 'video.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(tmp / 'list.txt'), '-c', 'copy', str(video)], check=True)

# ---- sound: voice segments + shifted sfx + continuous music, sfx/music ducked under the voice
inputs, filt, voice, fx = ['-i', str(video)], [], [], []
def add_input(path):
    inputs.extend(['-i', str(path)]); return len(inputs) // 2 - 1
for i, p in enumerate(plan):
    k = add_input(dirs[p['lang']] / 'media/voice.wav')
    ms = round(p['t'] * 1000)
    filt.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim={p['a']:.3f}:{p['b']:.3f},asetpts=PTS-STARTPTS,"
                f"afade=t=in:d=0.02,afade=t=out:st={max(0, p['b'] - p['a'] - 0.03):.3f}:d=0.03,adelay={ms}|{ms}[v{i}]")
    voice.append(f'[v{i}]')
    html = (dirs[p['lang']] / 'index.html').read_text(encoding='utf-8')
    for m in re.finditer(r'<audio id="fx\d+" src="([^"]+)" data-start="([\d.]+)" data-volume="([\d.]+)" data-duration="([\d.]+)"', html):
        src, st, vol, du = m[1], float(m[2]), float(m[3]), float(m[4])
        if not (p['a'] - 0.5 <= st < p['b'] - 0.5): continue   # transition whooshes start ~0.45 s before a cut
        if i == 0 and st > p['b']: continue
        k = add_input(dirs[p['lang']] / src)
        at = round((p['t'] + st - p['a']) * 1000)
        if at < 0: continue
        filt.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{du},afade=t=out:st={max(0, du - 0.06):.3f}:d=0.06,"
                    f"adelay={at}|{at},volume={vol}[f{len(fx)}]")
        fx.append(f'[f{len(fx)}]')
k = add_input(dirs['en'] / 'media/music.wav')
filt.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total:.3f},afade=t=out:st={total - 2.5:.3f}:d=2.5,volume=0.22[mus]")
fx.append('[mus]')
filt.append(f"{''.join(voice)}amix=inputs={len(voice)}:normalize=0:duration=longest,apad,atrim=0:{total:.3f}[vbus]")
filt.append(f"{''.join(fx)}amix=inputs={len(fx)}:normalize=0:duration=longest,apad,atrim=0:{total:.3f}[fxraw]")
filt.append('[vbus]asplit=2[vmix][vkey]')
filt.append('[fxraw][vkey]sidechaincompress=threshold=0.18:ratio=2:attack=5:release=160:makeup=1[fxbus]')
filt.append('[vmix][fxbus]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.93:attack=3:release=60:level=disabled[aout]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(filt), '-map', '0:v', '-map', '[aout]',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(out)], check=True)
print('done', out)
