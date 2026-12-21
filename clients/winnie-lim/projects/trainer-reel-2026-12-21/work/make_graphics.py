"""Graphics for the Winnie Lim trainer reel (9:16, 1080x1920, 120 BPM beat-locked).
Facts used (all from the Drive folders or the footage):
- "Tax Team Building 2025" with the slb logo: event backdrop in the 23/10 Teambuilding clips (folder "For winnie", Oct 2025)
- "Blueprint": slide in the 19 June 2025 simulation room (clip m0c521e8a); folder "Winnie's Room"
- Dutch Lady sales team, 8-10 May 2023: Drive folder name; "Gratitude round" slide in clip me613e212
- Cagamas "Aspiration & Development Programme", 14 Nov 2026: Drive folder name and the screen in clip m21eab119
- Thriving Talents: Winnie's account on the Thriving Talents domain owns the Cagamas programme PDF"""
import json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = Path("/home/user/Adrian-Video-Creation-V1")
B = 60 / 120
W, H = 1080, 1920
INK, ACC, WHITE = "#0F1622", "#FF9F43", "#FFFFFF"

CSS0 = f"""
@font-face {{ font-family: Inter; font-weight: 400; src: url(fonts/inter-latin-400-normal.woff2) format("woff2"); }}
@font-face {{ font-family: Inter; font-weight: 600; src: url(fonts/inter-latin-600-normal.woff2) format("woff2"); }}
@font-face {{ font-family: Inter; font-weight: 700; src: url(fonts/inter-latin-700-normal.woff2) format("woff2"); }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:{INK}; }}
#root {{ position:relative; width:100%; height:100%; font-family: Inter, sans-serif; color:{WHITE}; }}
#bg {{ position:absolute; inset:-40px; background:url(bg.jpg) center/cover; }}
#shade {{ position:absolute; inset:0; background: linear-gradient(180deg, rgba(15,22,34,.35) 0%, rgba(15,22,34,.82) 45%, rgba(15,22,34,.96) 100%); }}
.kicker {{ position:absolute; color:{ACC}; font-weight:600; letter-spacing:.28em; text-transform:uppercase; }}
.title {{ position:absolute; font-weight:700; line-height:1.0; letter-spacing:-.01em; }}
.a {{ color:{ACC}; }}
.bar {{ position:absolute; height:10px; background:{ACC}; transform-origin:left center; }}
.ring {{ position:absolute; width:40px; height:40px; margin:-20px 0 0 -20px; border:5px solid {ACC}; border-radius:50%; }}
#flash {{ position:absolute; inset:0; background:#fff; }}
"""


def clip(i, dur, inner):
    attrs = f'data-start="0" data-duration="{dur:.3f}" data-track-index="{i}"'
    head, tail = inner.split("CLIPATTR", 1)
    if ' class="' in head:
        return head.replace(' class="', ' class="clip ', 1) + attrs + tail
    return head + 'class="clip" ' + attrs + tail


def page(dur, css, body, js):
    return (f'<!doctype html>\n<html lang="en" data-resolution="portrait">\n<head>\n<meta charset="UTF-8" />\n'
            f'<meta name="viewport" content="width={W}, height={H}" />\n<script src="vendor/gsap.min.js"></script>\n<style>\n{CSS0}{css}\n</style>\n'
            f'</head>\n<body>\n<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.3f}" data-fps="30" '
            f'data-width="{W}" data-height="{H}">\n{body}\n</div>\n<script>\n  const tl = gsap.timeline({{ paused: true }});\n'
            f"  const B = {B:.6f};\n  tl.fromTo('#bg', {{scale:1.0}}, {{scale:1.07, duration:{dur:.3f}, ease:'none'}}, 0);\n{js}\n"
            "  window.__timelines = window.__timelines || {};\n  window.__timelines['main'] = tl;\n  tl.seek(0);\n</script>\n</body>\n</html>\n")


def base(dur):
    return [clip(0, dur, '<div id="bg" CLIPATTR></div>'), clip(1, dur, '<div id="shade" CLIPATTR></div>')]


def title():
    dur = 8 * B + 0.5
    css = """
#k { left:0; width:100%; text-align:center; top:820px; font-size:34px; }
#t1 { left:0; width:100%; text-align:center; top:900px; font-size:190px; }
#t2 { left:0; width:100%; text-align:center; top:1090px; font-size:190px; }
#b1 { left:340px; top:1320px; width:400px; }
#d { position:absolute; left:0; width:100%; text-align:center; top:1370px; font-size:40px; font-weight:600; }
#r1 { left:50%; top:1100px; }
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
  tl.from('#k', {opacity:0, y:20, duration:B, ease:'power3.out'}, 0.05);
  tl.from('#t1', {opacity:0, y:80, duration:B, ease:'expo.out'}, B);
  tl.from('#t2', {opacity:0, scale:1.5, duration:B*0.8, ease:'expo.out'}, B*2);
  tl.from('#b1', {scaleX:0, duration:B, ease:'power3.out'}, B*3);
  tl.from('#d', {opacity:0, y:16, duration:B, ease:'power3.out'}, B*3.5);
"""
    return dur, page(dur, css, "\n".join(body), js)


ROOMS = [("2023", "Dutch Lady", "Sales team programme"),
         ("2025", "Blueprint", "Business simulation"),
         ("2025", "SLB", "Tax Team Building"),
         ("2026", "Cagamas", "Aspiration &amp; Development Programme")]


def rooms():
    dur = 12 * B + 0.5
    css = f"""
#k {{ left:80px; top:330px; font-size:32px; }}
#t {{ left:80px; top:390px; font-size:112px; }}
.g {{ position:absolute; left:80px; width:920px; height:190px; border-bottom:2px solid rgba(255,159,67,.35); }}
.g b {{ position:absolute; left:0; top:34px; font-weight:700; font-size:44px; color:{ACC}; }}
.g .n {{ position:absolute; left:170px; top:22px; font-size:70px; font-weight:700; }}
.g .s {{ position:absolute; left:170px; top:112px; font-size:36px; font-weight:400; opacity:.85; }}
"""
    body = base(dur) + [clip(2, dur, '<div id="k" class="kicker" CLIPATTR>In the room with</div>'),
                        clip(3, dur, '<div id="t" class="title" CLIPATTR>Teams she<br><span class="a">has led</span></div>')]
    js = ["  tl.from('#k', {opacity:0, y:16, duration:.3}, 0.02);", "  tl.from('#t', {opacity:0, y:40, duration:.45, ease:'expo.out'}, B);"]
    for i, (y, n, s) in enumerate(ROOMS):
        body.append(clip(4 + i, dur, f'<div id="g{i}" class="g" style="top:{690 + i * 200}px" CLIPATTR><b>{y}</b>'
                                     f'<span class="n">{n}</span><span class="s">{s}</span></div>'))
        js.append(f"  tl.from('#g{i}', {{opacity:0, x:-80, duration:.4, ease:'power3.out'}}, B*{3 + i * 2});")
    return dur, page(dur, css, "\n".join(body), "\n".join(js))


def end():
    dur = 12 * B + 1.2
    css = """
#k { left:0; width:100%; text-align:center; top:700px; font-size:34px; }
#t1 { left:0; width:100%; text-align:center; top:780px; font-size:190px; }
#t2 { left:0; width:100%; text-align:center; top:970px; font-size:190px; }
#b1 { left:340px; top:1200px; width:400px; }
#v { position:absolute; left:0; width:100%; text-align:center; top:1250px; font-size:40px; font-weight:600; }
#w { position:absolute; left:0; width:100%; text-align:center; top:1320px; font-size:34px; opacity:.85; }
#r1, #r2 { left:50%; top:980px; }
"""
    body = base(dur) + [clip(2, dur, '<div id="r1" class="ring" CLIPATTR></div>'), clip(3, dur, '<div id="r2" class="ring" CLIPATTR></div>'),
                        clip(4, dur, '<div id="k" class="kicker" CLIPATTR>Facilitated by</div>'),
                        clip(5, dur, '<div id="t1" class="title" CLIPATTR>WINNIE</div>'),
                        clip(6, dur, '<div id="t2" class="title a" CLIPATTR>LIM</div>'),
                        clip(7, dur, '<div id="b1" class="bar" CLIPATTR></div>'),
                        clip(8, dur, '<div id="v" CLIPATTR>Thriving Talents</div>'),
                        clip(9, dur, '<div id="w" CLIPATTR>Team building · Simulations · Development</div>'),
                        clip(10, dur, '<div id="flash" CLIPATTR></div>')]
    js = """
  tl.fromTo('#flash', {opacity:1}, {opacity:0, duration:.35, ease:'power2.out'}, 0);
  tl.fromTo('#r1', {scale:0, opacity:1}, {scale:80, opacity:0, duration:B*2, ease:'expo.out'}, 0);
  tl.fromTo('#r2', {scale:0, opacity:.8}, {scale:60, opacity:0, duration:B*2.5, ease:'expo.out'}, B*0.25);
  tl.from('#t1', {scale:2.0, opacity:0, duration:.32, ease:'expo.out'}, 0);
  tl.from('#t2', {scale:2.0, opacity:0, duration:.32, ease:'expo.out'}, B*0.5);
  tl.fromTo('#root', {x:-14}, {x:0, duration:.35, ease:'elastic.out(1,0.3)'}, 0.02);
  tl.from('#k', {opacity:0, y:20, duration:.4, ease:'expo.out'}, B);
  tl.from('#b1', {scaleX:0, duration:B, ease:'power3.out'}, B*2);
  tl.from('#v', {opacity:0, y:20, duration:B, ease:'power3.out'}, B*3);
  tl.from('#w', {opacity:0, duration:.4}, B*4);
"""
    return dur, page(dur, css, "\n".join(body), js)


BGS = {"title": "m8455fc32", "rooms": "m6134337e", "end": "m21eab119"}

if __name__ == "__main__":
    for name, (dur, html) in (("title", title()), ("rooms", rooms()), ("end", end())):
        d = ROOT / "graphics" / name
        (d / "vendor").mkdir(parents=True, exist_ok=True); (d / "fonts").mkdir(exist_ok=True)
        shutil.copy(REPO / "kit/vendor/gsap.min.js", d / "vendor/gsap.min.js")
        for f in ("inter-latin-400-normal", "inter-latin-600-normal", "inter-latin-700-normal"):
            shutil.copy(REPO / f"kit/fonts/{f}.woff2", d / "fonts")
        shutil.copy(REPO / "projects/example-reel/hyperframes.json", d / "hyperframes.json")
        (d / "meta.json").write_text(json.dumps({"id": f"winnie-{name}", "name": f"winnie-{name}"}))
        shutil.copy(f"/tmp/claude-0/wl/bg/{BGS[name]}.jpg", d / "bg.jpg")
        (d / "index.html").write_text(html)
        print(f"{dur:.3f} {d}")
