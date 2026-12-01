"""Graphics for Ali, Muthu & Ah Hock: Great Service, Our Way (1 December 2026). Landscape, 124 BPM beat-locked.
Facts: GREAT method exactly as on the facilitator's bilingual slide (photo ma74cbabb)."""
import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = Path("/home/user/Adrian-Video-Creation-V1")
B = 60 / 116  # v002 score tempo
W, H = 1920, 1080
GREEN, CREAM, GOLD, INK = "#3E4E31", "#F3EAD3", "#E3C27A", "#1B2215"
GREAT = [("G", "Greet", "Sambut"), ("R", "Recommend", "Cadang"), ("E", "Enjoy", "Nikmati"), ("A", "Ask", "Tanya"), ("T", "Thank", "Terima kasih")]

CSS0 = f"""
@font-face {{ font-family: Inter; font-weight: 400; src: url(fonts/inter-latin-400-normal.woff2) format("woff2"); }}
@font-face {{ font-family: Inter; font-weight: 600; src: url(fonts/inter-latin-600-normal.woff2) format("woff2"); }}
@font-face {{ font-family: Inter; font-weight: 700; src: url(fonts/inter-latin-700-normal.woff2) format("woff2"); }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:{INK}; }}
#root {{ position:relative; width:100%; height:100%; font-family: Inter, sans-serif; color:{CREAM}; }}
#bg {{ position:absolute; inset:-40px; background:url(bg.jpg) center/cover; }}
#shade {{ position:absolute; inset:0; background: radial-gradient(ellipse at 50% 45%, rgba(27,34,21,.55), rgba(27,34,21,.92)); }}
.kicker {{ position:absolute; color:{GOLD}; font-weight:600; letter-spacing:.3em; text-transform:uppercase; }}
.title {{ position:absolute; font-weight:700; line-height:1.05; }}
.gold {{ color:{GOLD}; }}
.ring {{ position:absolute; width:40px; height:40px; margin:-20px 0 0 -20px; border:5px solid {GOLD}; border-radius:50%; }}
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


def title():
    dur = 8 * B + 0.5
    css = """
#logo { position:absolute; left:50%; top:250px; width:760px; transform:translateX(-50%); border-radius:40px; box-shadow:0 30px 60px rgba(0,0,0,.45); }
#t { left:0; width:100%; text-align:center; top:610px; font-size:104px; }
#d { left:0; width:100%; text-align:center; top:760px; font-size:32px; }
#r1 { left:50%; top:400px; }
"""
    body = "\n".join([clip(0, dur, '<div id="bg" CLIPATTR></div>'), clip(1, dur, '<div id="shade" CLIPATTR></div>'),
                      clip(2, dur, '<div id="r1" class="ring" CLIPATTR></div>'), clip(3, dur, '<img id="logo" src="logo.png" CLIPATTR>'),
                      clip(4, dur, '<div id="t" class="title" CLIPATTR>Great Service, <span class="gold">Our Way</span></div>'),
                      clip(5, dur, '<div id="d" class="kicker" CLIPATTR>1 December 2026</div>')])
    js = """
  tl.fromTo('#r1', {scale:0, opacity:1}, {scale:60, opacity:0, duration:B*2, ease:'expo.out'}, 0);
  tl.from('#logo', {opacity:0, scale:1.25, duration:B, ease:'expo.out'}, 0);
  tl.from('#t', {opacity:0, y:50, duration:B, ease:'expo.out'}, B*2);
  tl.from('#d', {opacity:0, y:20, duration:B, ease:'power3.out'}, B*3);
"""
    return dur, page(dur, css, body, js)


def great():
    dur = 12 * B + 0.5
    colw, x0 = 340, 110
    css = f"""
#k {{ left:{x0}px; top:120px; font-size:26px; }}
#t {{ left:{x0}px; top:165px; font-size:84px; }}
#tm {{ position:absolute; left:{x0 + 4}px; top:268px; font-size:34px; color:{CREAM}; opacity:.85; font-style:italic; }}
.L {{ position:absolute; top:400px; width:{colw - 30}px; height:300px; border-radius:22px; background:{GREEN}; border:3px solid rgba(227,194,122,.55);
     display:flex; flex-direction:column; align-items:center; justify-content:center; }}
.L b {{ font-size:150px; line-height:1; color:{GOLD}; font-weight:700; }}
.L .en {{ font-size:44px; font-weight:700; margin-top:14px; }}
.L .ms {{ font-size:32px; margin-top:6px; color:{CREAM}; opacity:.8; font-style:italic; }}
#src {{ position:absolute; left:{x0}px; top:770px; font-size:24px; color:{CREAM}; opacity:.6; }}
"""
    body = [clip(0, dur, '<div id="bg" CLIPATTR></div>'), clip(1, dur, '<div id="shade" CLIPATTR></div>'),
            clip(2, dur, '<div id="k" class="kicker" CLIPATTR>The method</div>'),
            clip(3, dur, '<div id="t" class="title" CLIPATTR>This is <span class="gold">GREAT</span> service</div>'),
            clip(4, dur, '<div id="tm" CLIPATTR>Inilah servis GREAT</div>')]
    js = ["  tl.from('#k', {opacity:0, y:16, duration:.3}, 0.02);", "  tl.from('#t', {opacity:0, y:40, duration:.45, ease:'expo.out'}, B);",
          "  tl.from('#tm', {opacity:0, duration:.4}, B*2);"]
    for i, (l, en, ms) in enumerate(GREAT):
        body.append(clip(5 + i, dur, f'<div id="c{i}" class="L" style="left:{x0 + i * colw}px" CLIPATTR><b>{l}</b><div class="en">{en}</div><div class="ms">{ms}</div></div>'))
        js.append(f"  tl.from('#c{i}', {{opacity:0, y:70, scale:.9, duration:.4, ease:'back.out(1.7)'}}, B*{3 + i * 1.5});")
    return dur, page(dur, css, "\n".join(body), "\n".join(js))


SERVED = [("Sit at your table. Read the menu. Write your order.", "Duduk di meja anda. Baca menu. Tulis pesanan anda."),
          ("Round 1: our volunteers serve you.", "Pusingan 1: sukarelawan kita melayan anda."),
          ("Round 2: the same order, served again.", "Pusingan 2: pesanan yang sama, dilayan sekali lagi.")]


def served():
    """Verbatim from the facilitator's 'SEE IT' slide (photo m5e6f0d6b)."""
    dur = 12 * B + 0.5
    x0 = 150
    css = f"""
#k {{ left:{x0}px; top:120px; font-size:26px; }}
#t {{ left:{x0}px; top:165px; font-size:80px; }}
#tm {{ position:absolute; left:{x0 + 4}px; top:262px; font-size:34px; font-style:italic; opacity:.85; }}
.row {{ position:absolute; left:{x0}px; width:1620px; display:flex; align-items:center; gap:34px; padding:22px 30px; border-radius:20px;
       background:rgba(62,78,49,.82); border:2px solid rgba(227,194,122,.45); }}
.row b {{ font-size:80px; color:{GOLD}; width:70px; text-align:center; }}
.row .en {{ font-size:42px; font-weight:700; }}
.row .ms {{ font-size:30px; font-style:italic; opacity:.85; margin-top:6px; }}
"""
    body = [clip(0, dur, '<div id="bg" CLIPATTR></div>'), clip(1, dur, '<div id="shade" CLIPATTR></div>'),
            clip(2, dur, '<div id="k" class="kicker" CLIPATTR>The exercise</div>'),
            clip(3, dur, '<div id="t" class="title" CLIPATTR>Served Twice: <span class="gold">you are the guest</span></div>'),
            clip(4, dur, '<div id="tm" CLIPATTR>Dilayan Dua Kali: anda adalah pelanggan</div>')]
    js = ["  tl.from('#k', {opacity:0, y:16, duration:.3}, 0.02);", "  tl.from('#t', {opacity:0, y:40, duration:.45, ease:'expo.out'}, B);",
          "  tl.from('#tm', {opacity:0, duration:.4}, B*2);"]
    for i, (en, ms) in enumerate(SERVED):
        body.append(clip(5 + i, dur, f'<div id="r{i}" class="row" style="top:{370 + i * 190}px" CLIPATTR><b>{i + 1}</b><div><div class="en">{en}</div><div class="ms">{ms}</div></div></div>'))
        js.append(f"  tl.from('#r{i}', {{opacity:0, x:-60, duration:.45, ease:'power3.out'}}, B*{3 + i * 2});")
    return dur, page(dur, css, "\n".join(body), "\n".join(js))


def end():
    dur = 12 * B + 1.2
    css = """
#logo { position:absolute; left:50%; top:200px; width:820px; transform:translateX(-50%); border-radius:44px; box-shadow:0 30px 60px rgba(0,0,0,.5); }
#t { left:0; width:100%; text-align:center; top:580px; font-size:96px; }
#v { left:0; width:100%; text-align:center; top:715px; font-size:30px; }
#vm { position:absolute; left:0; width:100%; text-align:center; top:765px; font-size:28px; font-style:italic; opacity:.85; }
#d { left:0; width:100%; text-align:center; top:835px; font-size:28px; }
#r1, #r2 { left:50%; top:370px; }
#flash { position:absolute; inset:0; background:#fff; }
"""
    body = "\n".join([clip(0, dur, '<div id="bg" CLIPATTR></div>'), clip(1, dur, '<div id="shade" CLIPATTR></div>'),
                      clip(2, dur, '<div id="r1" class="ring" CLIPATTR></div>'), clip(3, dur, '<div id="r2" class="ring" CLIPATTR></div>'),
                      clip(4, dur, '<img id="logo" src="logo.png" CLIPATTR>'),
                      clip(5, dur, '<div id="t" class="title" CLIPATTR>Great Service, <span class="gold">Our Way</span></div>'),
                      clip(6, dur, '<div id="v" class="kicker" CLIPATTR>Greet · Recommend · Enjoy · Ask · Thank</div>'),
                      clip(7, dur, '<div id="vm" CLIPATTR>Sambut · Cadang · Nikmati · Tanya · Terima kasih</div>'),
                      clip(8, dur, '<div id="d" class="kicker" CLIPATTR>1 December 2026</div>'),
                      clip(9, dur, '<div id="flash" CLIPATTR></div>')])
    js = """
  tl.fromTo('#flash', {opacity:1}, {opacity:0, duration:.35, ease:'power2.out'}, 0);
  tl.fromTo('#r1', {scale:0, opacity:1}, {scale:70, opacity:0, duration:B*2, ease:'expo.out'}, 0);
  tl.fromTo('#r2', {scale:0, opacity:.8}, {scale:50, opacity:0, duration:B*2.5, ease:'expo.out'}, B*0.25);
  tl.from('#logo', {scale:2.0, opacity:0, duration:.32, ease:'expo.out'}, 0);
  tl.fromTo('#root', {x:-14}, {x:0, duration:.35, ease:'elastic.out(1,0.3)'}, 0.02);
  tl.from('#t', {opacity:0, y:40, duration:.4, ease:'expo.out'}, B*2);
  tl.from('#v', {opacity:0, y:20, duration:B, ease:'power3.out'}, B*3);
  tl.from('#vm', {opacity:0, y:20, duration:B, ease:'power3.out'}, B*3.5);
  tl.from('#d', {opacity:0, duration:.4}, B*4.5);
"""
    return dur, page(dur, css, body, js)


if __name__ == "__main__":
    for name, (dur, html), bg in (("title", title(), "bg-title.jpg"), ("great", great(), "bg-great.jpg"), ("served", served(), "bg-served.jpg"), ("end", end(), "bg-end.jpg")):
        d = ROOT / "graphics" / name
        (d / "vendor").mkdir(parents=True, exist_ok=True); (d / "fonts").mkdir(exist_ok=True)
        shutil.copy(REPO / "kit/vendor/gsap.min.js", d / "vendor/gsap.min.js")
        for wgt in (400, 600, 700):
            shutil.copy(REPO / f"kit/fonts/inter-latin-{wgt}-normal.woff2", d / "fonts")
        shutil.copy(REPO / "projects/example-reel/hyperframes.json", d / "hyperframes.json")
        (d / "meta.json").write_text(json.dumps({"id": f"amah-{name}", "name": f"amah-{name}"}))
        shutil.copy(ROOT / "brand" / "amah-logo-badge.png", d / "logo.png")
        shutil.copy(ROOT / "graphics" / bg, d / "bg.jpg")
        (d / "index.html").write_text(html)
        print(f"{dur:.3f} {d}")
