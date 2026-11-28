"""v4 graphics (landscape): title slam, chapter cards, Padlet board, BANG logo finale. Beat-locked at 124 BPM.
Facts: C.A.R.E words (owner), dates 27-28 Nov 2026 (owner/Padlet title), Padlet title, columns, post titles/text verbatim and
'Putri Anis + 40' contributors as shown on the board header (scraped 28 Nov 2026)."""
import json, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_graphics import BASE_CSS, page, clip, GOLD, CREAM, INK, REPO, ROOT  # reuse look + helpers

B = 60 / 124
W, H = 1920, 1080
EMOJI = "'Noto Color Emoji'"


def title():
    beats = 8; dur = beats * B + 0.5
    css = f"""
#logo {{ position:absolute; left:50%; top:330px; width:900px; transform:translateX(-50%); }}
#t {{ left:0; width:100%; text-align:center; top:520px; font-size:118px; }}
#d {{ left:0; width:100%; text-align:center; top:690px; font-size:34px; }}
#ring {{ position:absolute; left:50%; top:560px; width:40px; height:40px; margin:-20px 0 0 -20px; border:4px solid {GOLD}; border-radius:50%; }}
"""
    body = [clip(0, dur, '<div id="bg" CLIPATTR></div>'), clip(1, dur, '<div id="shade" CLIPATTR></div>'),
            clip(2, dur, '<div id="ring" CLIPATTR></div>'),
            clip(3, dur, '<img id="logo" src="logo.png" CLIPATTR>'),
            clip(4, dur, '<div id="t" class="title" CLIPATTR><span class="gold">C.A.R.E</span> in Action</div>'),
            clip(5, dur, '<div id="d" class="kicker" CLIPATTR>KPJ Healthcare Teambuilding · 27–28 Nov 2026</div>')]
    js = """
  tl.fromTo('#ring', {scale:0, opacity:1}, {scale:60, opacity:0, duration:B*2, ease:'expo.out'}, 0);
  tl.from('#logo', {opacity:0, scale:1.25, filter:'blur(12px)', duration:B*1, ease:'expo.out'}, 0);
  tl.from('#t', {opacity:0, y:50, scale:1.08, duration:B, ease:'expo.out'}, B*2);
  tl.from('#d', {opacity:0, y:24, duration:B*1.2, ease:'power3.out'}, B*3);
"""
    return dur, page(W, H, dur, css, "\n".join(body), js)


def chapter(day, date, sub):
    beats = 4; dur = beats * B + 0.5
    css = f"""
#n {{ left:140px; top:330px; font-size:220px; color:{GOLD}; }}
#t {{ left:150px; top:600px; font-size:64px; }}
#s {{ left:154px; top:700px; font-size:30px; }}
#bar {{ left:150px; top:585px; width:620px; height:6px; }}
"""
    body = [clip(0, dur, '<div id="bg" CLIPATTR></div>'), clip(1, dur, '<div id="shade" CLIPATTR></div>'),
            clip(2, dur, f'<div id="n" class="title" CLIPATTR>Day {day}</div>'),
            clip(3, dur, '<div id="bar" class="rule" CLIPATTR></div>'),
            clip(4, dur, f'<div id="t" class="title" CLIPATTR>{date}</div>'),
            clip(5, dur, f'<div id="s" class="kicker" CLIPATTR>{sub}</div>')]
    js = """
  tl.from('#n', {opacity:0, x:-120, duration:.45, ease:'expo.out'}, 0);
  tl.from('#bar', {scaleX:0, duration:B, ease:'power2.inOut'}, B);
  tl.from('#t', {opacity:0, y:30, duration:.4, ease:'power3.out'}, B*1.2);
  tl.from('#s', {opacity:0, duration:.4}, B*2);
"""
    return dur, page(W, H, dur, css, "\n".join(body), js)


POSTS = [  # (column, author, title, body) verbatim from the board
    (0, "Yaya", "Team 1", "Magic Mirror on the wall"),
    (0, "Compassionate Llama", "Team 2", "In action!!!! 💪🏻"),
    (0, "Compassionate Llama", "Morning", "Auuummmm 🐯"),
    (0, "Yaya", "The gorgeous Ms Mu", ""),
    (3, "CtIsha", "Starting a reflection", "Starting a new chapter"),
    (3, "Una", "", "Reflection"),
]
COLS = ["Committed", "Accountable", "Respectful", "Excellent"]


def padlet():
    beats = 24; dur = beats * B + 0.5
    x0, colw, rowh = 120, 560, 250
    css = f"""
@font-face {{ font-family: 'Noto Color Emoji'; src: url(fonts/NotoColorEmoji.ttf) format("truetype"); }}
#k {{ left:{x0}px; top:70px; font-size:24px; }}
#t {{ left:{x0}px; top:110px; font-size:66px; }}
#meta {{ position:absolute; left:{x0}px; top:200px; font-size:26px; color:{CREAM}; opacity:.85; }}
.chips {{ position:absolute; left:{x0}px; top:265px; display:flex; gap:14px; }}
.chip {{ font-weight:700; font-size:22px; letter-spacing:.08em; text-transform:uppercase; color:{INK}; background:{GOLD}; border-radius:99px; padding:8px 18px; }}
.card {{ position:absolute; width:{colw - 30}px; background:#FBF7F0; color:#1d1a16; border-radius:16px; padding:20px 24px; box-shadow:0 16px 36px rgba(0,0,0,.38); }}
.card .tag {{ display:inline-block; font-size:15px; font-weight:700; letter-spacing:.1em; text-transform:uppercase; color:#7a5c2e; background:#F1E3C8; border-radius:99px; padding:4px 10px; }}
.card .a {{ font-size:18px; color:#6E6151; font-weight:600; margin-top:10px; }}
.card h4 {{ font-size:34px; font-weight:700; margin-top:4px; line-height:1.15; font-family: Inter, {EMOJI}, sans-serif; }}
.card p {{ font-size:30px; margin-top:4px; line-height:1.2; font-family: Inter, {EMOJI}, sans-serif; }}
"""
    body = [clip(0, dur, '<div id="bg" CLIPATTR></div>'), clip(1, dur, '<div id="shade" CLIPATTR></div>'),
            clip(2, dur, '<div id="k" class="kicker" CLIPATTR>From the team Padlet</div>'),
            clip(3, dur, '<div id="t" class="title" CLIPATTR>Moments of <span class="gold">C.A.R.E</span> in Action</div>'),
            clip(4, dur, '<div id="meta" CLIPATTR>27–28 Nov 2026 · Putri Anis + 40 contributors</div>'),
            clip(5, dur, '<div id="chips" class="chips" CLIPATTR>' + "".join(f'<span class="chip">{c}</span>' for c in COLS) + '</div>')]
    js = ["  tl.from('#k', {opacity:0, y:16, duration:.3}, 0.02);",
          "  tl.from('#t', {opacity:0, y:36, duration:.45, ease:'expo.out'}, B);",
          "  tl.from('#meta', {opacity:0, duration:.4}, B*2);",
          "  tl.from('#chips .chip', {opacity:0, y:14, duration:.3, stagger:B, ease:'power3.out'}, B*3);"]
    for j, (ci, a, t, b) in enumerate(POSTS):
        x, y = x0 + (j % 3) * colw, 360 + (j // 3) * rowh
        inner = f'<span class="tag">{COLS[ci]}</span><div class="a">{a}</div>' + (f"<h4>{t}</h4>" if t else "") + (f"<p>{b}</p>" if b else "")
        rot = [-1.5, 1.2, -0.8, 1.6, -1.1, 0.9][j]
        body.append(clip(6 + j, dur, f'<div id="p{j}" class="card" style="left:{x}px;top:{y}px;transform:rotate({rot}deg)" CLIPATTR>{inner}</div>'))
        js.append(f"  tl.from('#p{j}', {{opacity:0, y:70, scale:.88, duration:.45, ease:'back.out(1.6)'}}, B*{7 + j * 2});")
    js.append(f"  tl.to('#root', {{scale:1.04, duration:{dur:.3f}, ease:'none'}}, 0);")
    return dur, page(W, H, dur, css, "\n".join(body), "\n".join(js))


def bang():
    beats = 12; dur = beats * B + 1.2
    css = f"""
#logo {{ position:absolute; left:50%; top:300px; width:980px; transform:translateX(-50%); }}
#t {{ left:0; width:100%; text-align:center; top:520px; font-size:112px; }}
#v {{ left:0; width:100%; text-align:center; top:680px; font-size:30px; }}
#d {{ left:0; width:100%; text-align:center; top:745px; font-size:30px; }}
.ring {{ position:absolute; left:50%; top:420px; width:40px; height:40px; margin:-20px 0 0 -20px; border:5px solid {GOLD}; border-radius:50%; }}
#flash {{ position:absolute; inset:0; background:#fff; }}
"""
    body = [clip(0, dur, '<div id="bg" CLIPATTR></div>'), clip(1, dur, '<div id="shade" CLIPATTR></div>'),
            clip(2, dur, '<div id="r1" class="ring" CLIPATTR></div>'), clip(3, dur, '<div id="r2" class="ring" CLIPATTR></div>'),
            clip(4, dur, '<img id="logo" src="logo.png" CLIPATTR>'),
            clip(5, dur, '<div id="t" class="title" CLIPATTR><span class="gold">C.A.R.E</span> in Action</div>'),
            clip(6, dur, '<div id="v" class="kicker" CLIPATTR>Committed · Accountable · Respectful · Excellent</div>'),
            clip(7, dur, '<div id="d" class="kicker" CLIPATTR>27–28 Nov 2026</div>'),
            clip(8, dur, '<div id="flash" CLIPATTR></div>')]
    js = """
  tl.fromTo('#flash', {opacity:1}, {opacity:0, duration:.35, ease:'power2.out'}, 0);
  tl.fromTo('#r1', {scale:0, opacity:1}, {scale:70, opacity:0, duration:B*2, ease:'expo.out'}, 0);
  tl.fromTo('#r2', {scale:0, opacity:.8}, {scale:50, opacity:0, duration:B*2.5, ease:'expo.out'}, B*0.25);
  tl.from('#logo', {scale:2.2, opacity:0, duration:.32, ease:'expo.out'}, 0);
  tl.fromTo('#root', {x:-14}, {x:0, duration:.35, ease:'elastic.out(1,0.3)'}, 0.02);
  tl.from('#t', {opacity:0, y:40, duration:.4, ease:'expo.out'}, B*2);
  tl.from('#v', {opacity:0, y:24, duration:B*1.2, ease:'power3.out'}, B*3);
  tl.from('#d', {opacity:0, duration:.4}, B*4);
"""
    return dur, page(W, H, dur, css, "\n".join(body), js)


if __name__ == "__main__":
    bgs = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    jobs = {"title": title(), "chapter-day1": chapter(1, "27 November 2026", "Building the tribe"),
            "chapter-day2": chapter(2, "28 November 2026", "Champions of C.A.R.E"), "padlet": padlet(), "bang": bang()}
    for name, (dur, html) in jobs.items():
        d = ROOT / "graphics" / f"v4-{name}"
        (d / "vendor").mkdir(parents=True, exist_ok=True); (d / "fonts").mkdir(exist_ok=True)
        shutil.copy(REPO / "kit/vendor/gsap.min.js", d / "vendor/gsap.min.js")
        for wgt in (400, 600, 700):
            shutil.copy(REPO / f"kit/fonts/inter-latin-{wgt}-normal.woff2", d / "fonts")
        shutil.copy(REPO / "projects/example-reel/hyperframes.json", d / "hyperframes.json")
        if name == "padlet":
            shutil.copy("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", d / "fonts")
        (d / "meta.json").write_text(json.dumps({"id": f"kpj-v4-{name}", "name": f"kpj-v4-{name}"}))
        shutil.copy(ROOT / "brand" / "kpj-logo-white.png", d / "logo.png")
        shutil.copy(ROOT / "graphics" / bgs.get(name, "bg-care-landscape.jpg"), d / "bg.jpg")
        (d / "index.html").write_text(html)
        print(f"{dur:.3f} {d}")
