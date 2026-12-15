#!/usr/bin/env python3
"""Build base.mp4 (all footage + blurred card backgrounds), voice.wav and music.wav."""
import subprocess, json, os
M = '/tmp/claude-0/s/300595406091/scratchpad/master'
MICH = '/tmp/claude-0/s/300595406091/scratchpad/yt/vimeo_reel.mp4'
AND = f'{M}/andreas.mp4'
SCO = f'{M}/scott.mp4'
OUT = '/home/user/Adrian-Video-Creation-V1/projects/speaker-options-master/media'
T = f'{M}/clips'
os.makedirs(T, exist_ok=True)

NORM = {
    MICH: 'scale=1920:1080,fps=30',
    AND: 'scale=1920:1080,fps=30',
    SCO: 'delogo=x=1736:y=46:w=60:h=60,scale=2019:1080,crop=1920:1080:49:0,fps=30',
}
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
       '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2']

clips = []  # (path, dur, kind)

def run(cmd):
    subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)

def seg(src, a, b, audio=True, vol=1.0, vsrc=None, va=None):
    """Video from vsrc [va, va+dur] (default same as audio), audio from src [a,b]."""
    n = len(clips); p = f'{T}/c{n:02d}.mkv'; d = round(b - a, 3)
    vsrc = vsrc or src; va = a if va is None else va
    if audio:
        af = f'atrim={a}:{b},asetpts=PTS-STARTPTS,volume={vol},afade=t=in:d=0.04,afade=t=out:st={d-0.04}:d=0.04'
    else:
        af = f'anullsrc=r=48000:cl=stereo,atrim=0:{d}'
    vf = f'[0:v]trim={va}:{va+d},setpts=PTS-STARTPTS,{NORM[vsrc]}[v]'
    if audio:
        run(['ffmpeg', '-y', '-i', vsrc, '-i', src, '-filter_complex', f'{vf};[1:a]{af}[a]',
             '-map', '[v]', '-map', '[a]', '-t', str(d)] + ENC + [p])
    else:
        run(['ffmpeg', '-y', '-i', vsrc, '-filter_complex', f'{vf};{af}[a]',
             '-map', '[v]', '-map', '[a]', '-t', str(d)] + ENC + [p])
    clips.append((p, d))

def card(src, a, d):
    """Blurred, darkened slow background for a card."""
    n = len(clips); p = f'{T}/c{n:02d}.mkv'
    speed = 0.5  # slow motion background: uses d*0.5 seconds of source
    vf = (f'[0:v]trim={a}:{a+d*speed},setpts=(PTS-STARTPTS)/{speed},{NORM[src]},'
          f'boxblur=24:2,eq=brightness=-0.18:saturation=0.7[v];'
          f'anullsrc=r=48000:cl=stereo,atrim=0:{d}[a]')
    run(['ffmpeg', '-y', '-i', src, '-filter_complex', vf, '-map', '[v]', '-map', '[a]', '-t', str(d)] + ENC + [p])
    clips.append((p, d))

marks = {}
def mark(k):
    marks[k] = round(sum(d for _, d in clips), 3)

# ---- Opening
mark('open'); card(MICH, 64.4, 9.0)
# ---- Option 01 Michael
mark('m_intro'); card(MICH, 30.3, 7.0)
mark('m_foot')
seg(MICH, 0.20, 9.50)
seg(MICH, 30.25, 40.32)
seg(MICH, 64.40, 73.30)
seg(MICH, 110.90, 119.95)
mark('m_key'); card(MICH, 100.2, 8.0)
mark('m_fit'); card(MICH, 132.5, 11.0)
# ---- Option 02 Scott
mark('s_intro'); card(SCO, 51.0, 7.0)
mark('s_foot')
seg(SCO, 1.60, 4.40, vsrc=SCO, va=21.07)       # his voice over room B-roll
seg(SCO, 4.40, 12.40)                           # Scott on stage, in sync
for a, b in ((13.00, 13.83), (43.67, 45.03), (51.00, 55.87), (55.87, 57.33), (57.33, 58.17), (67.23, 70.80)):
    seg(SCO, a, b, vol=0.22)
mark('s_key'); card(SCO, 13.0, 8.0)
mark('s_fit'); card(SCO, 22.3, 11.0)
# ---- Option 03 Andreas
mark('a_intro'); card(AND, 15.3, 7.0)
mark('a_foot')
for a, b in ((0.95, 8.15), (15.30, 22.03), (29.50, 33.43), (36.40, 48.03)):
    seg(AND, a, b, audio=False)
mark('a_key'); card(AND, 22.1, 8.0)
mark('a_fit'); card(AND, 36.4, 11.0)
# ---- Choose
mark('choose'); card(AND, 0.95, 16.0)
mark('end')

with open(f'{T}/list.txt', 'w') as f:
    for p, _ in clips: f.write(f"file '{p}'\n")
run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', f'{T}/list.txt', '-c', 'copy', f'{T}/all.mkv'])
run(['ffmpeg', '-y', '-i', f'{T}/all.mkv', '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
     '-pix_fmt', 'yuv420p', '-g', '30', '-movflags', '+faststart', f'{OUT}/base.mp4'])
run(['ffmpeg', '-y', '-i', f'{T}/all.mkv', '-vn', '-c:a', 'pcm_s16le', f'{OUT}/voice.wav'])

# ---- Music bed with volume automation: loud on cards, low under speakers with audio, medium under Andreas
E = marks['end']
lv = [(0, marks['m_foot'], 0.55), (marks['m_foot'], marks['m_key'], 0.0), (marks['m_key'], marks['s_foot'], 0.5),
      (marks['s_foot'], marks['s_foot'] + 10.8, 0.0), (marks['s_foot'] + 10.8, marks['s_key'], 0.30),
      (marks['s_key'], E, 0.5)]
expr = str(lv[0][2]) + ''.join(f"+({lv[i][2]-lv[i-1][2]:.3f})*clip((t-{lv[i][0]})/0.8+0.5\\,0\\,1)" for i in range(1, len(lv)))
# Track is 148 s: start at 0, loop once if needed
run(['ffmpeg', '-y', '-stream_loop', '1', '-i', f'{M}/music/inspiring.mp3', '-af',
     f"atrim=0:{E},asetpts=PTS-STARTPTS,volume='{expr}':eval=frame,afade=t=in:d=0.6,afade=t=out:st={E-3}:d=3,"
     "aresample=48000", '-ac', '2', f'{OUT}/music.wav'])
json.dump(marks, open(f'{M}/marks.json', 'w'), indent=1)
print(json.dumps(marks))
