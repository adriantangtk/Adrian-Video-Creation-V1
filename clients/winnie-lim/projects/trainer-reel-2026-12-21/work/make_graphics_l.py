"""Landscape (16:9) graphics for the Winnie Lim trainer reel v002 (YouTube). 120 BPM beat-locked.
Reuses the palette and helpers of make_graphics.py. Facts: see make_graphics.py docstring.
Pillar lines describe what the footage shows (energisers, debrief insights, gratitude reflection); no invented numbers."""
import json, shutil
from pathlib import Path
import make_graphics as g

ROOT = Path(__file__).resolve().parents[1]
REPO = g.REPO
B, ACC = g.B, g.ACC
g.W, g.H = 1920, 1080
g.CSS0 = g.CSS0.replace("width:1080px; height:1920px", "width:1920px; height:1080px")
g.CSS0 = g.CSS0.replace("linear-gradient(180deg, rgba(15,22,34,.35) 0%, rgba(15,22,34,.82) 45%, rgba(15,22,34,.96) 100%)",
                        "linear-gradient(90deg, rgba(15,22,34,.96) 0%, rgba(15,22,34,.85) 45%, rgba(15,22,34,.45) 100%)")
clip, base = g.clip, g.base


def page(dur, css, body, js):
    return g.page(dur, css, body, js).replace('data-resolution="portrait"', 'data-resolution="landscape"')


def title():
    dur = 8 * B + 0.5
    css = """
#k { left:140px; top:330px; font-size:34px; }
#t1 { left:140px; top:390px; font-size:210px; }
#t2 { left:140px; top:610px; font-size:210px; }
#b1 { left:140px; top:845px; width:360px; }
#d { position:absolute; left:140px; top:885px; font-size:42px; font-weight:600; }
#r1 { left:420px; top:600px; }
"""
    body = base(dur) + [clip(2, dur, '<div id="r1" class="ring" CLIPATTR></div>'),
                        clip(3, dur, '<div id="k" class="kicker" CLIPATTR>Trainer spotlight</div>'),
                        clip(4, dur, '<div id="t1" class="title" CLIPATTR>WINNIE</div>'),
                        clip(5, dur, '<div id="t2" class="title a" CLIPATTR>LIM</div>'),
                        clip(6, dur, '<div id="b1" class="bar" CLIPATTR></div>'),
                        clip(7, dur, '<div id="d" CLIPATTR>Facilitator · Thriving Talents</div>'),
                        clip(8, dur, '<div id="flash" CLIPATTR></div>')]
    js = """
  tl.fromTo('#flash', {opacity:1}, {opacity:0, duration:.3, ease:'power2.out'}, 0);
  tl.fromTo('#r1', {scale:0, opacity:1}, {scale:70, opacity:0, duration:B*2, ease:'expo.out'}, 0);
  tl.from('#k', {opacity:0, x:-30, duration:B, ease:'power3.out'}, 0.05);
  tl.from('#t1', {opacity:0, x:-120, duration:B, ease:'expo.out'}, B);
  tl.from('#t2', {opacity:0, scale:1.4, duration:B*0.8, ease:'expo.out', transformOrigin:'left center'}, B*2);
  tl.from('#b1', {scaleX:0, duration:B, ease:'power3.out'}, B*3);
  tl.from('#d', {opacity:0, y:16, duration:B, ease:'power3.out'}, B*3.5);
"""
    return dur, page(dur, css, "\n".join(body), js)


# v003 adds Shell (TSOKL Away Day, 18 Dec 2026: "CONNECT, LEARN, & THRIVE DAY" slide, Shell project footage)
ROOMS_L = g.ROOMS + [("2026", "Shell", "TSOKL Away Day")]


def rooms():
    dur = 12 * B + 0.5
    css = f"""
#k {{ left:140px; top:150px; font-size:32px; }}
#t {{ left:140px; top:205px; font-size:104px; }}
.c {{ position:absolute; top:470px; width:312px; height:420px; border-top:8px solid {ACC}; background:rgba(15,22,34,.72); padding:36px 30px; }}
.c b {{ display:block; font-size:46px; font-weight:700; color:{ACC}; }}
.c .n {{ display:block; margin-top:26px; font-size:52px; font-weight:700; line-height:1.05; }}
.c .s {{ display:block; margin-top:22px; font-size:29px; line-height:1.25; opacity:.88; }}
"""
    body = base(dur) + [clip(2, dur, '<div id="k" class="kicker" CLIPATTR>In the room with</div>'),
                        clip(3, dur, '<div id="t" class="title" CLIPATTR>Teams she <span class="a">has led</span></div>')]
    js = ["  tl.from('#k', {opacity:0, y:16, duration:.3}, 0.02);", "  tl.from('#t', {opacity:0, y:40, duration:.45, ease:'expo.out'}, B);"]
    for i, (y, n, s) in enumerate(ROOMS_L):
        body.append(clip(4 + i, dur, f'<div id="c{i}" class="c" style="left:{140 + i * 332}px" CLIPATTR><b>{y}</b>'
                                     f'<span class="n">{n}</span><span class="s">{s}</span></div>'))
        js.append(f"  tl.from('#c{i}', {{opacity:0, y:90, duration:.45, ease:'back.out(1.6)'}}, B*{2.5 + i * 1.6:.2f});")
    return dur, page(dur, css, "\n".join(body), "\n".join(js))


PILLARS = [("01", "Energy", "She gets the whole room on its feet."),
           ("02", "Insight", "She turns every game into a workplace lesson."),
           ("03", "Heart", "She makes reflection personal.")]


def pillars():
    dur = 12 * B + 0.5
    css = f"""
#k {{ left:140px; top:170px; font-size:32px; }}
#t {{ left:140px; top:225px; font-size:100px; }}
.p {{ position:absolute; left:140px; width:1640px; height:170px; border-bottom:2px solid rgba(255,159,67,.35); }}
.p b {{ position:absolute; left:0; top:40px; font-size:60px; font-weight:700; color:{ACC}; }}
.p .n {{ position:absolute; left:150px; top:28px; font-size:84px; font-weight:700; }}
.p .s {{ position:absolute; left:640px; top:56px; font-size:44px; opacity:.9; }}
"""
    body = base(dur) + [clip(2, dur, '<div id="k" class="kicker" CLIPATTR>Why teams remember her</div>'),
                        clip(3, dur, '<div id="t" class="title" CLIPATTR>Energy. Insight. <span class="a">Heart.</span></div>')]
    js = ["  tl.from('#k', {opacity:0, y:16, duration:.3}, 0.02);", "  tl.from('#t', {opacity:0, y:40, duration:.45, ease:'expo.out'}, B);"]
    for i, (n, w, s) in enumerate(PILLARS):
        body.append(clip(4 + i, dur, f'<div id="p{i}" class="p" style="top:{430 + i * 190}px" CLIPATTR><b>{n}</b>'
                                     f'<span class="n">{w}</span><span class="s">{s}</span></div>'))
        js.append(f"  tl.from('#p{i}', {{opacity:0, x:-90, duration:.45, ease:'power3.out'}}, B*{3 + i * 2.5});")
    return dur, page(dur, css, "\n".join(body), "\n".join(js))


def end():
    dur = 16 * B + 1.2
    css = """
#k { left:140px; top:230px; font-size:34px; }
#t1 { left:140px; top:290px; font-size:120px; }
#t2 { left:140px; top:420px; font-size:120px; }
#b1 { left:140px; top:600px; width:360px; }
#v { position:absolute; left:140px; top:650px; font-size:46px; font-weight:700; }
#w { position:absolute; left:140px; top:725px; font-size:38px; opacity:.88; }
#u { position:absolute; left:140px; top:830px; font-size:40px; font-weight:600; color:#FF9F43; }
#r1, #r2 { left:420px; top:440px; }
"""
    body = base(dur) + [clip(2, dur, '<div id="r1" class="ring" CLIPATTR></div>'), clip(3, dur, '<div id="r2" class="ring" CLIPATTR></div>'),
                        clip(4, dur, '<div id="k" class="kicker" CLIPATTR>Your team next?</div>'),
                        clip(5, dur, '<div id="t1" class="title" CLIPATTR>Bring Winnie to</div>'),
                        clip(6, dur, '<div id="t2" class="title a" CLIPATTR>your next programme</div>'),
                        clip(7, dur, '<div id="b1" class="bar" CLIPATTR></div>'),
                        clip(8, dur, '<div id="v" CLIPATTR>Winnie Lim · Thriving Talents</div>'),
                        clip(9, dur, '<div id="w" CLIPATTR>Team building · Business simulations · Development programmes</div>'),
                        clip(10, dur, '<div id="u" CLIPATTR>thrivingtalents.com</div>'),
                        clip(11, dur, '<div id="flash" CLIPATTR></div>')]
    js = """
  tl.fromTo('#flash', {opacity:1}, {opacity:0, duration:.35, ease:'power2.out'}, 0);
  tl.fromTo('#r1', {scale:0, opacity:1}, {scale:80, opacity:0, duration:B*2, ease:'expo.out'}, 0);
  tl.fromTo('#r2', {scale:0, opacity:.8}, {scale:60, opacity:0, duration:B*2.5, ease:'expo.out'}, B*0.25);
  tl.from('#k', {opacity:0, x:-30, duration:.4, ease:'expo.out'}, 0.05);
  tl.from('#t1', {opacity:0, x:-100, duration:.45, ease:'expo.out'}, B*0.5);
  tl.from('#t2', {opacity:0, x:-100, duration:.45, ease:'expo.out'}, B*1.5);
  tl.from('#b1', {scaleX:0, duration:B, ease:'power3.out'}, B*2.5);
  tl.from('#v', {opacity:0, y:20, duration:B, ease:'power3.out'}, B*3);
  tl.from('#w', {opacity:0, duration:.4}, B*4);
  tl.from('#u', {opacity:0, y:16, duration:.4, ease:'back.out(1.7)'}, B*5);
"""
    return dur, page(dur, css, "\n".join(body), js)


def thumb():
    dur = 2.0
    css = """
#shade { background: linear-gradient(90deg, rgba(15,22,34,.95) 0%, rgba(15,22,34,.8) 40%, rgba(15,22,34,0) 72%) !important; }
#k { left:90px; top:250px; font-size:46px; }
#t1 { left:90px; top:320px; font-size:230px; }
#t2 { left:90px; top:560px; font-size:230px; }
#d { position:absolute; left:90px; top:820px; font-size:56px; font-weight:700; }
"""
    body = base(dur) + [clip(3, dur, '<div id="k" class="kicker" CLIPATTR>Trainer reel</div>'),
                        clip(4, dur, '<div id="t1" class="title" CLIPATTR>WINNIE</div>'),
                        clip(5, dur, '<div id="t2" class="title a" CLIPATTR>LIM</div>'),
                        clip(6, dur, '<div id="d" CLIPATTR>Energy. Insight. Heart.</div>')]
    return dur, page(dur, css, "\n".join(body), "")


BGS = {"title-l": "m8455fc32", "rooms-l": "mdb0793c4", "pillars-l": "m58b7920f", "end-l": "m140af23a", "thumb-l": "thumb"}

if __name__ == "__main__":
    for name, (dur, html) in (("title-l", title()), ("rooms-l", rooms()), ("pillars-l", pillars()), ("end-l", end()), ("thumb-l", thumb())):
        d = ROOT / "graphics" / name
        (d / "vendor").mkdir(parents=True, exist_ok=True); (d / "fonts").mkdir(exist_ok=True)
        shutil.copy(REPO / "kit/vendor/gsap.min.js", d / "vendor/gsap.min.js")
        for f in ("inter-latin-400-normal", "inter-latin-600-normal", "inter-latin-700-normal"):
            shutil.copy(REPO / f"kit/fonts/{f}.woff2", d / "fonts")
        shutil.copy(REPO / "projects/example-reel/hyperframes.json", d / "hyperframes.json")
        (d / "meta.json").write_text(json.dumps({"id": f"winnie-{name}", "name": f"winnie-{name}"}))
        shutil.copy(ROOT / "graphics/bgl" / f"{BGS[name]}.jpg", d / "bg.jpg")
        (d / "index.html").write_text(html)
        print(f"{dur:.3f} {d}")
