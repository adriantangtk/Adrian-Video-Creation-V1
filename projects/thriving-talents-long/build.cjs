// Builds the Thriving Talents long video for both formats.
//   node build.cjs v   -> ./index.html                         (1080x1920)
//   node build.cjs h   -> ../thriving-talents-long-16x9/index.html (1920x1080)
// Inputs: media/words.json (script words with timings, from align.py), media/avatar.webm (transparent
// suit avatar), media/voice.wav, media/s1..s9.mp4 (slow-mo event clips), img/office.png, img/logo-key.png.
const fs = require('fs');
const path = require('path');
const L = process.argv[2] === 'h' ? 'h' : 'v';
const V = L === 'v';
const W = V ? 1080 : 1920, H = V ? 1920 : 1080;
const here = __dirname;
const LANG = process.argv[3] || 'en';
const I = LANG === 'en' ? null : JSON.parse(fs.readFileSync(path.join(here, 'i18n.json'), 'utf8'))[LANG];
const outDir = V ? here : path.join(here, '..', 'thriving-talents-long-16x9' + (LANG === 'en' ? '' : '-' + LANG));
const tr = (k, en) => (I && I[k] !== undefined ? I[k] : en);
const cfg = JSON.parse(fs.readFileSync(path.join(here, 'layout.json'), 'utf8'))[L];

const words = JSON.parse(fs.readFileSync(path.join(here, 'media/words.json'), 'utf8'));
const norm = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
const find = (w, from = 0) => { const i = words.findIndex((x, k) => k >= from && norm(x.text) === w); if (i < 0) throw new Error('anchor ' + w); return i; };
const T = i => words[i].start;
// dubbed versions: timing comes from HeyGen's subtitle cues (media/cues.json in the language folder)
const cuesPath = path.join(outDir, 'media/cues.json');
const DUB = !!(I && I.anchors && fs.existsSync(cuesPath));
const cues = DUB ? JSON.parse(fs.readFileSync(cuesPath, 'utf8')) : null;
// timing per character: HeyGen cue text (whitespace removed) matches the narration we sent
let NAR = '', tAt = null;
if (DUB) {
  NAR = I.narration.replace(/\s*\n\s*/g, ' ').trim();
  const ct = []; cues.forEach(c => { const tx = c.text.replace(/\s+/g, ''); for (let k = 0; k < tx.length; k++) ct.push(c.s + (c.e - c.s) * k / tx.length); });
  const narNS = NAR.replace(/\s+/g, ''), cueNS = cues.map(c => c.text.replace(/\s+/g, '')).join('');
  if (narNS !== cueNS) console.warn(`warning: subtitle text differs from narration (${cueNS.length} vs ${narNS.length} chars); timing scaled`);
  const nsBefore = []; let n = 0; for (const ch of NAR) { nsBefore.push(n); if (!/\s/.test(ch)) n++; }
  tAt = i => { const k = Math.min(ct.length - 1, Math.round(nsBefore[Math.min(i, NAR.length - 1)] * ct.length / narNS.length)); return ct[k]; };
}
const atPhrase = (ph, from) => { const i = NAR.indexOf(ph, from); if (i < 0) throw new Error('dub anchor ' + ph); return i; };
const voiceEnd = (DUB ? cues[cues.length - 1].e : words[words.length - 1].end) + 0.35;
const HOLD = 3.2;
const total = +(voiceEnd + HOLD).toFixed(2);
const f2 = n => (+n).toFixed(2);

// ---- anchors -------------------------------------------------------------
const a = {};
a.intro = find('this');
a.what = find('heres', a.intro);
a.s1 = find('one', a.what); a.s2 = find('two', a.s1); a.s3 = find('three', a.s2); a.s4 = find('four', a.s3);
a.serve = find('how', a.s4); a.conv = find('conversation', a.serve); a.tailor = find('tailor', a.conv);
a.define = find('define', a.tailor); a.hrdc = find('hrdc', a.define);
a.hands = find('every', a.hrdc); a.sim = find('business', a.hands); a.chal = find('team', a.sim); a.real = find('realworld', a.chal);
a.proof = find('more', a.real); a.coach = find('over', a.proof); a.gold = find('gold', a.coach);
a.cta = find('if', a.gold); a.visit = find('visit', a.cta);
let t = k => T(a[k]);
if (DUB) {
  const A = {}; let pos = 0;
  for (const [k, ph] of Object.entries(I.anchors)) { pos = atPhrase(ph, pos); A[k] = tAt(pos); }
  t = k => A[k];
}

// scenes: shot = office camera position, frame = avatar framing, clips = event footage on the panel
const scenes = [
  { id: 'hook', s: 0, e: t('intro'), shot: 'logo', frame: 'close' },
  { id: 'intro', s: t('intro'), e: t('s1'), shot: 'lobby', frame: 'med' },
  { id: 's1', s: t('s1'), e: t('s2'), shot: 'glass', frame: 'svc', clips: ['s4', 's9', 's6'], label: ['01', 'LEADERSHIP DEVELOPMENT'] },
  { id: 's2', s: t('s2'), e: t('s3'), shot: 'glass2', frame: 'svc', clips: ['s2', 's7', 's1'], label: ['02', 'TEAM BUILDING'] },
  { id: 's3', s: t('s3'), e: t('s4'), shot: 'glass', frame: 'svc', clips: ['s3', 's6'], label: ['03', 'CORPORATE TRAINING'] },
  { id: 's4', s: t('s4'), e: t('serve'), shot: 'glass2', frame: 'svc', clips: ['s8', 's1', 's5'], label: ['04', 'SALES & BUSINESS DEVELOPMENT'] },
  { id: 'serve', s: t('serve'), e: t('hands'), shot: 'navy', frame: 'svc' },
  { id: 'hands', s: t('hands'), e: t('proof'), shot: 'glass', frame: 'svc', clips: ['s5', 's7', 's2'], label: ['', 'HANDS-ON, EVERY SESSION'] },
  { id: 'proof', s: t('proof'), e: t('cta'), shot: 'lobby', frame: 'low' },
  { id: 'cta', s: t('cta'), e: t('visit'), shot: 'logo', frame: 'close' },
  { id: 'end', s: t('visit'), e: total, shot: 'logo', frame: 'low' },
];

if (I) scenes.forEach(x => { if (x.label && I.labels[x.id]) x.label = I.labels[x.id]; });

// ---- clip instances on the footage panel ---------------------------------
const clipLen = { s1: 2.8, s2: 3.1, s3: 3.1, s4: 3.1, s5: 3.9, s6: 6.3, s7: 4.7, s8: 3.9, s9: 2.3 };
let vids = '';
scenes.filter(sc => sc.clips).forEach(sc => {
  let cur = sc.s, k = 0;
  while (cur < sc.e - 0.05) {
    const c = sc.clips[k % sc.clips.length];
    const d = Math.min(clipLen[c] - 0.05, sc.e - cur);
    vids += `      <video id="pv${vids.split('<video').length}" class="clip pv" src="media/${c}.mp4" muted playsinline data-start="${f2(cur)}" data-duration="${f2(d)}" data-track-index="${30 + (k % 2)}"></video>\n`;
    cur += d; k++;
  }
});

// ---- captions (script words, 1-2 lines) ----------------------------------
const KEY = /^(leadership|alignment|thriving|talents|2012|43|leadership|team|building|corporate|training|sales|business|development|conversation|tailor|success|hrdc|hands-on|5,000|60|gold|award|thrivingtalents\.com)/i;
const groups = []; let cur = [];
words.forEach((w, i) => {
  cur.push(w);
  const len = cur.map(x => x.text).join(' ').length;
  const brk = /[.,:!?]$/.test(w.text) || len > (V ? 22 : 34) || cur.length >= 5;
  if (brk) { groups.push(cur); cur = []; }
});
if (cur.length) groups.push(cur);
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
let caps;
if (DUB) {
  // captions straight from the dubbed subtitle cues, long cues split at punctuation
  const maxLen = LANG === 'zh' ? 24 : 48;
  const clauses = []; const re = /[^，。：；？！,.:;?!]+[，。：；？！,.:;?!]*/g; let m;
  while ((m = re.exec(NAR))) { const txt = m[0].trim(); if (txt && !/^\d/.test(txt) || !clauses.length) clauses.push({ i: m.index + m[0].indexOf(txt), tx: txt }); else clauses[clauses.length - 1].tx += m[0]; }
  // glue clauses that split numbers/urls (e.g. "5,000", "thrivingtalents.com") and merge short ones
  const glued = []; clauses.forEach(c => { const prev = glued[glued.length - 1]; if (prev && (/[\d]$/.test(prev.tx.replace(/[,.]$/, '')) && /^\d/.test(c.tx) || /\.$/.test(prev.tx) && /^com/.test(c.tx))) prev.tx += c.tx; else glued.push({ ...c }); });
  const merged = []; glued.forEach(c => { const prev = merged[merged.length - 1]; if (prev && (prev.tx + c.tx).length <= maxLen && !/[。？！.?!]$/.test(prev.tx)) prev.tx += (LANG === 'zh' ? '' : ' ') + c.tx; else merged.push({ ...c }); });
  const parts = merged.map((c, k) => ({ s: tAt(c.i), e: merged[k + 1] ? tAt(merged[k + 1].i) : voiceEnd - 0.35, tx: c.tx }));
  const hi = s => esc(s).replace(/(Thriving Talents|thrivingtalents\.com|HRDC|Fortune 500|\+60 11-5415 7656|\d[\d,]*\+?)/g, '<span class="k">$1</span>');
  caps = parts.map((g, i) => {
    const e = Math.min(parts[i + 1] ? parts[i + 1].s : g.e + 0.4, voiceEnd);
    return `    <div class="cap clip" data-start="${f2(g.s)}" data-duration="${f2(Math.max(0.25, e - g.s))}" data-track-index="50"><div>${hi(g.tx)}</div></div>`;
  }).join('\n');
  caps.__n = parts.length;
} else if (I) {
  // translated captions: one per script clause, timed by the English words of that clause
  let wi = 0; const segs = [];
  I.caps.forEach(([en, tx]) => { const n = en.split(/\s+/).length; segs.push({ s: words[wi].start, last: words[wi + n - 1].end, tx }); wi += n; });
  if (wi !== words.length) throw new Error(`caption clauses cover ${wi} of ${words.length} words`);
  const hi = s => esc(s).replace(/(Thriving Talents|thrivingtalents\.com|HRDC|Fortune 500|\+60 11-5415 7656|\d[\d,]*\+?)/g, '<span class="k">$1</span>');
  caps = segs.map((g, i) => {
    const e = Math.min(segs[i + 1] ? segs[i + 1].s : g.last + 0.4, voiceEnd);
    return `    <div class="cap clip" data-start="${f2(g.s)}" data-duration="${f2(Math.max(0.25, e - g.s))}" data-track-index="50"><div>${hi(g.tx)}</div></div>`;
  }).join('\n');
} else caps = groups.map((g, i) => {
  const s = g[0].start, e = Math.min(groups[i + 1] ? groups[i + 1][0].start : g[g.length - 1].end + 0.4, voiceEnd);
  const inner = g.map(w => `<span${KEY.test(w.text) ? ' class="k"' : ''}>${esc(w.text)}</span>`).join(' ');
  return `    <div class="cap clip" data-start="${f2(s)}" data-duration="${f2(Math.max(0.25, e - s))}" data-track-index="50"><div>${inner}</div></div>`;
}).join('\n');
const capCount = (caps.match(/class="cap clip"/g) || []).length;

// ---- labels / cards -------------------------------------------------------
const labels = scenes.filter(sc => sc.label).map(sc =>
  `    <div class="lbl clip" id="lbl-${sc.id}" data-start="${f2(sc.s)}" data-duration="${f2(sc.e - sc.s)}" data-track-index="40">${sc.label[0] ? `<span class="n">${sc.label[0]}</span>` : ''}<span class="tx">${esc(sc.label[1])}</span></div>`).join('\n');

const sc = id => scenes.find(x => x.id === id);
const CH = ['AWARD-WINNING CORPORATE TRAINING', '<b>SINCE</b> 2012', '<b>43+</b> COUNTRIES', 'LOCAL ENTERPRISES &amp; FORTUNE 500'];
const intro = sc('intro'), serve = sc('serve'), proof = sc('proof'), hands = sc('hands'), end = sc('end'), what = { s: t('what'), e: t('s1') };

const html = `<!doctype html>
<html lang="${I ? I.htmlLang : 'en'}" data-resolution="${V ? 'portrait' : 'landscape'}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=${W}, height=${H}" />
<script src="vendor/gsap.min.js"></script>
<style>
  @font-face { font-family: Inter; font-weight: 500; src: url(fonts/inter-latin-500-normal.woff2) format("woff2"); }
  @font-face { font-family: Inter; font-weight: 600; src: url(fonts/inter-latin-600-normal.woff2) format("woff2"); }
  @font-face { font-family: Inter; font-weight: 700; src: url(fonts/inter-latin-700-normal.woff2) format("woff2"); }
  ${LANG === 'zh' ? '@font-face { font-family: NotoSC; font-weight: 700; src: url(fonts/noto-sans-sc-700-subset.woff2) format("woff2"); }' : ''}
  @font-face { font-family: Serif; font-weight: 400; src: url(fonts/newsreader-latin-400-normal.woff2) format("woff2"); }
  @font-face { font-family: Serif; font-weight: 500; src: url(fonts/newsreader-latin-500-normal.woff2) format("woff2"); }
  :root { --navy:#0F1B3D; --navy2:#16254F; --gold:#F2B33D; --ink:#FFFFFF; --soft:#DCE3F2; }
  * { margin:0; padding:0; box-sizing:border-box; }
  html, body { width:${W}px; height:${H}px; overflow:hidden; background:#0b1022; }
  #root { width:100%; height:100%; position:relative; overflow:hidden; font-family:${LANG === "zh" ? "Inter, NotoSC" : "Inter"}, Arial, sans-serif; color:var(--ink); }
  /* office camera */
  #cam { position:absolute; left:0; top:0; width:1672px; height:941px; transform-origin:0 0; will-change:transform; }
  #cam img { width:1672px; height:941px; display:block; filter: blur(${cfg.bgBlur}px) saturate(1.04); }
  #bgshade { position:absolute; inset:0; background: radial-gradient(ellipse at 50% 40%, rgba(0,0,0,0) 40%, rgba(10,14,30,.35) 100%); }
  /* footage panel: a glass display standing in the room, behind the presenter */
  #panelwrap { opacity:0; visibility:hidden; position:absolute; left:${cfg.panel.x}px; top:${cfg.panel.y}px; width:${cfg.panel.w}px; height:${cfg.panel.w * 9 / 16}px; perspective:1600px; }
  #panel { position:absolute; inset:0; border-radius:18px; overflow:hidden; transform: rotateY(${cfg.panel.ry}deg); transform-origin:${cfg.panel.ry > 0 ? 'left' : 'right'} center;
    box-shadow: 0 40px 80px rgba(8,10,25,.55), 0 0 0 6px rgba(15,27,61,.92), 0 0 0 7px rgba(242,179,61,.55); background:#0b1022; }
  #panel video { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
  #panel .glare { position:absolute; inset:0; background: linear-gradient(115deg, rgba(255,255,255,.16) 0%, rgba(255,255,255,0) 32%, rgba(255,255,255,0) 70%, rgba(255,255,255,.07) 100%); pointer-events:none; }
  #panelglow { opacity:0; visibility:hidden; position:absolute; left:${cfg.panel.x - 40}px; top:${cfg.panel.y + 30}px; width:${cfg.panel.w + 80}px; height:${cfg.panel.w * 9 / 16}px; border-radius:50%;
    background: radial-gradient(ellipse, rgba(255,214,150,.28), rgba(255,214,150,0) 70%); filter: blur(30px); }
  /* presenter */
  #av { position:absolute; left:0; top:0; width:${cfg.av.w}px; height:${cfg.av.h}px; transform-origin: 50% 100%; will-change:transform;
    filter: drop-shadow(${cfg.shadow}) brightness(1.02) contrast(1.04) saturate(.97) sepia(.07); }
  #floor { display:none; position:absolute; width:${cfg.av.w * 0.7}px; height:90px; border-radius:50%; background: radial-gradient(ellipse, rgba(20,14,6,.55), rgba(20,14,6,0) 70%); filter: blur(14px); }
  /* scene light that wraps the presenter into the room */
  #warm { position:absolute; inset:0; mix-blend-mode: soft-light; background: radial-gradient(ellipse at ${V ? '85% 18%' : '78% 20%'}, rgba(255,196,120,.55), rgba(255,196,120,0) 55%), linear-gradient(180deg, rgba(255,232,200,.10), rgba(30,30,60,.12)); }
  #rays { position:absolute; inset:-20%; mix-blend-mode: screen; opacity:.22;
    background: repeating-linear-gradient(${V ? 112 : 104}deg, rgba(255,220,170,0) 0px, rgba(255,220,170,.35) 60px, rgba(255,220,170,0) 150px, rgba(255,220,170,0) 260px); filter: blur(18px); }
  .dust { position:absolute; width:6px; height:6px; border-radius:50%; background: rgba(255,236,200,.85); filter: blur(1.5px); }
  #vign { position:absolute; inset:0; background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(5,8,20,.55) 100%); }
  #capshade { position:absolute; left:0; right:0; bottom:0; height:${V ? 820 : 360}px; background: linear-gradient(180deg, rgba(8,12,28,0), rgba(8,12,28,.62)); }
  /* type */
  .serif { font-family: Serif, Georgia, serif; }
  .lbl { position:absolute; left:${cfg.lbl.x}px; top:${cfg.lbl.y}px; max-width:${cfg.lbl.w}px; display:flex; align-items:center; gap:18px;
    padding:16px 26px; background: rgba(15,27,61,.86); border-left:6px solid var(--gold); border-radius:6px; box-shadow:0 18px 40px rgba(5,8,20,.35); }
  .lbl .n { font-family: Serif, serif; font-style: italic; color: var(--gold); font-size:${V ? 56 : 52}px; line-height:1; }
  .lbl .tx { font-weight:700; letter-spacing:.06em; font-size:${V ? 36 : 34}px; line-height:1.15; }
  .cap { position:absolute; left:${cfg.cap.x}px; width:${cfg.cap.w}px; top:${cfg.cap.y}px; display:flex; justify-content:center; }
  .cap div { background: rgba(10,16,36,.78); padding:${V ? '14px 24px' : '12px 22px'}; border-radius:14px; text-align:center;
    font-weight:700; font-size:${V ? 54 : 44}px; line-height:1.18; letter-spacing:-.01em; text-wrap:balance; box-shadow:0 12px 30px rgba(0,0,0,.3); }
  .cap .k { color: var(--gold); }
  .chip { position:absolute; padding:14px 24px; background: rgba(15,27,61,.88); border:1.5px solid rgba(242,179,61,.6); border-radius:999px;
    font-weight:700; font-size:${V ? 32 : 28}px; letter-spacing:.05em; white-space:nowrap; box-shadow:0 14px 34px rgba(5,8,20,.35); }
  .chip b { color: var(--gold); font-weight:700; }
  .card { position:absolute; background: rgba(15,27,61,.9); border-top:5px solid var(--gold); border-radius:10px; padding:${V ? '26px 28px' : '22px 26px'};
    box-shadow:0 24px 50px rgba(5,8,20,.4); }
  .card .big { font-family: Serif, serif; font-weight:500; color: var(--gold); font-size:${V ? 96 : 84}px; line-height:1; }
  .card .sm { margin-top:10px; font-weight:700; letter-spacing:.08em; font-size:${V ? 26 : 22}px; color: var(--soft); }
  .award { position:absolute; display:flex; align-items:center; gap:22px; padding:22px 30px; border-radius:12px;
    background: linear-gradient(135deg, #F7C75A, #D99A1E); color:#1a1405; box-shadow:0 24px 50px rgba(5,8,20,.45); }
  .award .t1 { font-family: Serif, serif; font-weight:500; font-size:${V ? 46 : 40}px; line-height:1; }
  .award .t2 { font-weight:700; font-size:${V ? 24 : 21}px; letter-spacing:.06em; margin-top:8px; }
  .step { position:absolute; display:flex; align-items:center; gap:22px; padding:18px 26px; width:${cfg.steps.w}px; border-radius:10px;
    background: rgba(15,27,61,.86); border:1.5px solid rgba(255,255,255,.12); box-shadow:0 16px 36px rgba(5,8,20,.35); }
  .step .n { font-family: Serif, serif; font-style: italic; color: var(--gold); font-size:${V ? 46 : 40}px; width:58px; }
  .step .tx { font-weight:700; letter-spacing:.06em; font-size:${V ? 32 : 28}px; }
  .step.on { background: rgba(242,179,61,.95); color:#1a1405; border-color: rgba(242,179,61,1); }
  .step.on .n { color:#1a1405; }
  #what { position:absolute; left:${cfg.what.x}px; top:${cfg.what.y}px; }
  #what .row { font-weight:700; letter-spacing:.06em; font-size:${V ? 34 : 30}px; padding:10px 0; border-bottom:1px solid rgba(242,179,61,.5); }
  #what .row i { font-family: Serif, serif; color: var(--gold); margin-right:16px; font-size:1.25em; }
  #whathead { font-family: Serif, serif; font-size:${V ? 64 : 56}px; margin-bottom:12px; }
  #endcard { position:absolute; left:${cfg.end.x}px; top:${cfg.end.y}px; width:${cfg.end.w}px; padding:${V ? '34px 30px' : '34px 36px'}; border-radius:18px;
    background: rgba(15,27,61,.92); box-shadow:0 30px 60px rgba(5,8,20,.5); text-align:center; }
  #endcard img { width:${V ? 560 : 520}px; display:block; margin:0 auto 18px; }
  #endcard .url { display:inline-block; background: var(--gold); color:#0F1B3D; font-weight:700; font-size:${V ? 58 : 52}px; padding:12px 34px; border-radius:999px; }
  #endcard .wa { margin-top:20px; font-weight:700; font-size:${V ? 46 : 40}px; }
  #endcard .credit { margin-top:18px; font-size:${V ? 18 : 16}px; color: rgba(220,227,242,.65); }
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="${total}" data-fps="30" data-width="${W}" data-height="${H}">
  <div id="cam"><img src="img/office.png" alt=""></div>
  <div id="bgshade"></div>
  <div id="panelglow"></div>
  <div id="panelwrap"><div id="panel">
${vids}      <div class="glare"></div>
  </div></div>
  <div id="floor"></div>
  <video id="av" class="clip" src="media/avatar.webm" muted playsinline data-start="0" data-duration="${f2(voiceEnd - 0.3)}" data-track-index="20"></video>
  <div id="warm"></div>
  <div id="rays"></div>
${Array.from({ length: 26 }, (_, i) => `  <div class="dust" id="d${i}"></div>`).join('\n')}
  <div id="vign"></div>
  <div id="capshade"></div>
${labels}
  <div id="what" class="clip" data-start="${f2(what.s)}" data-duration="${f2(what.e - what.s)}" data-track-index="41">
    <div id="whathead" class="serif">${esc(tr('whatHead', "Here's what we do"))}</div>
    ${tr('whatRows', ['LEADERSHIP DEVELOPMENT', 'TEAM BUILDING', 'CORPORATE TRAINING', 'SALES & BUSINESS DEVELOPMENT']).map((r, i) => `<div class="row"><i>0${i + 1}</i>${esc(r)}</div>`).join('')}
  </div>
  <div class="chip clip" id="ch1" style="left:${cfg.chips[0][0]}px;top:${cfg.chips[0][1]}px" data-start="${f2(intro.s)}" data-duration="${f2(t('what') - intro.s)}" data-track-index="42">${tr('chips', CH)[0]}</div>
  <div class="chip clip" id="ch2" style="left:${cfg.chips[1][0]}px;top:${cfg.chips[1][1]}px" data-start="${f2(intro.s)}" data-duration="${f2(t('what') - intro.s)}" data-track-index="43">${tr('chips', CH)[1]}</div>
  <div class="chip clip" id="ch3" style="left:${cfg.chips[2][0]}px;top:${cfg.chips[2][1]}px" data-start="${f2(intro.s)}" data-duration="${f2(t('what') - intro.s)}" data-track-index="44">${tr('chips', CH)[2]}</div>
  <div class="chip clip" id="ch4" style="left:${cfg.chips[3][0]}px;top:${cfg.chips[3][1]}px" data-start="${f2(intro.s)}" data-duration="${f2(t('what') - intro.s)}" data-track-index="45">${tr('chips', CH)[3]}</div>
  <div class="clip" id="steps" data-start="${f2(serve.s)}" data-duration="${f2(serve.e - serve.s)}" data-track-index="46">
    <div class="lbl" style="position:absolute"><span class="tx">${esc(tr('serveHead', 'HOW WE SERVE YOU'))}</span></div>
${tr('steps', ['CONVERSATION', 'TAILORED PROGRAMME', 'SUCCESS DEFINED UPFRONT', 'HRDC CLAIMABLE']).map((s, i) =>
    `    <div class="step" id="st${i}" style="left:${cfg.steps.x}px;top:${cfg.steps.y + i * cfg.steps.gap}px"><span class="n">0${i + 1}</span><span class="tx">${s}</span></div>`).join('\n')}
  </div>
  <div class="clip" id="handchips" ${V ? '' : `style="position:absolute;left:${cfg.hchips[0][0]}px;top:${cfg.hchips[0][1]}px;display:flex;gap:16px"`} data-start="${f2(hands.s)}" data-duration="${f2(hands.e - hands.s)}" data-track-index="47">
${tr('handChips', ['BUSINESS SIMULATIONS', 'TEAM CHALLENGES', 'REAL-WORLD SCENARIOS']).map((s, i) =>
    `    <div class="chip" id="hc${i}" style="${V ? `left:${cfg.hchips[i][0]}px;top:${cfg.hchips[i][1]}px` : 'position:relative'}">${s}</div>`).join('\n')}
  </div>
  <div class="clip" id="stats" data-start="${f2(proof.s)}" data-duration="${f2(proof.e - proof.s)}" data-track-index="48">
${tr('cards', [['5,000+', 'TRAINING SESSIONS'], ['60+', 'EXPERT COACHES'], ['43+', 'COUNTRIES'], ['2012', 'SINCE']]).map(([b, s], i) =>
    `    <div class="card" id="cd${i}" style="left:${cfg.cards.x + (i % 2) * cfg.cards.dx}px;top:${cfg.cards.y + Math.floor(i / 2) * cfg.cards.dy}px;width:${cfg.cards.w}px">${i === 3 ? `<div class="sm" style="margin:0 0 8px">${s}</div><div class="big">${b}</div>` : `<div class="big">${b}</div><div class="sm">${s}</div>`}</div>`).join('\n')}
    <div class="award" id="aw" style="left:${cfg.award.x}px;top:${cfg.award.y}px;width:${cfg.award.w}px"><div><div class="t1">${tr('award', ['Gold Award'])[0]}</div><div class="t2">${tr('award', [0, 'BEST SALES TRAINING PROVIDER · HR VENDORS OF THE YEAR 2025'])[1]}</div></div></div>
  </div>
  <div id="endcard" class="clip" data-start="${f2(end.s)}" data-duration="${f2(end.e - end.s)}" data-track-index="49">
    <img src="img/logo-key.png" alt="Thriving Talents">
    <div class="url">thrivingtalents.com</div>
    <div class="wa">WhatsApp +60 11-5415 7656</div>
    <div class="credit">${tr('credit', 'Music: “Inspiring Progress” by Soundrider/Dope · CC BY 3.0 · jamendo.com')}</div>
  </div>
${caps}
  <audio id="voice" src="media/voice.wav" data-role="voice" data-start="0" data-volume="1"></audio>
  <audio id="music" src="media/music.wav" data-start="0" data-duration="${total}" data-volume="0.22"></audio>
SFX_HERE
</div>
<script>
  const SC = ${JSON.stringify(scenes.map(x => ({ id: x.id, s: +f2(x.s), e: +f2(x.e), shot: x.shot, frame: x.frame })))};
  const SHOTS = ${JSON.stringify(cfg.shots)};
  const FR = ${JSON.stringify(cfg.frames)};
  const W = ${W}, H = ${H};
  const camXY = s => ({ x: W / 2 - s.cx * s.z, y: H / 2 - s.cy * s.z, scale: s.z });
  const tl = gsap.timeline({ paused: true });
  // camera + presenter: move between office positions, slow push-in while holding
  SC.forEach((sc, i) => {
    const sh = SHOTS[sc.shot], fr = FR[sc.frame];
    const mv = i === 0 ? 0 : 0.85;
    if (i === 0) { tl.set("#cam", camXY(sh), 0); tl.set("#av", fr, 0); }
    else { tl.to("#cam", { ...camXY(sh), duration: mv, ease: "power2.inOut" }, sc.s - 0.35);
           tl.to("#av", { ...fr, duration: mv, ease: "power2.inOut" }, sc.s - 0.35); }
    const hold = Math.max(0.5, sc.e - sc.s - mv);
    const z = sh.z * 1.035;
    tl.to("#cam", { ...camXY({ cx: sh.cx + (sh.dx || 12), cy: sh.cy, z }), duration: hold, ease: "none" }, sc.s - 0.35 + mv);
  });
  // floor shadow follows the presenter's feet line
  tl.eventCallback("onUpdate", null);
  const syncFloor = () => {
    const av = document.getElementById("av"), f = document.getElementById("floor");
    const sx = gsap.getProperty(av, "scaleX"), x = gsap.getProperty(av, "x"), y = gsap.getProperty(av, "y");
    f.style.left = (x + ${cfg.av.w} * 0.15 + ${cfg.av.w} * 0.35 * (1 - sx)) + "px";
    f.style.top = (y + ${cfg.av.h} - 60) + "px";
    f.style.transform = "scale(" + sx + ")";
  };
  tl.eventCallback("onUpdate", syncFloor);
  // footage panel in / out per service scene
  const svc = SC.filter(s => ["s1","s2","s3","s4","hands"].includes(s.id));
  svc.forEach((sc, i) => {
    const prev = svc[i - 1], next = svc[i + 1];
    if (!prev || Math.abs(prev.e - sc.s) > 0.1) {
      tl.fromTo("#panelwrap", { autoAlpha: 0, y: 40, scale: .94 }, { autoAlpha: 1, y: 0, scale: 1, duration: .6, ease: "power3.out" }, sc.s - 0.1);
      tl.to("#panelglow", { autoAlpha: 1, duration: .6 }, sc.s - 0.1);
    }
    if (!next || Math.abs(next.s - sc.e) > 0.1) {
      tl.to("#panelwrap", { autoAlpha: 0, y: 30, scale: .96, duration: .4, ease: "power2.in" }, sc.e - 0.4);
      tl.to("#panelglow", { autoAlpha: 0, duration: .4 }, sc.e - 0.4);
    }
  });
  document.querySelectorAll("#panel video").forEach(v => tl.fromTo(v, { opacity: 0 }, { opacity: 1, duration: .25 }, +v.dataset.start));
  // labels, captions, chips
  document.querySelectorAll(".lbl.clip").forEach(el => tl.fromTo(el, { opacity: 0, x: -40 }, { opacity: 1, x: 0, duration: .45, ease: "power3.out" }, +el.dataset.start + .1));
  document.querySelectorAll(".cap").forEach(el => tl.fromTo(el.firstChild, { autoAlpha: 0, y: 16 }, { autoAlpha: 1, y: 0, duration: .16, ease: "power2.out" }, +el.dataset.start));
  ["#ch1","#ch2","#ch3","#ch4"].forEach((s, i) => tl.fromTo(s, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: .4, ease: "back.out(1.6)" }, ${f2(intro.s)} + 0.3 + i * ${f2(Math.max(0.5, (t('what') - intro.s - 2) / 4))}));
  tl.fromTo("#whathead", { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, duration: .35 }, ${f2(what.s)});
  tl.fromTo("#what .row", { autoAlpha: 0, x: -30 }, { autoAlpha: 1, x: 0, duration: .3, stagger: .12 }, ${f2(what.s + 0.2)});
  tl.fromTo("#steps .lbl", { autoAlpha: 0, x: -30 }, { autoAlpha: 1, x: 0, duration: .4 }, ${f2(serve.s + 0.1)});
  const stepT = [${f2(t('conv'))}, ${f2(t('tailor'))}, ${f2(t('define'))}, ${f2(t('hrdc'))}];
  stepT.forEach((st, i) => {
    tl.fromTo("#st" + i, { autoAlpha: 0, x: -40 }, { autoAlpha: 1, x: 0, duration: .4, ease: "power3.out" }, Math.max(${f2(serve.s + 0.3)}, st - 0.5) );
    tl.call(() => {}, null, st);
    tl.set("#st" + i, { className: "step on" }, st);
    if (i > 0) tl.set("#st" + (i - 1), { className: "step" }, st);
  });
  [${f2(t('sim'))}, ${f2(t('chal'))}, ${f2(t('real'))}].forEach((st, i) => tl.fromTo("#hc" + i, { autoAlpha: 0, y: 24 }, { autoAlpha: 1, y: 0, duration: .4, ease: "back.out(1.6)" }, st));
  const cardT = [${f2(t('proof'))}, ${f2(t('coach'))}, ${f2(t('coach') + 1.0)}, ${f2(t('coach') + 1.6)}];
  cardT.forEach((st, i) => tl.fromTo("#cd" + i, { autoAlpha: 0, y: 30, scale: .9 }, { autoAlpha: 1, y: 0, scale: 1, duration: .45, ease: "back.out(1.5)" }, st));
  tl.fromTo("#aw", { autoAlpha: 0, y: 30, scale: .9 }, { autoAlpha: 1, y: 0, scale: 1, duration: .5, ease: "back.out(1.5)" }, ${f2(t('gold'))});
  tl.fromTo("#endcard", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: .6, ease: "power3.out" }, ${f2(end.s)});
  // atmosphere: drifting dust in the sun, breathing light
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 26; i++) {
    const x0 = rnd() * W, y0 = rnd() * H, sz = 3 + rnd() * 6;
    tl.set("#d" + i, { x: x0, y: y0, width: sz, height: sz, opacity: .15 + rnd() * .45 }, 0);
    tl.to("#d" + i, { x: x0 + (rnd() - .3) * 260, y: y0 - 120 - rnd() * 260, duration: ${total}, ease: "none" }, 0);
  }
  tl.fromTo("#rays", { x: -60 }, { x: 60, duration: ${total}, ease: "sine.inOut" }, 0);
  tl.fromTo("#rays", { opacity: .16 }, { opacity: .28, immediateRender: false, duration: 6, yoyo: true, repeat: ${Math.floor(total / 6)}, ease: "sine.inOut" }, 0);
  tl.to("#av", { opacity: 0, duration: .3 }, ${f2(voiceEnd - 0.3)});
  window.__timelines = window.__timelines || {};
  window.__timelines["main"] = tl;
  tl.seek(0);
  syncFloor();
</script>
</body>
</html>
`;

// sound design: one list
const sfx = [];
const add = (f, at, v, d) => sfx.push(`  <audio id="fx${sfx.length + 1}" src="sfx/${f}" data-start="${f2(Math.max(0, at))}" data-volume="${v}" data-duration="${d}"></audio>`);
add('sx-impact-bass-2.wav', 0.05, 0.55, 1.6);
scenes.slice(1).forEach(x => add(x.id === 'end' ? 'sx-whoosh-cinematic.wav' : 'sx-whoosh-soft.wav', x.s - 0.45, 0.4, 1.0));
['sx-pop.wav', 'sx-pop-2.wav', 'sx-pop-3.wav', 'sx-pop-4.wav'].forEach((f, i) => add(f, intro.s + 0.3 + i * Math.max(0.5, (t('what') - intro.s - 2) / 4), 0.3, 0.5));
['conv', 'tailor', 'define', 'hrdc'].forEach((k, i) => add(['sx-pop.wav', 'sx-pop-2.wav', 'sx-pop-3.wav', 'sx-pop-4.wav'][i], t(k), 0.32, 0.5));
['sim', 'chal', 'real'].forEach((k, i) => add(['sx-pop.wav', 'sx-pop-2.wav', 'sx-pop-3.wav'][i], t(k), 0.28, 0.5));
const cardTimes = [t('proof'), t('coach'), t('coach') + 1.0, t('coach') + 1.6];
cardTimes.forEach((x, i) => add('sx-click-soft.wav', x, 0.35, 0.4));
add('sx-impact-bass-2.wav', t('gold') - 0.36, 0.4, 1.4);
add('sx-sparkle.wav', t('gold') + 0.1, 0.35, 1.5);
add('sx-chime.wav', end.s + 0.3, 0.35, 2.0);

fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(path.join(outDir, 'index.html'), html.replace('SFX_HERE', sfx.join('\n')));
console.log(`${L}/${LANG}: ${W}x${H}, ${total}s, ${scenes.length} scenes, ${capCount} captions ->`, path.relative(here, path.join(outDir, 'index.html')) || 'index.html');
scenes.forEach(x => console.log(`  ${x.id.padEnd(6)} ${f2(x.s)}-${f2(x.e)}`));
