#!/usr/bin/env python3
"""Generate index.html for speaker-options-master from the section marks."""
import json
M = '/tmp/claude-0/s/300595406091/scratchpad/master'
OUT = '/home/user/Adrian-Video-Creation-V1/projects/speaker-options-master/index.html'
mk = json.load(open(f'{M}/marks.json'))
END = mk['end']

SP = [
    dict(k='m', n='01', img='michael', first='Michael', last='Teoh',
         role='Founder &amp; CEO, Thriving Talents &middot; 4&times; TEDx Speaker',
         facts=[('Penang', 'grew up a shy, bullied introvert in Malaysia'),
                ('63,000+', 'entrants beaten to win Your Big Year'),
                ('100,000+', 'people trained across 43 countries')],
         where='Live stage footage', session='Beyond Boundaries: The Courage to Think Differently',
         bb='A year across 22 countries after winning Your Big Year',
         ct='A shy, bullied introvert who became a four-time TEDx speaker and founder',
         t0='Beyond Boundaries', a0=['Leave the Map', 'Cross Cultures', 'Connect People', 'Grow Together'],
         x0=('My Next Boundary', 'one boundary to cross in 2027: a new market, a new culture or an old habit'),
         t1='The Courage to Think Differently', a1=['Question', 'Embrace Risk', 'Back the Idea', 'Use Your Difference'],
         x1=('One Brave Idea', 'one assumption to challenge, one idea to act on within 30 days')),
    dict(k='s', n='02', img='scott', first='Scott', last='Hensarling',
         role='Co-Founder, Pemalyst Advisory &middot; Former MD, Korn Ferry Advisory Malaysia',
         facts=[('35 years', 'leading and coaching across Asia Pacific'),
                ('10', 'countries lived in'),
                ('Harvard', 'Business School alumnus, adjunct faculty at Asia School of Business')],
         where='Live session footage', session='Beyond Boundaries: Leading Across Cultures with Purpose',
         bb='35 years leading across Asia Pacific, 10 countries lived in',
         ct='Playing to win, not playing not to lose',
         t0='Leading Across Cultures', a0=['Start With Purpose', 'Read the Culture', 'Play to Win', 'Change the Habits'],
         x0=('My Strategic Bet', 'one safe choice to turn into a strategic bet in 2027'),
         t1='Making the Bold Bet', a1=['Spot the Safe Middle', 'Make the Bet', 'Go First', 'Be Your Whole Self'],
         x1=('Go First', 'one move to make first, so the team has permission to follow')),
    dict(k='a', n='03', img='andreas', first='Andreas', last='Vogiatzakis',
         role='Founder, AMVPLUS Advisory &middot; Ex-Group CEO, Star Media Group &middot; TEDx Speaker',
         facts=[('4 countries', 'careers rebuilt: US, Japan, Taiwan, Malaysia'),
                ('11,000+', 'people at 100+ companies through his programmes'),
                ('Author', 'of Courage at the Crossroads')],
         where='Live stage footage &middot; BrandFest 2022, Kuala Lumpur', session='Courage at the Crossroads: Leading Beyond Boundaries',
         bb='A career built from Greece to New York, Tokyo, Taiwan and Malaysia',
         ct='Leaving the CEO role mid-pandemic to start again',
         t0='Leading Beyond Borders', a0=['Leave Home', 'Learn Each Market', 'Lead as the Outsider', 'Bring Others Along'],
         x0=('One Border, One Ally', 'one boundary to cross in 2027, and one person to bring along'),
         t1='Courage to Choose', a1=['Know Yourself', 'Cross the Border', 'Choose Anyway', 'Be Understood'],
         x1=('My Crossroads', 'one decision put off, and the first step to take')),
]
BEST = {
    'm': 'High-energy personal story: from bullied introvert to the global stage',
    's': 'The boardroom view on leading across cultures and making new ideas stick',
    'a': 'Reflective story of bold career choices across four countries',
}

html = []
A = html.append
A(f'''<!doctype html>
<html lang="en" data-resolution="landscape">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<script src="vendor/gsap.min.js"></script>
<style>
  @font-face {{ font-family: "Inter"; src: url("fonts/inter-latin-400-normal.woff2") format("woff2"); font-weight: 400; }}
  @font-face {{ font-family: "Inter"; src: url("fonts/inter-latin-500-normal.woff2") format("woff2"); font-weight: 500; }}
  @font-face {{ font-family: "Inter"; src: url("fonts/inter-latin-600-normal.woff2") format("woff2"); font-weight: 600; }}
  @font-face {{ font-family: "Inter"; src: url("fonts/inter-latin-700-normal.woff2") format("woff2"); font-weight: 700; }}
  :root {{ --navy: #101C36; --navy2: #17284A; --gold: #FFC02E; --cream: #FFF3D9; --ink: #FFFFFF; --muted: #C3CBDB; }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
  #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; font-family: "Inter", sans-serif; color: var(--ink); }}
  #face {{ position: absolute; z-index: 1; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }}
  .layer {{ position: absolute; inset: 0; opacity: 0; }}
  .kicker {{ font-weight: 700; font-size: 24px; letter-spacing: .2em; text-transform: uppercase; color: var(--gold); }}
  .pill {{ display: inline-block; background: var(--gold); color: var(--navy); font-weight: 700; font-size: 26px; letter-spacing: .16em;
    padding: 10px 22px; border-radius: 6px; }}

  /* opening */
  #open {{ z-index: 5; background: linear-gradient(90deg, rgba(16,28,54,.94) 0%, rgba(16,28,54,.82) 55%, rgba(16,28,54,.55) 100%); }}
  #open .wrap {{ position: absolute; left: 140px; top: 150px; width: 1640px; }}
  #open h1 {{ font-weight: 700; font-size: 112px; line-height: 1.02; letter-spacing: -.015em; margin: 26px 0 30px; }}
  #open h1 em {{ font-style: normal; color: var(--gold); }}
  #open .meta {{ font-weight: 500; font-size: 34px; color: var(--cream); }}
  #open .themes {{ display: flex; gap: 22px; margin-top: 58px; align-items: center; }}
  #open .themes .lab {{ font-weight: 600; font-size: 26px; color: var(--muted); margin-right: 8px; }}
  .theme {{ font-weight: 700; font-size: 32px; padding: 14px 28px; border: 3px solid var(--gold); border-radius: 8px; opacity: 0; }}
  #open .who {{ display: flex; gap: 56px; margin-top: 64px; }}
  .who .p {{ display: flex; align-items: center; gap: 20px; opacity: 0; }}
  .who .p img {{ width: 96px; height: 96px; border-radius: 50%; object-fit: cover; object-position: 50% 12%; border: 4px solid var(--gold); }}
  .who .p b {{ display: block; color: var(--gold); font-size: 22px; letter-spacing: .16em; }}
  .who .p span {{ font-weight: 700; font-size: 32px; }}

  /* speaker intro */
  .intro {{ z-index: 5; background: rgba(16,28,54,.78); }}
  .intro .ph {{ position: absolute; left: 150px; top: 120px; width: 460px; height: 840px; background: var(--gold); opacity: 0; }}
  .intro .ph img {{ position: absolute; left: 22px; top: 22px; width: 460px; height: 840px; object-fit: cover; }}
  .intro .tx {{ position: absolute; left: 740px; top: 170px; width: 1060px; }}
  .intro h2 {{ font-weight: 700; font-size: 124px; line-height: .98; letter-spacing: -.02em; margin: 34px 0 22px; }}
  .intro h2 span {{ color: var(--gold); }}
  .intro .role {{ font-weight: 500; font-size: 32px; line-height: 1.35; color: var(--cream); max-width: 1000px; }}
  .facts {{ margin-top: 54px; display: flex; flex-direction: column; gap: 22px; }}
  .fact {{ display: flex; align-items: baseline; gap: 22px; padding: 14px 26px; background: rgba(255,255,255,.07);
    border-left: 6px solid var(--gold); border-radius: 4px; opacity: 0; }}
  .fact b {{ font-weight: 700; font-size: 40px; color: var(--gold); white-space: nowrap; }}
  .fact span {{ font-weight: 500; font-size: 28px; }}

  /* footage badge */
  .shade {{ z-index: 3; background: radial-gradient(ellipse at 0% 0%, rgba(8,14,30,.82) 0%, rgba(8,14,30,.5) 40%, rgba(8,14,30,0) 70%); }}
  .badge {{ position: absolute; z-index: 4; left: 80px; top: 72px; opacity: 0; }}
  .badge .nm {{ font-weight: 700; font-size: 48px; margin-top: 16px; text-shadow: 0 3px 20px rgba(0,0,0,.6); }}
  .badge .wh {{ font-weight: 500; font-size: 26px; margin-top: 8px; color: var(--cream); text-shadow: 0 2px 14px rgba(0,0,0,.7); }}

  /* keynote fit */
  .fit {{ z-index: 5; background: rgba(16,28,54,.93); }}
  .fit .wrap {{ position: absolute; left: 120px; top: 165px; width: 1680px; }}
  .fit h3 {{ font-weight: 700; font-size: 58px; line-height: 1.08; letter-spacing: -.01em; margin: 18px 0 40px; max-width: 1640px; }}
  .fit .cols {{ display: flex; gap: 40px; }}
  .fit .col {{ flex: 1; background: var(--cream); color: var(--navy); border-top: 10px solid var(--gold); padding: 30px 36px 30px; opacity: 0; height: 590px; position: relative; }}
  .fit .col .th {{ font-weight: 700; font-size: 21px; letter-spacing: .16em; text-transform: uppercase; color: #9A6A00; }}
  .fit .col .tt {{ font-weight: 700; font-size: 44px; line-height: 1.1; margin-top: 10px; }}
  .fit .col .fl {{ font-weight: 500; font-size: 27px; line-height: 1.35; color: #3A4664; margin-top: 12px; min-height: 73px; }}
  .fit .steps {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 24px; }}
  .fit .step {{ font-weight: 600; font-size: 28px; padding: 16px 20px; background: #fff; border-left: 6px solid var(--gold); color: var(--navy); opacity: 0; }}
  .fit .step i {{ font-style: normal; color: #B07A00; font-weight: 700; margin-right: 10px; }}
  .fit .cl {{ position: absolute; left: 36px; right: 36px; bottom: 28px; padding: 16px 20px; background: var(--navy); color: #fff; opacity: 0; }}
  .fit .cl b {{ display: block; color: var(--gold); font-size: 25px; font-weight: 700; }}
  .fit .cl span {{ font-weight: 500; font-size: 25px; line-height: 1.3; }}
  .step {{ font-weight: 600; font-size: 28px; padding: 12px 22px; border: 2px solid rgba(255,192,46,.75); border-radius: 40px; opacity: 0; }}
  .step i {{ font-style: normal; color: var(--gold); font-weight: 700; margin-right: 10px; }}
  .fit .close {{ margin-top: 40px; font-weight: 500; font-size: 30px; color: var(--cream); opacity: 0; }}

  /* choose */
  #choose {{ z-index: 6; background: var(--navy); }}
  #choose .glow {{ position: absolute; left: 960px; top: 420px; width: 1800px; height: 1400px; margin: -700px 0 0 -900px;
    background: radial-gradient(ellipse, rgba(255,192,46,.13) 0%, rgba(255,192,46,0) 60%); }}
  #choose .hd {{ position: absolute; left: 0; width: 1920px; top: 70px; text-align: center; }}
  #choose h4 {{ font-weight: 700; font-size: 76px; letter-spacing: -.01em; margin-top: 16px; }}
  #choose .cards {{ position: absolute; left: 110px; top: 280px; width: 1700px; display: flex; gap: 40px; }}
  .card {{ flex: 1; background: var(--cream); color: var(--navy); border-top: 12px solid var(--gold); padding: 34px 34px 30px; opacity: 0; height: 560px; position: relative; }}
  .card .top {{ display: flex; align-items: center; gap: 22px; }}
  .card img {{ width: 120px; height: 120px; border-radius: 50%; object-fit: cover; object-position: 50% 12%; border: 5px solid var(--gold); }}
  .card .num {{ font-weight: 700; font-size: 26px; letter-spacing: .14em; color: #B07A00; }}
  .card .nm {{ font-weight: 700; font-size: 40px; line-height: 1.05; }}
  .card .ses {{ font-weight: 700; font-size: 31px; line-height: 1.25; margin-top: 30px; }}
  .card .best {{ font-weight: 500; font-size: 27px; line-height: 1.38; margin-top: 18px; color: #3A4664; }}
  .card .ft {{ position: absolute; left: 34px; bottom: 30px; font-weight: 600; font-size: 22px; color: #5A6480; }}
  #choose .ask {{ position: absolute; left: 0; width: 1920px; top: 900px; text-align: center; opacity: 0; }}
  #choose .ask .q {{ display: inline-block; font-weight: 700; font-size: 40px; color: var(--navy); background: var(--gold); padding: 16px 40px; border-radius: 8px; }}
  #choose .note {{ position: absolute; left: 0; width: 1920px; top: 990px; text-align: center; font-weight: 500; font-size: 24px; color: var(--muted); opacity: 0; }}
  #choose .credit {{ position: absolute; right: 40px; bottom: 18px; font-size: 15px; color: rgba(195,203,219,.75); opacity: 0; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-fps="30" data-width="1920" data-height="1080">
  <video id="face" src="media/base.mp4" muted playsinline data-start="0" data-duration="{END}" data-track-index="0"></video>

  <div id="open" class="layer">
    <div class="wrap">
      <div id="ok" class="kicker">Keynote speaker options &middot; General session</div>
      <h1 id="oh">Three storytellers.<br><em>One stage. Your choice.</em></h1>
      <div id="om" class="meta">Bangkok &middot; Thursday, 11 March 2027 &middot; 45&ndash;60 minutes &middot; ~500 senior travel &amp; events leaders</div>
      <div class="themes"><span id="ol" class="lab">Conference themes</span>
        <div id="ot1" class="theme">Beyond Boundaries</div><div id="ot2" class="theme">The Courage to Think Differently</div></div>
      <div class="who">''')
for s in SP:
    A(f'''        <div id="ow{s['k']}" class="p"><img src="img/{s['img']}.jpg" alt=""><div><b>OPTION {s['n']}</b><span>{s['first']} {s['last']}</span></div></div>''')
A('''      </div>
    </div>
  </div>
''')
for s in SP:
    k = s['k']
    A(f'''  <div id="i{k}" class="layer intro">
    <div id="i{k}p" class="ph"><img src="img/{s['img']}.jpg" alt=""></div>
    <div class="tx">
      <div id="i{k}o" class="pill">OPTION {s['n']}</div>
      <h2 id="i{k}n">{s['first']}<br><span>{s['last']}</span></h2>
      <div id="i{k}r" class="role">{s['role']}</div>
      <div class="facts">''')
    for j, (b, t) in enumerate(s['facts']):
        A(f'''        <div id="i{k}f{j}" class="fact"><b>{b}</b><span>{t}</span></div>''')
    A(f'''      </div>
    </div>
  </div>
  <div id="sh{k}" class="layer shade"></div>
  <div id="b{k}" class="badge"><div class="pill">OPTION {s['n']}</div><div class="nm">{s['first']} {s['last']}</div><div class="wh">{s['where']}</div></div>
  <div id="f{k}" class="layer fit">
    <div class="wrap">
      <div id="f{k}k" class="kicker">Option {s['n']} &middot; {s['first']} {s['last']} &middot; Proposed keynote</div>
      <h3 id="f{k}h">{s['session']}</h3>
      <div class="cols">
''')
    for c, (th, fl) in enumerate((('Theme: Beyond Boundaries', s['bb']), ('Theme: The Courage to Think Differently', s['ct']))):
        steps = ''.join(f'<div id="f{k}s{c}{j}" class="step"><i>0{j+1}</i>{t}</div>' for j, t in enumerate(s[f'a{c}']))
        xt, xd = s[f'x{c}']
        A(f'''        <div id="f{k}c{c}" class="col"><div class="th">{th}</div><div class="tt">{s[f't{c}'] if s[f't{c}'] not in th else 'Talk outline'}</div><div class="fl">{fl}</div>
          <div class="steps">{steps}</div><div id="f{k}x{c}" class="cl"><b>Closing: {xt}</b><span>Each attendee: {xd}.</span></div></div>''')
    A(f'''      </div>
    </div>
  </div>
''')
A('''  <div id="choose" class="layer">
    <div class="glow"></div>
    <div class="hd"><div id="ck" class="kicker">General session &middot; Bangkok &middot; 11 March 2027</div><h4 id="ch">Which keynote should we confirm?</h4></div>
    <div class="cards">''')
for s in SP:
    A(f'''      <div id="c{s['k']}" class="card"><div class="top"><img src="img/{s['img']}.jpg" alt=""><div><div class="num">OPTION {s['n']}</div><div class="nm">{s['first']}<br>{s['last']}</div></div></div>
        <div class="ses">{s['session']}</div><div class="best">{BEST[s['k']]}</div><div class="ft">45&ndash;60 min &middot; English</div></div>''')
A('''    </div>
    <div id="ca" class="ask"><span class="q">Reply with your choice: Option 01, 02 or 03</span></div>
    <div id="cn" class="note">Fees including return travel to Bangkok, and availability for 11 March 2027, are set out in the proposal.</div>
    <div id="cc" class="credit">Music: &ldquo;Inspiring Corporate&rdquo; by Soundrider/Dope, CC BY</div>
  </div>

  <audio id="vo" data-role="voice" src="media/voice.wav" data-start="0" data-volume="1"></audio>
  <audio id="mus" src="media/music.wav" data-start="0" data-volume="1"></audio>
''')

# ---------- timeline + sfx
sfx = []
def S(f, t, v, d):
    sfx.append((f, round(t, 2), v, d))
js = []
J = js.append
J('const tl = gsap.timeline({ paused: true });')
J('const inT = (s, t, y = 26) => tl.fromTo(s, { opacity: 0, y }, { opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }, t);')
J('const inX = (s, t) => tl.fromTo(s, { opacity: 0, x: -40 }, { opacity: 1, x: 0, duration: 0.5, ease: "power3.out" }, t);')
J('const show = (s, t, d = 0.5) => tl.fromTo(s, { opacity: 0 }, { opacity: 1, duration: d, ease: "power2.out" }, t);')
J('const hide = (s, t, d = 0.45) => { tl.to(s, { opacity: 0, duration: d, ease: "power2.in" }, t); tl.set(s, { visibility: "hidden" }, t + d + 0.02); };')

# opening
J('show("#open", 0, 0.01);')
J('inT("#ok", 0.25); inT("#oh", 0.5, 40); inT("#om", 1.6);')
S('sx-impact-bass-2.wav', 0.5 - 0.36, 0.45, 2.0)
J('inT("#ol", 3.0);')
J('tl.fromTo("#ot1", { opacity: 0, scale: .9 }, { opacity: 1, scale: 1, duration: .45, ease: "back.out(1.7)" }, 3.3);')
J('tl.fromTo("#ot2", { opacity: 0, scale: .9 }, { opacity: 1, scale: 1, duration: .45, ease: "back.out(1.7)" }, 3.7);')
S('sx-pop.wav', 3.3, 0.3, 0.6); S('sx-pop-2.wav', 3.7, 0.3, 0.6)
for j, k in enumerate('msa'):
    J(f'inX("#ow{k}", {4.9 + j * 0.45:.2f});')
    S(['sx-pop-2.wav', 'sx-pop-3.wav', 'sx-pop-4.wav'][j], 4.9 + j * 0.45, 0.3, 0.6)
J(f'hide("#open", {mk["m_intro"] - 0.45});')

for s in SP:
    k = s['k']
    I, F, X = mk[f'{k}_intro'], mk[f'{k}_foot'], mk[f'{k}_fit']
    nxt = {'m': mk['s_intro'], 's': mk['a_intro'], 'a': mk['choose']}[k]
    # intro card
    S('sx-whoosh.wav', I - 0.2, 0.32, 0.57)
    J(f'show("#i{k}", {I}, 0.4);')
    J(f'tl.fromTo("#i{k}p", {{ opacity: 0, x: -60 }}, {{ opacity: 1, x: 0, duration: 0.7, ease: "power3.out" }}, {I + 0.15});')
    J(f'inT("#i{k}o", {I + 0.4}); inT("#i{k}n", {I + 0.6}, 40); inT("#i{k}r", {I + 1.0});')
    for j in range(3):
        J(f'inX("#i{k}f{j}", {I + 1.6 + j * 0.5:.2f});')
        S(['sx-pop.wav', 'sx-pop-2.wav', 'sx-pop-3.wav'][j], I + 1.6 + j * 0.5, 0.28, 0.6)
    J(f'hide("#i{k}", {F - 0.45});')
    # footage badge (shown for the first ~6.5 s of footage, then again small at the end)
    S('sx-whoosh-soft.wav', F - 0.1, 0.3, 0.64)
    bs = F + (7.6 if k == 'm' else 0.4)   # Michael's reel opens with its own title graphics
    J(f'show("#sh{k}", {bs - 0.3}, 0.4); inT("#b{k}", {bs});')
    J(f'tl.to(["#b{k}", "#sh{k}"], {{ opacity: 0, duration: 0.4 }}, {bs + 5.5});')
    # fit card
    S('sx-whoosh.wav', X - 0.2, 0.32, 0.57)
    J(f'show("#f{k}", {X}, 0.45);')
    J(f'inT("#f{k}k", {X + 0.3}); inT("#f{k}h", {X + 0.5}, 36);')
    for c in range(2):
        t0 = X + 1.1 + c * 2.9
        J(f'inT("#f{k}c{c}", {t0:.2f}, 40);')
        S('sx-whoosh-soft.wav', t0, 0.22, 0.64)
        for j in range(4):
            J(f'tl.fromTo("#f{k}s{c}{j}", {{ opacity: 0, x: -24 }}, {{ opacity: 1, x: 0, duration: .4, ease: "power3.out" }}, {t0 + 0.7 + j * 0.3:.2f});')
            S(['sx-pop.wav', 'sx-pop-2.wav', 'sx-pop-3.wav', 'sx-pop-4.wav'][j], t0 + 0.7 + j * 0.3, 0.2, 0.5)
        J(f'inT("#f{k}x{c}", {t0 + 2.1:.2f}, 14);')
    J(f'hide("#f{k}", {nxt - 0.45});')

C = mk['choose']
S('sx-whoosh.wav', C - 0.2, 0.32, 0.57)
J(f'show("#choose", {C}, 0.5);')
J(f'inT("#ck", {C + 0.4}); inT("#ch", {C + 0.6}, 36);')
for j, k in enumerate('msa'):
    J(f'tl.fromTo("#c{k}", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }}, {C + 1.3 + j * 0.45:.2f});')
    S(['sx-pop-2.wav', 'sx-pop-3.wav', 'sx-pop-4.wav'][j], C + 1.3 + j * 0.45, 0.3, 0.6)
J(f'tl.fromTo("#ca", {{ opacity: 0, scale: .92 }}, {{ opacity: 1, scale: 1, duration: .55, ease: "back.out(1.6)" }}, {C + 3.6});')
S('sx-impact-bass-2.wav', C + 3.6 - 0.36, 0.4, 2.0)
J(f'inT("#cn", {C + 4.4}, 12); show("#cc", {C + 5.0}, 0.6);')
for j, k in enumerate('msa'):
    t = C + 7.0 + j * 1.4
    J(f'tl.to("#c{k}", {{ y: -14, duration: 0.35, ease: "power2.out" }}, {t:.2f}); tl.to("#c{k}", {{ y: 0, duration: 0.5, ease: "power2.inOut" }}, {t + 0.6:.2f});')
    S('sx-click-soft.wav', t, 0.25, 0.4)
S('sx-sparkle.wav', C + 11.5, 0.28, 1.5)
J(f'tl.fromTo("#ca .q", {{ scale: 1 }}, {{ scale: 1.06, duration: 0.4, yoyo: true, repeat: 1, ease: "power2.inOut" }}, {C + 11.5});')
J('window.__timelines = window.__timelines || {};')
J('window.__timelines["main"] = tl;')
J('tl.seek(0);')

for i, (f, t, v, d) in enumerate(sfx):
    A(f'  <audio id="sfx{i+1}" src="sfx/{f}" data-start="{max(t,0)}" data-volume="{v}" data-duration="{d}"></audio>')
A('</div>\n<script>\n  ' + '\n  '.join(js) + '\n</script>\n</body>\n</html>\n')
open(OUT, 'w').write('\n'.join(html))
print('ok', len(sfx), 'sfx')
