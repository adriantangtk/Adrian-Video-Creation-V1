#!/usr/bin/env bash
# Prepare a dubbed avatar clip for a language build.
# Usage: bash dub-prep.sh <lang> <webm-url> <srt-url>
# Writes ../thriving-talents-long-16x9-<lang>/media/{avatar.webm,voice.wav,cues.json}
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
lang="$1"; url="$2"; srt="$3"
dir="$here/../thriving-talents-long-16x9-$lang/media"
mkdir -p "$dir"
rm -f "$dir/avatar.webm" "$dir/voice.wav"   # these were hard links to the English files
curl -sSL -o "$dir/avatar_raw.webm" "$url"
curl -sSL -o "$dir/captions.srt" "$srt"
ffmpeg -v error -y -i "$dir/avatar_raw.webm" -vn -af loudnorm=I=-15:TP=-1.5 -ar 48000 "$dir/voice.wav"
ffmpeg -v error -y -c:v libvpx-vp9 -i "$dir/avatar_raw.webm" -an -r 30 -c:v libvpx-vp9 -pix_fmt yuva420p \
  -auto-alt-ref 0 -g 10 -crf 32 -b:v 0 -deadline realtime -cpu-used 6 -row-mt 1 "$dir/avatar.webm"
python3 - "$dir/captions.srt" "$dir/cues.json" <<'EOF'
import json, re, sys
txt = open(sys.argv[1], encoding='utf-8-sig').read().replace('\r', '')
ts = lambda h, m, s, ms: int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
cues = []
for block in re.split(r'\n\s*\n', txt.strip()):
    lines = block.split('\n')
    m = next((re.match(r'(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)', l) for l in lines if '-->' in l), None)
    if not m: continue
    i = next(k for k, l in enumerate(lines) if '-->' in l)
    cues.append({'s': ts(*m.groups()[:4]), 'e': ts(*m.groups()[4:]), 'text': ' '.join(lines[i + 1:]).strip()})
json.dump(cues, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
print(len(cues), 'cues, ends', cues[-1]['e'])
EOF
ffprobe -v error -show_entries format=duration -of csv=p=0 "$dir/avatar.webm"
