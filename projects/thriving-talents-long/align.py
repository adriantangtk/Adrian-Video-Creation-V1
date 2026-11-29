# Align the approved script words to whisper word timings, so captions use the
# proofread script text with real timing.  Usage: python3 align.py
import json, re, difflib, pathlib
here = pathlib.Path(__file__).parent
script = (here / 'script.txt').read_text().split()
raw = json.loads((here / 'media/transcript.json').read_text())
ww = [(w['text'].strip(), float(w['start']), float(w['end'])) for w in raw if w['text'].strip()]

norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower().replace('5,000', '5000'))
a = [norm(w) for w in script]
b = [norm(w[0]) for w in ww]
times = [None] * len(script)
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
        for k in range(i2 - i1):
            times[i1 + k] = [ww[j1 + k][1], ww[j1 + k][2]]
    elif tag == 'replace' and j2 > j1:  # spread script words across the whisper span
        s, e = ww[j1][1], ww[j2 - 1][2]
        n = i2 - i1
        for k in range(n):
            times[i1 + k] = [s + (e - s) * k / n, s + (e - s) * (k + 1) / n]
# fill gaps by interpolation
for i, t in enumerate(times):
    if t is None:
        prev = next((times[j] for j in range(i - 1, -1, -1) if times[j]), [0, 0])
        nxt = next((times[j] for j in range(i + 1, len(times)) if times[j]), [prev[1] + .3, prev[1] + .6])
        times[i] = [prev[1], max(prev[1] + .05, nxt[0])]
out = [{'text': w, 'start': round(t[0], 3), 'end': round(t[1], 3)} for w, t in zip(script, times)]
(here / 'media/words.json').write_text(json.dumps(out, indent=0))
matched = sum(1 for x in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks() for _ in range(x.size))
print(f'{len(script)} script words, {len(ww)} whisper words, {matched} matched; last word ends {out[-1]["end"]}s')
