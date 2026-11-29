// Builds index.html from media/words.json (whisper output) and the clip duration.
// Usage: node build.js <clipDurationSeconds>
const fs = require('fs');
const path = require('path');
const dir = __dirname;
const clipDur = +process.argv[2];
const END = 3.2; // end card length
const total = +(clipDur + END).toFixed(2);

// words: [{text,start,end}]
const raw = JSON.parse(fs.readFileSync(path.join(dir, 'media/words.json'), 'utf8'));
const words = (Array.isArray(raw) ? raw : raw.words || raw.segments.flatMap(s => s.words || []))
  .map(w => ({ t: (w.text || w.word).trim(), s: +w.start, e: +w.end }))
  .filter(w => w.t);

// group into 2-4 word caption chunks, break on punctuation
const groups = [];
let cur = [];
for (const w of words) {
  cur.push(w);
  const punct = /[.,!?]$/.test(w.t);
  if (punct || cur.length >= 3) { groups.push(cur); cur = []; }
}
if (cur.length) groups.push(cur);

const KEY = /^(toys|listened|phone|perfect|present|shows|up|dad)/i;
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const capHtml = groups.map((g, i) => {
  const s = g[0].s, e = (groups[i + 1] ? groups[i + 1][0].s : g[g.length - 1].e + 0.3);
  const inner = g.map(w => `<span class="${KEY.test(w.t) ? 'k' : ''}">${esc(w.t)}</span>`).join(' ');
  return `  <div class="cap clip" id="c${i}" data-start="${s.toFixed(2)}" data-duration="${Math.max(0.3, e - s).toFixed(2)}" data-track-index="${10 + (i % 2)}">${inner}</div>`;
}).join('\n');

// find timing of "present" for the big reveal
const pres = words.find(w => /^present/i.test(w.t));
const presT = pres ? pres.s : clipDur * 0.75;

const sfx = [
  ['w0', 'sx-whoosh-soft.wav', 0.0, 0.45, 1.0],
  ['ib', 'sx-impact-bass-2.wav', Math.max(0, 0.15 - 0.36 + 0.36), 0.6, 1.6],
  ['ip', 'sx-impact-bass-2.wav', Math.max(0, presT - 0.36), 0.55, 1.6],
  ['w1', 'sx-whoosh-soft.wav', clipDur - 0.15, 0.5, 1.0],
  ['p1', 'sx-pop.wav', clipDur + 0.35, 0.45, 0.5],
  ['sp', 'sx-sparkle.wav', clipDur + 0.9, 0.4, 1.5],
].map(([id, f, t, v, d]) => `  <audio id="${id}" src="sfx/${f}" data-start="${t.toFixed(2)}" data-duration="${d}" data-volume="${v}"></audio>`).join('\n');

const html = `<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="vendor/gsap.min.js"></script>
<style>
  @font-face { font-family: Inter; font-weight: 600; src: url(fonts/inter-latin-600-normal.woff2) format("woff2"); }
  @font-face { font-family: Inter; font-weight: 800; src: url(fonts/inter-latin-700-normal.woff2) format("woff2"); }
  @font-face { font-family: Newsreader; font-weight: 400; src: url(fonts/newsreader-latin-400-normal.woff2) format("woff2"); }
  :root { --bg:#0E0F13; --surface:#1A1C23; --text:#F5F3EE; --accent:#FF5A36; --accent2:#FFC23D; --muted:#8A8F9C; }
  * { margin:0; padding:0; box-sizing:border-box; }
  html, body { width:1080px; height:1920px; overflow:hidden; background:var(--bg); }
  #root { width:100%; height:100%; position:relative; font-family:Inter, Arial, sans-serif; color:var(--text); }
  #face { position:absolute; inset:0; width:1080px; height:1920px; object-fit:cover; }
  #shade { position:absolute; inset:0; background:
     linear-gradient(180deg, rgba(14,15,19,.55) 0%, rgba(14,15,19,0) 22%, rgba(14,15,19,0) 55%, rgba(14,15,19,.75) 100%); }
  #grain { position:absolute; inset:0; box-shadow: inset 0 0 220px rgba(0,0,0,.55); }
  .cap { position:absolute; left:60px; width:880px; top:1200px; text-align:center;
     font-weight:800; font-size:76px; line-height:1.08; letter-spacing:-0.02em;
     text-shadow:0 4px 18px rgba(0,0,0,.6); }
  .cap .k { color:var(--accent2); }
  #hook { position:absolute; left:60px; width:880px; top:300px; text-align:center; }
  #hook .l1 { font-family:Newsreader, serif; font-style:italic; font-size:62px; color:var(--text); opacity:.92; }
  #hook .l2 { font-weight:800; font-size:104px; letter-spacing:-0.03em; line-height:1; margin-top:14px; }
  #hook .bar { width:200px; height:10px; background:var(--accent); margin:26px auto 0; transform-origin:center; }
  #big { position:absolute; left:60px; width:880px; top:330px; text-align:center; }
  #big .a { font-family:Newsreader, serif; font-style:italic; font-size:70px; color:var(--muted); text-decoration:line-through; text-decoration-color:var(--accent); text-decoration-thickness:6px; }
  #big .b { font-weight:800; font-size:150px; letter-spacing:-0.04em; color:var(--accent); line-height:1; margin-top:10px; }
  #end { position:absolute; inset:0; background:var(--bg); display:flex; flex-direction:column; align-items:center; justify-content:center; }
  #end .q { font-family:Newsreader, serif; font-style:italic; font-size:64px; color:var(--muted); margin-bottom:60px; }
  #end .h { font-weight:800; font-size:110px; letter-spacing:-0.03em; }
  #end .u { width:420px; height:12px; background:var(--accent); margin:28px 0 34px; transform-origin:left center; }
  #end .f { font-weight:600; font-size:52px; color:var(--muted); }
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="${total}" data-fps="30" data-width="1080" data-height="1920">
  <video id="face" class="clip" src="media/avatar.mp4" muted playsinline data-start="0" data-duration="${clipDur}" data-track-index="0"></video>
  <div id="shade" class="clip" data-start="0" data-duration="${clipDur}" data-track-index="1"></div>
  <div id="grain" class="clip" data-start="0" data-duration="${clipDur}" data-track-index="2"></div>
  <div id="hook" class="clip" data-start="0" data-duration="3.4" data-track-index="3">
    <div class="l1">Nobody tells you this</div>
    <div class="l2">ABOUT BEING<br>A DAD</div>
    <div class="bar"></div>
  </div>
  <div id="big" class="clip" data-start="${(presT - 1.6).toFixed(2)}" data-duration="${(clipDur - presT + 1.6).toFixed(2)}" data-track-index="4">
    <div class="a">Not perfect.</div>
    <div class="b">PRESENT.</div>
  </div>
${capHtml}
  <div id="end" class="clip" data-start="${clipDur}" data-duration="${END}" data-track-index="20">
    <div class="q">be the dad who shows up</div>
    <div class="h">@adriantang</div>
    <div class="u"></div>
    <div class="f">Follow for more</div>
  </div>
  <audio id="voice" src="media/voice.wav" data-role="voice" data-start="0" data-duration="${clipDur}" data-volume="1"></audio>
${sfx}
</div>
<script>
  const tl = gsap.timeline({ paused: true });
  tl.fromTo("#face", { scale: 1.08 }, { scale: 1.0, duration: ${clipDur}, ease: "none" }, 0);
  tl.fromTo("#hook .l1", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, 0.05);
  tl.fromTo("#hook .l2", { opacity: 0, scale: 1.25 }, { opacity: 1, scale: 1, duration: 0.35, ease: "expo.out" }, 0.15);
  tl.fromTo("#hook .bar", { scaleX: 0 }, { scaleX: 1, duration: 0.4, ease: "power3.out" }, 0.4);
  tl.to("#hook", { opacity: 0, y: -40, duration: 0.3, ease: "power2.in" }, 3.1);
  document.querySelectorAll(".cap").forEach(el => {
    tl.fromTo(el, { opacity: 0, y: 24, scale: 0.96 }, { opacity: 1, y: 0, scale: 1, duration: 0.18, ease: "power2.out" }, +el.dataset.start);
  });
  tl.fromTo("#big .a", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3 }, ${(presT - 1.6).toFixed(2)});
  tl.fromTo("#big .b", { opacity: 0, scale: 1.4 }, { opacity: 1, scale: 1, duration: 0.3, ease: "expo.out" }, ${presT.toFixed(2)});
  tl.fromTo("#end", { opacity: 0 }, { opacity: 1, duration: 0.35 }, ${clipDur});
  tl.fromTo("#end .q", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.4 }, ${(clipDur + 0.15).toFixed(2)});
  tl.fromTo("#end .h", { opacity: 0, scale: 1.2 }, { opacity: 1, scale: 1, duration: 0.35, ease: "expo.out" }, ${(clipDur + 0.35).toFixed(2)});
  tl.fromTo("#end .u", { scaleX: 0 }, { scaleX: 1, duration: 0.45, ease: "power3.out" }, ${(clipDur + 0.6).toFixed(2)});
  tl.fromTo("#end .f", { opacity: 0 }, { opacity: 1, duration: 0.4 }, ${(clipDur + 0.9).toFixed(2)});
  window.__timelines = window.__timelines || {};
  window.__timelines["main"] = tl;
  tl.seek(0);
</script>
</body>
</html>
`;
fs.writeFileSync(path.join(dir, 'index.html'), html);
console.log('index.html written, total', total, 's,', groups.length, 'caption groups, present at', presT);
