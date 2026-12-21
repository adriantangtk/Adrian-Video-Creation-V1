"""Graphics for Shell TSOKL Away Day: Connect, Learn, & Thrive Day (18 December 2026). Landscape, 121 BPM beat-locked.
Facts used (all verifiable in the footage):
- event name "CONNECT, LEARN, & THRIVE DAY": projected slide in clip m12172031 (~9 s); "AWAY DAY / TSOKL" on the event T-shirts
- game names: participants' sticky notes (photo m8ef71a01): "Fifa dancing", "Rojak AR", "Restaurant Rush", "bridge game"
- Rojak AR numbers: Drive folders Team 1-4; 20 distinct ingredient names; per-team clip counts 13/18/17/20
- quotes: verbatim from the sticky-note boards (m8ef71a01, m7c20f5a0); capitalisation normalised only"""
import json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = Path("/home/user/Adrian-Video-Creation-V1")
B = 60 / 121
W, H = 1920, 1080
INK, YEL, WHITE, LIME = "#0D0D0B", "#F5C400", "#FFFFFF", "#E3F23A"

CSS0 = f"""
@font-face {{ font-family: Inter; font-weight: 400; src: url(fonts/inter-latin-400-normal.woff2) format("woff2"); }}
@font-face {{ font-family: Inter; font-weight: 600; src: url(fonts/inter-latin-600-normal.woff2) format("woff2"); }}
@font-face {{ font-family: Inter; font-weight: 700; src: url(fonts/inter-latin-700-normal.woff2) format("woff2"); }}
@font-face {{ font-family: Serif; font-weight: 500; src: url(fonts/newsreader-latin-500-normal.woff2) format("woff2"); }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:{INK}; }}
#root {{ position:relative; width:100%; height:100%; font-family: Inter, sans-serif; color:{WHITE}; }}
#bg {{ position:absolute; inset:-40px; background:url(bg.jpg) center/cover; }}
#shade {{ position:absolute; inset:0; background: radial-gradient(ellipse at 50% 45%, rgba(13,13,11,.55), rgba(13,13,11,.93)); }}
.kicker {{ position:absolute; color:{YEL}; font-weight:600; letter-spacing:.3em; text-transform:uppercase; }}
.title {{ position:absolute; font-weight:700; line-height:1.0; letter-spacing:-.01em; }}
.y {{ color:{YEL}; }}
.bar {{ position:absolute; height:8px; background:{YEL}; transform-origin:left center; }}
.ring {{ position:absolute; width:40px; height:40px; margin:-20px 0 0 -20px; border:5px solid {YEL}; border-radius:50%; }}
#flash {{ position:absolute; inset:0; background:#fff; }}
"""


def clip(i, dur, inner):
    attrs = f'data-start="0" data-duration="{dur:.3f}" data-track-index="{i}"'
    head, tail = inner.split("CLIPATTR", 1)
    if ' class="' in head:
        return head.replace(' class="', ' class="clip ', 1) + attrs + tail
    return head + 'class="clip" ' + attrs + tail


def page(dur, css, body, js):
    return (f'<!doctype html>\n<html lang="en" data-resolution="landscape">\n<head>\n<meta charset="UTF-8" />\n'
            f'<meta name="viewport" content="width={W}, height={H}" />\n<script src="vendor/gsap.min.js"></script>\n<style>\n{CSS0}{css}\n</style>\n'
            f'</head>\n<body>\n<div id="root" data-composition-id="main" data-start="0" data-duration="{dur:.3f}" data-fps="30" '
            f'data-width="{W}" data-height="{H}">\n{body}\n</div>\n<script>\n  const tl = gsap.timeline({{ paused: true }});\n'
            f"  const B = {B:.6f};\n  tl.fromTo('#bg', {{scale:1.0}}, {{scale:1.06, duration:{dur:.3f}, ease:'none'}}, 0);\n{js}\n"
            "  window.__timelines = window.__timelines || {};\n  window.__timelines['main'] = tl;\n  tl.seek(0);\n</script>\n</body>\n</html>\n")


def base(dur, n0=0):
    return [clip(n0, dur, '<div id="bg" CLIPATTR></div>'), clip(n0 + 1, dur, '<div id="shade" CLIPATTR></div>')]


def title():
    dur = 8 * B + 0.5
    css = """
#k { left:0; width:100%; text-align:center; top:300px; font-size:30px; }
#t1 { left:0; width:100%; text-align:center; top:370px; font-size:96px; }
#t2 { left:0; width:100%; text-align:center; top:480px; font-size:190px; }
#b1 { left:760px; top:700px; width:400px; }
#d { left:0; width:100%; text-align:center; top:740px; font-size:30px; color:#fff; }
#r1 { left:50%; top:540px; }
"""
    body = base(dur) + [clip(2, dur, '<div id="r1" class="ring" CLIPATTR></div>'),
                        clip(3, dur, '<div id="k" class="kicker" CLIPATTR>Shell · TSOKL Away Day</div>'),
                        clip(4, dur, '<div id="t1" class="title" CLIPATTR>Connect, Learn, &amp;</div>'),
                        clip(5, dur, '<div id="t2" class="title y" CLIPATTR>THRIVE DAY</div>'),
                        clip(6, dur, '<div id="b1" class="bar" CLIPATTR></div>'),
                        clip(7, dur, '<div id="d" class="kicker" CLIPATTR>18 December 2026</div>'),
                        clip(8, dur, '<div id="flash" CLIPATTR></div>')]
    js = """
  tl.fromTo('#flash', {opacity:1}, {opacity:0, duration:.3, ease:'power2.out'}, 0);
  tl.fromTo('#r1', {scale:0, opacity:1}, {scale:60, opacity:0, duration:B*2, ease:'expo.out'}, 0);
  tl.from('#k', {opacity:0, y:20, duration:B, ease:'power3.out'}, 0.05);
  tl.from('#t1', {opacity:0, y:50, duration:B, ease:'expo.out'}, B);
  tl.from('#t2', {opacity:0, scale:1.4, duration:B*0.8, ease:'expo.out'}, B*2);
  tl.from('#b1', {scaleX:0, duration:B, ease:'power3.out'}, B*3);
  tl.from('#d', {opacity:0, y:16, duration:B, ease:'power3.out'}, B*3.5);
"""
    return dur, page(dur, css, "\n".join(body), js)


GAMES = [("01", "FIFA dancing"), ("02", "Rojak AR"), ("03", "Restaurant Rush"), ("04", "The bridge game")]


def playlist():
    dur = 12 * B + 0.5
    css = f"""
#k {{ left:150px; top:150px; font-size:28px; }}
#t {{ left:150px; top:200px; font-size:96px; }}
.g {{ position:absolute; left:150px; width:1620px; height:130px; display:flex; align-items:center; gap:40px;
     border-bottom:2px solid rgba(245,196,0,.35); }}
.g b {{ font-family:Inter; font-weight:700; font-size:64px; color:{YEL}; width:110px; }}
.g span {{ font-size:72px; font-weight:700; }}
#src {{ position:absolute; left:150px; top:900px; font-size:24px; opacity:.6; font-style:italic; }}
"""
    body = base(dur) + [clip(2, dur, '<div id="k" class="kicker" CLIPATTR>On the programme</div>'),
                        clip(3, dur, '<div id="t" class="title" CLIPATTR>One day. <span class="y">Four games.</span></div>')]
    js = ["  tl.from('#k', {opacity:0, y:16, duration:.3}, 0.02);", "  tl.from('#t', {opacity:0, y:40, duration:.45, ease:'expo.out'}, B);"]
    for i, (n, g) in enumerate(GAMES):
        body.append(clip(4 + i, dur, f'<div id="g{i}" class="g" style="top:{360 + i * 135}px" CLIPATTR><b>{n}</b><span>{g}</span></div>'))
        js.append(f"  tl.from('#g{i}', {{opacity:0, x:-80, duration:.4, ease:'power3.out'}}, B*{3 + i * 2});")
    body.append(clip(8, dur, '<div id="src" CLIPATTR>Named by the participants on their sticky notes</div>'))
    js.append("  tl.from('#src', {opacity:0, duration:.4}, B*10);")
    return dur, page(dur, css, "\n".join(body), "\n".join(js))


TEAMS = [("Team 1", 13), ("Team 2", 18), ("Team 3", 17), ("Team 4", 20)]
INGREDIENTS = ["Anchovy", "Banana Leaf", "Bao", "Coconut Rice", "Corn", "Cucumber", "Curry", "Flour", "Ghee", "Har Gow",
               "Ice", "Pineapple", "Red Beans", "Rojak Sauce", "Sambal", "Siu Mai", "Steamer Basket", "Syrup", "Tofu", "Water"]


def rojak():
    dur = 12 * B + 0.5
    css = f"""
#k {{ left:150px; top:120px; font-size:28px; }}
#t {{ left:150px; top:170px; font-size:110px; }}
.st {{ position:absolute; top:330px; width:330px; }}
.st b {{ display:block; font-size:150px; font-weight:700; color:{YEL}; line-height:1; }}
.st span {{ display:block; margin-top:18px; font-size:34px; font-weight:600; }}
.row {{ position:absolute; left:960px; width:820px; height:64px; }}
.row .n {{ position:absolute; left:0; top:8px; font-size:34px; font-weight:600; width:170px; }}
.row .fill {{ position:absolute; left:180px; top:12px; height:40px; background:{YEL}; border-radius:6px; transform-origin:left center; }}
.row .v {{ position:absolute; top:6px; font-size:38px; font-weight:700; }}
#cap {{ position:absolute; left:960px; top:300px; font-size:26px; opacity:.75; }}
#chips {{ position:absolute; left:150px; top:790px; width:1620px; display:flex; flex-wrap:wrap; gap:12px 14px; }}
#chips span {{ font-size:26px; font-weight:600; padding:8px 18px; border:2px solid rgba(245,196,0,.6); border-radius:30px; }}
"""
    body = base(dur) + [clip(2, dur, '<div id="k" class="kicker" CLIPATTR>The challenge</div>'),
                        clip(3, dur, '<div id="t" class="title" CLIPATTR>Rojak <span class="y">AR</span></div>'),
                        clip(4, dur, '<div id="s1" class="st" style="left:150px" CLIPATTR><b>4</b><span>teams</span></div>'),
                        clip(5, dur, '<div id="s2" class="st" style="left:460px" CLIPATTR><b>20</b><span>ingredients</span></div>'),
                        clip(6, dur, '<div id="cap" CLIPATTR>Ingredients captured on camera, per team</div>')]
    js = ["  tl.from('#k', {opacity:0, y:16, duration:.3}, 0.02);", "  tl.from('#t', {opacity:0, y:40, duration:.45, ease:'expo.out'}, B*0.5);",
          "  tl.from('#s1', {opacity:0, y:50, duration:.4, ease:'back.out(1.7)'}, B*2);",
          "  tl.from('#s2', {opacity:0, y:50, duration:.4, ease:'back.out(1.7)'}, B*3);",
          "  tl.from('#cap', {opacity:0, duration:.4}, B*4);"]
    for i, (n, v) in enumerate(TEAMS):
        w = int(520 * v / 20)
        body.append(clip(7 + i, dur, f'<div id="row{i}" class="row" style="top:{360 + i * 90}px" CLIPATTR><div class="n">{n}</div>'
                                     f'<div id="f{i}" class="fill" style="width:{w}px"></div><div id="v{i}" class="v" style="left:{200 + w}px">{v}</div></div>'))
        js.append(f"  tl.from('#f{i}', {{scaleX:0, duration:B*1.5, ease:'power3.out'}}, B*{4.5 + i * 0.75});")
        js.append(f"  tl.from('#v{i}', {{opacity:0, x:-20, duration:.3}}, B*{5.5 + i * 0.75});")
    chips = "".join(f'<span class="chip">{w}</span>' for w in INGREDIENTS)
    body.append(clip(11, dur, f'<div id="chips" CLIPATTR>{chips}</div>'))
    js.append("  tl.from('#chips .chip', {opacity:0, y:14, duration:.25, stagger:0.06, ease:'power2.out'}, B*6);")
    return dur, page(dur, css, "\n".join(body), "\n".join(js))


QUOTES = ["Teamwork turns into dreamwork.",
          "Having each other's back – knowing someone will step in when support is needed!",
          "Surprisingly, I love the Fifa dancing!",
          "The connecting relationship. The learning process. The thriving moment."]


def quotes():
    dur = 16 * B + 0.5
    css = f"""
#k {{ left:0; width:100%; text-align:center; top:170px; font-size:28px; }}
.q {{ position:absolute; left:260px; width:1400px; top:300px; height:480px; display:flex; flex-direction:column; justify-content:center; text-align:center; }}
.q p {{ font-family:Serif, serif; font-weight:500; font-size:84px; line-height:1.15; }}
.q .m {{ font-family:Serif, serif; font-size:200px; color:{YEL}; line-height:.6; height:90px; }}
#src {{ position:absolute; left:0; width:100%; text-align:center; top:860px; font-size:26px; opacity:.65; }}
"""
    body = base(dur) + [clip(2, dur, '<div id="k" class="kicker" CLIPATTR>In their own words</div>'),
                        clip(3, dur, '<div id="src" CLIPATTR>From the team\'s sticky-note boards</div>')]
    js = ["  tl.from('#k', {opacity:0, y:16, duration:.3}, 0.02);", "  tl.from('#src', {opacity:0, duration:.4}, B);"]
    for i, q in enumerate(QUOTES):
        size = 84 if len(q) < 60 else 70
        body.append(clip(4 + i, dur, f'<div id="q{i}" class="q" CLIPATTR><div class="m">“</div><p style="font-size:{size}px">{q}</p></div>'))
        t0 = i * 4 * B
        js.append(f"  tl.fromTo('#q{i}', {{opacity:0, y:40}}, {{opacity:1, y:0, duration:.45, ease:'power3.out'}}, {t0 + 0.05:.3f});")
        if i < len(QUOTES) - 1:
            js.append(f"  tl.to('#q{i}', {{opacity:0, y:-30, duration:.3, ease:'power2.in'}}, {t0 + 4 * B - 0.32:.3f});")
    return dur, page(dur, css, "\n".join(body), "\n".join(js))


def end():
    dur = 12 * B + 1.2
    css = """
#t1 { left:0; width:100%; text-align:center; top:300px; font-size:96px; }
#t2 { left:0; width:100%; text-align:center; top:410px; font-size:200px; }
#b1 { left:760px; top:650px; width:400px; }
#v { left:0; width:100%; text-align:center; top:700px; font-size:32px; }
#d { left:0; width:100%; text-align:center; top:760px; font-size:28px; color:#fff; }
#r1, #r2 { left:50%; top:500px; }
"""
    body = base(dur) + [clip(2, dur, '<div id="r1" class="ring" CLIPATTR></div>'), clip(3, dur, '<div id="r2" class="ring" CLIPATTR></div>'),
                        clip(4, dur, '<div id="t1" class="title" CLIPATTR>Connect, Learn, &amp;</div>'),
                        clip(5, dur, '<div id="t2" class="title y" CLIPATTR>THRIVE DAY</div>'),
                        clip(6, dur, '<div id="b1" class="bar" CLIPATTR></div>'),
                        clip(7, dur, '<div id="v" class="kicker" CLIPATTR>Shell · TSOKL Away Day</div>'),
                        clip(8, dur, '<div id="d" class="kicker" CLIPATTR>18 December 2026</div>'),
                        clip(9, dur, '<div id="flash" CLIPATTR></div>')]
    js = """
  tl.fromTo('#flash', {opacity:1}, {opacity:0, duration:.35, ease:'power2.out'}, 0);
  tl.fromTo('#r1', {scale:0, opacity:1}, {scale:70, opacity:0, duration:B*2, ease:'expo.out'}, 0);
  tl.fromTo('#r2', {scale:0, opacity:.8}, {scale:50, opacity:0, duration:B*2.5, ease:'expo.out'}, B*0.25);
  tl.from('#t2', {scale:2.0, opacity:0, duration:.32, ease:'expo.out'}, 0);
  tl.fromTo('#root', {x:-14}, {x:0, duration:.35, ease:'elastic.out(1,0.3)'}, 0.02);
  tl.from('#t1', {opacity:0, y:40, duration:.4, ease:'expo.out'}, B);
  tl.from('#b1', {scaleX:0, duration:B, ease:'power3.out'}, B*2);
  tl.from('#v', {opacity:0, y:20, duration:B, ease:'power3.out'}, B*3);
  tl.from('#d', {opacity:0, duration:.4}, B*4);
"""
    return dur, page(dur, css, "\n".join(body), js)


if __name__ == "__main__":
    for name, (dur, html) in (("title", title()), ("playlist", playlist()), ("rojak", rojak()), ("quotes", quotes()), ("end", end())):
        d = ROOT / "graphics" / name
        (d / "vendor").mkdir(parents=True, exist_ok=True); (d / "fonts").mkdir(exist_ok=True)
        shutil.copy(REPO / "kit/vendor/gsap.min.js", d / "vendor/gsap.min.js")
        for f in ("inter-latin-400-normal", "inter-latin-600-normal", "inter-latin-700-normal", "newsreader-latin-500-normal"):
            shutil.copy(REPO / f"kit/fonts/{f}.woff2", d / "fonts")
        shutil.copy(REPO / "projects/example-reel/hyperframes.json", d / "hyperframes.json")
        (d / "meta.json").write_text(json.dumps({"id": f"shell-{name}", "name": f"shell-{name}"}))
        shutil.copy(ROOT / "graphics" / f"bg-{name}.jpg", d / "bg.jpg")
        (d / "index.html").write_text(html)
        print(f"{dur:.3f} {d}")
