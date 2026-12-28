"""Draws the 8-bit profile README. Needs Pillow. Run: python3 build.py

Every picture is painted on a small pixel grid, then written as SVG paths, one per colour.
.github/workflows/farm.yml redraws the farm every day. To refresh it by hand first:
  gh api graphql -f query='{user(login:"yhogaa"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}' > contrib.json
"""
import json
import random
from datetime import date
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
OUT = ROOT / "assets"
W = 280
BIG = ImageFont.truetype(str(ROOT / "fonts/PressStart2P-Regular.ttf"), 8)
HUGE = ImageFont.truetype(str(ROOT / "fonts/PressStart2P-Regular.ttf"), 16)


class Lcd:
    """The classic 5x7 LCD letters, space to z: five bytes a letter, one per column, lowest bit on top."""
    COLS = bytes.fromhex(
        "0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649562050 0008070300 001C224100 0041221C00"
        "2A1C7F1C2A 08083E0808 0080703000 0808080808 0000606000 2010080402 3E5149453E 00427F4000 7249494946 2141494D33"
        "1814127F10 2745454539 3C4A494931 4121110907 3649494936 464949291E 0000140000 0040340000 0008142241 1414141414"
        "0041221408 0201590906 3E415D594E 7C1211127C 7F49494936 3E41414122 7F4141413E 7F49494941 7F09090901 3E41415173"
        "7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F021C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E"
        "7F09192946 2649494932 03017F0103 3F4040403F 1F2040201F 3F4038403F 6314081463 0304780403 6159494D43 007F414141"
        "0204081020 004141417F 0402010204 4040404040 0003070800 2054547840 7F28444438 3844444428 384444287F 3854545418"
        "00087E0902 18A4A49C78 7F08040478 00447D4000 2040403D00 7F10284400 00417F4000 7C04780478 7C08040478 3844444438"
        "FC18242418 18242418FC 7C08040408 4854545424 04043F4424 3C4040207C 1C2040201C 3C4030403C 4428102844 4C9090907C"
        "4464544C44".replace(" ", ""))

    def glyph(self, ch):
        i = (ord(ch) - 32) * 5
        cols = self.COLS[i:i + 5].strip(b"\0") if ch != " " else bytes(3)
        assert cols and i < len(self.COLS), ch
        return cols

    def getlength(self, s):
        return sum(len(self.glyph(c)) + 1 for c in s) - 1


BODY = Lcd()

INK, CREAM, PINK, ROSE, GOLD, MINT = "#1B1830", "#FFF4E0", "#E8506E", "#A8324F", "#F6C453", "#5FC9A0"
PANEL, SLOT, MUTED = "#262244", "#393463", "#B9B2DC"
THEME = {
    "day": dict(sky=["#8CC3E4", "#A6D2EA", "#C3E1EE", "#E2F0F0"], far="#9CC4D6", near="#78A9C2", lit="#B9DCE8",
                grass="#7DB46C", blade="#64994F", road="#D8C3A0", edge="#B99F78", soil="#9A6B4A", furrow="#7F563B", title=INK, under=CREAM),
    "night": dict(sky=["#15173A", "#1D2050", "#2A2C66", "#41397A"], far="#2B2E66", near="#1F2250", lit="#F6C453",
                  grass="#2F5D55", blade="#3F7568", road="#5B5480", edge="#443E68", soil="#5C4048", furrow="#483139", title=CREAM, under=ROSE),
}

YHOGA_TOP = """
....KKKKKK....
...KKKKKKKK...
..KKKKKKKKKK..
..KKKSSSSSKK..
..KKSSSSSSSK..
..KSSESSSES...
..KSSESSSES...
...SSSSSSSS...
...SSSSssS....
....SSSSS.....
...HHhWhHH....
..HHHHWHHHH...
..HHHHHHHHH...
..HhHHHHHhH...
..HhHHHHHhH...
..SShhhhhSS...
....PPPPP.....
"""
STAND = "....PPPPP.....\n....PP.PP.....\n....PP.PP.....\n....BBB.BBB..."
STRIDE = "...PPPPPPP....\n..PPP...PPP...\n..PP.....PP...\n..BBB....BBB.."
SKIN = dict(K="#3B2A2E", S="#EDB992", s="#CB8F6C", E="#1B1830", H=PINK, h=ROSE, W=CREAM, P="#4A5A94", B="#FFF4E0")


class Art:
    def __init__(self, w, h, bg=None):
        self.im = Image.new("RGBA", (w, h), bg or (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.d.fontmode = "1"
        self.w, self.h = w, h

    def r(self, x, y, w, h, c):
        self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)

    def oval(self, x, y, w, h, c):
        self.d.ellipse((x, y, x + w - 1, y + h - 1), fill=c)

    def t(self, x, y, s, c=CREAM, font=BODY, room=None):
        wide = font.getlength(s)
        assert wide <= (room or self.w - x), f"{s!r} is {wide} wide, room {room or self.w - x}"
        if font is not BODY:
            return self.d.text((x, y), s, font=font, fill=c)
        for ch in s:
            for col in font.glyph(ch):
                for j in range(8):
                    if col >> j & 1:
                        self.r(x, y + 2 + j, 1, 1, c)
                x += 1
            x += 1

    def mid(self, x, w, y, s, c=CREAM, font=BIG):
        self.t(x + int((w - font.getlength(s)) // 2), y, s, c, font, w)

    def map(self, x, y, rows, colours):
        for j, row in enumerate(rows.strip("\n").split("\n")):
            for i, ch in enumerate(row):
                if ch in colours:
                    self.r(x + i, y + j, 1, 1, colours[ch])

    def png(self, x, y, name, k=1):
        im = Image.open(ROOT / f"art/{name}.png").convert("RGBA")
        im = im.resize((im.width * k, im.height * k), 0)
        self.im.alpha_composite(im, (x, y))

    def panel(self, x, y, w, h, fill=PANEL, line=CREAM):
        self.r(x + 2, y, w - 4, h, line); self.r(x, y + 2, w, h - 4, line); self.r(x + 1, y + 1, w - 2, h - 2, line)
        self.r(x + 2, y + 2, w - 4, h - 4, fill)

    def svg(self):
        px, runs, out = self.im.load(), {}, {}
        for y in range(self.h):
            x = 0
            while x < self.w:
                c, a = px[x, y], x
                while x < self.w and px[x, y] == c:
                    x += 1
                if c[3]:
                    # Same run right above: grow that rectangle instead of starting a new one.
                    key = (a, x, c)
                    if key in runs and runs[key][0] + runs[key][1] == y:
                        runs[key][1] += 1
                    else:
                        runs[key] = box = [y, 1]
                        out.setdefault(c, []).append((a, x - a, box))
        return "".join(f'<path fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}" d="'
                       + "".join(f"M{x} {b[0]}h{w}v{b[1]}h-{w}z" for x, w, b in v) + '"/>' for c, v in out.items())


def save(name, w, h, body, title, css=""):
    style = f"<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>" if css else ""
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * 3}" height="{h * 3}" viewBox="0 0 {w} {h}" '
        f'shape-rendering="crispEdges" role="img"><title>{escape(title)}</title>{style}{body}</svg>')


def yhoga(legs=STAND):
    a = Art(14, 21)
    a.map(0, 0, YHOGA_TOP.strip("\n") + "\n" + legs, SKIN)
    return a.svg()


def walker(x, y):
    """Two leg frames; css classes a and b swap them while .go moves the group."""
    return (f'<g class="go"><g transform="translate({x} {y})"><g class="a">{yhoga()}</g>'
            f'<g class="b" opacity="0">{yhoga(STRIDE)}</g></g></g>')


def sky(a, h, th, seed=1):
    c = THEME[th]
    for i, s in enumerate(c["sky"]):
        a.r(0, h * i // 4, a.w, h // 4 + 1, s)
        if i:  # a dithered seam between the bands
            for x in range(0, a.w, 2):
                a.r(x, h * i // 4 - 1, 1, 1, s)
    rnd = random.Random(seed)
    if th == "night":
        for _ in range(a.w // 6):
            a.r(rnd.randrange(a.w), rnd.randrange(h * 2 // 3), 1, 1, rnd.choice([CREAM, MUTED]))


def cloud(a, x, y):
    a.r(x + 4, y, 10, 3, "#FFFFFF"); a.r(x, y + 3, 22, 4, "#FFFFFF"); a.r(x + 2, y + 7, 18, 1, "#D5E8F0")


def ground(a, y, h, th):
    c = THEME[th]
    a.r(0, y, a.w, h, c["road"]); a.r(0, y, a.w, 2, c["grass"]); a.r(0, y + 2, a.w, 1, c["edge"])
    for x in range(0, a.w, 5):
        a.r(x, y - 1, 1, 1, c["blade"])
    for x in range(4, a.w, 14):
        a.r(x, y + h // 2 + 1, 6, 1, c["edge"])


def windows(a, x, y, w, h, c, step=5, seed=3):
    rnd = random.Random(seed + x)
    for j in range(y, y + h - 2, step):
        for i in range(x, x + w - 1, 4):
            if rnd.random() < .55:
                a.r(i, j, 2, 2, c)


def skyline(a, base, th):
    c = THEME[th]
    rnd = random.Random(12)
    x = 0
    while x < a.w:
        w = rnd.randrange(12, 24)
        a.r(x, base - (h := rnd.randrange(18, 38)), w, h, c["far"])
        x += w + rnd.randrange(0, 5)
    for x, w, h in ((2, 16, 24), (22, 13, 33), (84, 17, 28), (105, 14, 38), (124, 20, 21)):
        a.r(x, base - h, w, h, c["near"]); windows(a, x + 2, base - h + 3, w - 2, h - 6, c["lit"])
    # Monas
    stone = "#EDE6D8" if th == "day" else "#8C86B8"
    a.r(48, base - 4, 26, 4, stone); a.r(51, base - 9, 20, 3, stone); a.r(56, base - 6, 10, 3, stone)
    a.r(59, base - 42, 4, 34, stone); a.r(60, base - 46, 2, 4, stone); a.r(57, base - 43, 8, 2, stone)
    a.r(59, base - 48, 4, 4, GOLD); a.r(60, base - 50, 2, 2, GOLD)


def office(a, x, base, w=76, h=48):
    a.r(x, base - h, w, h, "#F6D9DE"); a.r(x, base - h, w, 3, ROSE); a.r(x, base - 3, w, 3, "#D79AA6")
    a.r(x - 2, base - h + 5, w + 4, 13, PINK); a.r(x - 2, base - h + 17, w + 4, 1, ROSE)
    a.mid(x - 2, w + 4, base - h + 6, "aimasukptn", CREAM, BODY)
    for i in (6, 20, w - 30, w - 16):
        a.r(x + i, base - h + 23, 10, 10, INK); a.r(x + i + 1, base - h + 24, 8, 8, GOLD); a.r(x + i + 4, base - h + 24, 1, 8, INK)
    a.r(x + w // 2 - 6, base - 20, 13, 20, INK); a.r(x + w // 2 - 5, base - 19, 11, 19, "#6FA9C9"); a.r(x + w // 2, base - 19, 1, 19, INK)


def hero(th):
    base, h = 106, 164
    a = Art(W, h, INK)
    sky(a, base, th)
    if th == "day":
        a.oval(259, 6, 18, 18, GOLD); cloud(a, 14, 40); cloud(a, 150, 48)
    else:
        a.oval(259, 6, 18, 18, CREAM); a.oval(254, 4, 17, 17, THEME[th]["sky"][0])
    skyline(a, base, th); office(a, 198, base); ground(a, base, 14, th)
    c = THEME[th]
    x = 5
    a.t(x + 2, 14, "FADRIAN YHOGA P.", c["under"], HUGE); a.t(x, 12, "FADRIAN YHOGA P.", c["title"], HUGE)
    a.mid(0, W, 34, "PRODUCT ENGINEER", c["title"])
    a.panel(3, 121, 274, 41)
    lines = ["Hi, I'm Yhoga. I live in Jakarta and build",
             "aimasukptn, for students preparing for UTBK",
             "and TKA on their own."]
    body, css = a.svg(), []
    for i, s in enumerate(lines):
        row = Art(262, 11); row.t(0, 0, s)
        n = len(s)
        body += (f'<svg x="11" y="{124 + i * 12}" width="262" height="11">{row.svg()}'
                 f'<path class="t{i}" fill="{PANEL}" d="M-1 -1h264v18h-264z" transform="translate(264 0)"/></svg>')
        css.append(f".t{i}{{animation:type 1s steps({n}) {2.8 + i}s backwards}}")
    kak = Art(16, 16); kak.png(0, 0, "kakai")
    body += f'<g class="hop"><g transform="translate(172 {base - 15})">{kak.svg()}</g></g>' + walker(148, base - 20)
    css += ["@keyframes type{from{transform:translateX(0)}to{transform:translateX(264px)}}",
            "@keyframes go{from{transform:translateX(-164px)}to{transform:translateX(0)}}.go{animation:go 2.8s steps(41) backwards}",
            "@keyframes on{0%,49%{opacity:1}50%,to{opacity:0}}@keyframes off{0%,49%{opacity:0}50%,to{opacity:1}}",
            ".a{animation:on .28s step-end 10}.b{animation:off .28s step-end 10}",
            "@keyframes hop{0%,to{transform:translateY(0)}50%{transform:translateY(-5px)}}.hop{animation:hop .35s steps(3) 2.8s 3}"]
    save(f"hero-{th}", W, h, body, "Yhoga walks through pixel Jakarta to the aimasukptn office, where KakAI waits", "".join(css))


STAGES = [("Parfum", "Co-founder"), ("Moladin", "Intern"), ("Fasilkom UI", "Teaching"), ("Moladin", "Engineer"), ("aimasukptn", "Now")]


def stages(th):
    base, h = 66, 104
    a = Art(W, h, INK)
    sky(a, base, th, 4)
    if th == "day":
        cloud(a, 60, 8); cloud(a, 168, 14)
    xs = [30, 83, 136, 189, 245]
    # perfume shop
    a.r(8, 34, 38, 32, "#EBD9F2"); a.r(6, 31, 42, 5, "#8E6BB0"); a.r(12, 42, 14, 14, INK); a.r(13, 43, 12, 12, "#F7EEFB")
    a.r(16, 48, 6, 6, "#C08BE0"); a.r(18, 45, 2, 3, GOLD); a.r(31, 45, 10, 21, "#6B4A8A"); a.r(38, 55, 1, 2, GOLD)
    a.r(20, 20, 14, 11, "#C08BE0"); a.r(22, 22, 4, 5, "#EBD9F2"); a.r(24, 16, 6, 4, GOLD)
    # Moladin twice: a small floor, then a taller one
    for x, top in ((62, 34), (170, 18)):
        a.r(x, top, 38, base - top, "#C9DDF0"); a.r(x, top, 38, 3, "#3E6FA8")
        for y in range(top + 6, 50, 9):
            for i in range(4, 34, 8):
                a.r(x + i, y, 5, 5, "#3E6FA8"); a.r(x + i, y, 5, 1, "#8FB6DC")
        a.r(x + 14, 53, 10, 13, INK); a.r(x + 15, 54, 8, 12, "#6FA9C9")
    # campus
    a.r(112, 40, 46, 26, "#F1E3C4")
    for i in range(12):
        a.r(135 - i * 2 - 2, 28 + i, i * 4 + 4, 1, "#B4553F")
    for i in (116, 124, 142, 150):
        a.r(i, 43, 4, 20, "#FFFDF4"); a.r(i + 3, 43, 1, 20, "#CDB98F")
    a.r(130, 49, 10, 17, "#6B4A36"); a.r(112, 63, 46, 3, "#CDB98F"); a.r(135, 16, 1, 12, INK); a.r(136, 16, 10, 6, GOLD)
    # aimasukptn
    a.r(222, 16, 46, 50, "#F6D9DE"); a.r(220, 13, 50, 5, PINK)
    for y in (22, 33):
        for i in (226, 239, 252):
            a.r(i, y, 9, 8, INK); a.r(i + 1, y + 1, 7, 6, GOLD)
    a.r(238, 48, 14, 18, INK); a.r(239, 49, 12, 17, "#6FA9C9"); a.r(245, 49, 1, 17, INK)
    a.r(245, 2, 1, 11, INK if th == "day" else CREAM); a.r(246, 2, 11, 7, PINK); a.r(248, 4, 3, 2, CREAM)
    ground(a, base, 12, th)
    for i, x in enumerate(xs):
        a.r(x - 3, 71, 7, 5, INK); a.r(x - 2, 72, 5, 3, PINK if i == 4 else GOLD)
        top, low = STAGES[i]
        a.mid(x - 28, 58 if i < 4 else 62, 80, top, CREAM, BODY); a.mid(x - 28, 58 if i < 4 else 62, 91, low, GOLD if i == 4 else MUTED, BODY)
    # One slow walk past every stage, a stop at each, a long rest at the last.
    stops = [(0, 0), (6, 0), (12, 53), (18, 53), (24, 106), (30, 106), (36, 159), (42, 159), (48, 215), (98, 215), (98.01, 0), (100, 0)]
    css = ("@keyframes go{" + "".join(f"{p}%{{transform:translateX({x - 215}px)}}" for p, x in stops) + "}.go{animation:go 20s linear infinite}"
           "@keyframes stride{" + "".join(f"{p}%{{opacity:{o}}}" for p, o in stride(stops)) + "}"
           "@keyframes still{" + "".join(f"{p}%{{opacity:{1 - o}}}" for p, o in stride(stops)) + "}"
           ".a{animation:still 20s step-end infinite}.b{animation:stride 20s step-end infinite}")
    save(f"stages-{th}", W, h, a.svg() + walker(xs[4] - 7, base - 16), "Five stages on one street, from Parfum Orang Biasa to aimasukptn", css)


def stride(stops):
    """Legs move only between two different places."""
    out = [(0, 0)]
    for (p, x), (q, y) in zip(stops, stops[1:]):
        if x != y and q - p > 1:
            n = 6
            out += [(round(p + (q - p) * k / n, 2), (k + 1) % 2) for k in range(n)] + [(q, 0)]
    return out + [(100, 0)]


ITEMS = [
    ("LANGUAGES", "scroll", "TypeScript, JavaScript, SQL, Java, Dart"),
    ("MOBILE", "phone", "React Native, Expo, EAS Build, Flutter"),
    ("WEB", "globe", "React, Next.js, Tailwind CSS, Vercel"),
    ("DATA", "chest", "Supabase, MySQL, PostgreSQL, Deno edge functions"),
    ("AI", "wand", "Claude Code, Gemini API, pgvector (RAG)"),
    ("PRODUCT", "brush", "Figma, Linear, RevenueCat, GitHub"),
]


def wrap(s, room):
    lines = [""]
    for word in s.split():
        longer = f"{lines[-1]} {word}".strip()
        if BODY.getlength(longer) > room:
            lines.append(word)
        else:
            lines[-1] = longer
    assert len(lines) <= 3 and all(lines), lines
    return lines


def item_icon(a, x, y, kind):
    r = lambda i, j, w, h, c: a.r(x + i, y + j, w, h, c)
    if kind == "scroll":
        r(2, 2, 13, 13, "#F1DDB0"); r(1, 1, 15, 3, "#CDA867"); r(1, 13, 15, 3, "#CDA867")
        for j in (6, 8, 10): r(4, j, 9 - j % 4, 1, "#8A6246")
    elif kind == "phone":
        r(4, 0, 9, 17, CREAM); r(5, 2, 7, 11, "#6FA9C9"); r(6, 4, 3, 3, PINK); r(6, 9, 5, 1, CREAM); r(8, 14, 1, 2, INK)
    elif kind == "globe":
        a.oval(x + 1, y + 1, 15, 15, "#6FA9C9"); r(4, 4, 5, 4, MINT); r(9, 9, 4, 4, MINT); r(5, 11, 2, 2, MINT); r(10, 4, 3, 2, MINT)
    elif kind == "chest":
        r(1, 4, 15, 12, "#8A5A3C"); r(1, 4, 15, 2, "#B97B4F"); r(1, 9, 15, 1, INK); r(3, 4, 1, 12, GOLD); r(13, 4, 1, 12, GOLD); r(7, 8, 3, 4, GOLD)
    elif kind == "wand":
        for k in range(10): r(2 + k, 14 - k, 2, 2, "#8A5A3C")
        r(11, 1, 2, 6, GOLD); r(9, 3, 6, 2, GOLD); r(5, 3, 1, 1, CREAM); r(14, 10, 1, 1, CREAM)
    else:
        for k in range(8): r(8 + k, 8 - k, 2, 2, GOLD)
        r(5, 9, 4, 3, "#BDBDBD"); r(2, 11, 5, 4, PINK); r(1, 14, 3, 2, PINK)


def items():
    a = Art(W, 172); a.panel(0, 0, W, 172)
    for i, (name, icon, what) in enumerate(ITEMS):
        x, y = 8 + (i % 2) * 134, 8 + (i // 2) * 53
        a.r(x, y, 130, 50, SLOT); a.r(x + 4, y + 14, 21, 21, INK); item_icon(a, x + 6, y + 16, icon)
        a.t(x + 30, y + 4, name, GOLD, BIG)
        for k, s in enumerate(wrap(what, 98)):
            a.t(x + 30, y + 13 + k * 11, s)
    save("items", W, 172, a.svg(), "Inventory: " + "; ".join(f"{n}: {l}" for n, _, l in ITEMS))


def farm(th):
    cal = json.loads((ROOT / "contrib.json").read_text())["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    c, base, h = THEME[th], 38, 104
    a = Art(W, h, INK)
    sky(a, base, th, 9)
    if th == "day":
        cloud(a, 120, 8)
    a.r(0, base, W, h - base, c["grass"])
    for x in range(3, W, 9):
        a.r(x, base - 1, 1, 1, c["blade"]); a.r(x + 4, base + 5 + x % 3, 2, 1, c["blade"])
    # barn and fence
    a.r(236, 14, 30, 28, "#B4453F"); a.r(232, 12, 38, 4, "#7C2E33"); a.r(239, 8, 24, 4, "#7C2E33"); a.r(245, 26, 12, 16, CREAM); a.r(247, 28, 8, 14, "#7C2E33")
    for x in range(60, 228, 10):
        a.r(x, 32, 2, 9, "#C99A6B")
    a.r(60, 34, 168, 1, "#C99A6B"); a.r(60, 38, 168, 1, "#C99A6B")
    gx, gy = 7, 49
    a.r(gx - 3, gy - 3, 53 * 5 + 5, 7 * 5 + 5, c["furrow"])
    for k, week in enumerate(cal["weeks"]):
        for day in week["contributionDays"]:
            x, y = gx + k * 5, gy + (date.fromisoformat(day["date"]).weekday() + 1) % 7 * 5
            a.r(x, y, 4, 4, c["soil"])
            lv = day["contributionLevel"]
            if lv == "FIRST_QUARTILE":
                a.r(x + 1, y + 2, 1, 2, "#8FD07A"); a.r(x + 2, y + 1, 1, 1, "#8FD07A")
            elif lv == "SECOND_QUARTILE":
                a.r(x + 1, y, 2, 4, "#5DB35A"); a.r(x, y + 1, 4, 1, "#8FD07A")
            elif lv == "THIRD_QUARTILE":
                a.r(x, y, 4, 4, "#4E9E50"); a.r(x + 1, y + 1, 2, 2, GOLD)
            elif lv == "FOURTH_QUARTILE":
                a.r(x, y, 4, 4, "#4E9E50"); a.r(x, y + 1, 4, 3, PINK); a.r(x + 1, y + 1, 1, 1, CREAM)
    days = [d["date"] for w in cal["weeks"] for d in w["contributionDays"]]
    nice = lambda s: f"{date.fromisoformat(s):%-d %b %Y}"
    a.r(0, 90, W, 14, PANEL)
    a.t(7, 94, f"{cal['totalContributions']:,} CONTRIBUTIONS IN A YEAR", CREAM, BIG)
    a.png(20, 25, "kakai"); a.map(37, 32, "..TTTT..\nTTTTTT.T\n.TTTTTT.\n.TTTT...", {"T": MINT})
    drops = f'<path class="d" fill="#6FC3E8" d="M46 36h1v2h-1zM48 39h1v2h-1zM45 41h1v2h-1z"/>'
    save(f"farm-{th}", W, h, a.svg() + drops, f"Contributions from {nice(days[0])} to {nice(days[-1])}, grown as crops. KakAI waters them",
         "@keyframes d{0%,to{opacity:1}50%{opacity:0}}.d{animation:d 1.2s step-end infinite}")


SHOPS = [
    ("YUKMASAK", "#E07B39", "pan", "Recipes from what is already in your fridge."),
    ("SETAHUN.ID", "#5B8DD0", "dots", "A year of moods as a dot calendar, with AI notes."),
    ("GYMYUK", "#3F9C6E", "bar", "A gym training tracker with exercise guides."),
    ("ANA & CO", "#C45FA0", "bag", "Where creators join brand affiliate programs."),
    ("AV'S PORTAL", "#2F8FA8", "wave", "A flood map with real-time and historical data."),
    ("LANCAR", "#B98A2E", "till", "A point-of-sale system for small businesses."),
]


def goods(a, x, y, kind, c):
    r = lambda i, j, w, h, q: a.r(x + i, y + j, w, h, q)
    if kind == "pan":
        a.oval(x + 6, y + 3, 24, 13, INK); a.oval(x + 8, y + 4, 20, 9, "#5A5566"); a.oval(x + 12, y + 5, 11, 6, CREAM); r(16, 7, 3, 2, GOLD); r(30, 8, 13, 3, "#8A5A3C")
    elif kind == "dots":
        for i in range(50):
            r(3 + i % 10 * 4, i // 10 * 4, 3, 3, [PINK, GOLD, MINT, "#6FA9C9", "#C9C3B4"][i * 7 % 13 % 5])
    elif kind == "bar":
        r(6, 9, 34, 2, "#6B6675")
        for i, h in ((4, 8), (8, 14), (34, 14), (38, 8)): r(i, 10 - h // 2, 4, h, INK)
    elif kind == "bag":
        r(8, 5, 14, 13, PINK); r(11, 2, 8, 1, INK); r(11, 3, 1, 4, INK); r(18, 3, 1, 4, INK); r(26, 8, 12, 10, GOLD); r(31, 8, 2, 10, CREAM); r(26, 5, 5, 3, CREAM); r(33, 5, 5, 3, CREAM)
    elif kind == "wave":
        r(2, 0, 42, 18, "#CFE3C0"); r(28, 0, 16, 6, "#A9CC97")
        for i in range(42): r(2 + i, 9 + (i // 4 % 2), 1, 5, "#4F9BD0")
        r(12, 2, 5, 4, PINK); r(14, 6, 1, 2, PINK)
    else:
        r(10, 8, 26, 10, INK); r(12, 10, 22, 6, "#8C86A0"); r(14, 0, 14, 8, INK); r(15, 1, 12, 5, MINT)
        for i in range(14, 32, 4): r(i, 12, 2, 2, CREAM)


def shop(i, th):
    name, col, kind, desc = SHOPS[i]
    w, h = 138, 100
    a = Art(w, h, INK); sky(a, 60, th, i + 20)
    a.r(6, 6, 126, 54, "#F1E3C4"); a.r(6, 5, 126, 16, col); a.r(7, 6, 124, 15, INK); a.mid(6, 126, 10, name, GOLD)
    for k, x in enumerate(range(4, 134, 10)):
        q = col if k % 2 == 0 else CREAM
        a.r(x, 21, 10, 7, q); a.r(x + 1, 28, 8, 1, q)
    a.r(14, 32, 52, 24, INK); a.r(15, 33, 50, 22, "#FFFDF4"); goods(a, x=17, y=35, kind=kind, c=col)
    a.r(94, 33, 22, 27, INK); a.r(96, 35, 18, 25, col); a.r(99, 38, 12, 9, "#CFE8F2"); a.r(110, 50, 2, 2, GOLD)
    ground(a, 60, 7, th)
    a.r(0, 67, w, 33, PANEL)
    lines = wrap(desc, w - 10)
    top = 67 + (33 - len(lines) * 10) // 2
    for k, s in enumerate(lines):
        a.t(5, top + k * 10, s)
    save(f"shop-{i + 1}-{th}", w, h, a.svg(), f"{name}: {desc}")


FOX = """
KK..........KK..
KBK........KBK..
KBBK......KBBK..
KBBBKKKKKKBBBK..
KBBBBBBBBBBBBK..
KBBWWBBBBWWBBK..
KBBWKBBBBKWBBK..
KBBWKBWWBKWBBK..
.KBBWWKKWWBBK...
.KBBWKRRKWBBK...
..KBBWRRWBBK....
..KOOOOOOOOK.KK.
.KBBOOOOOOBBKBBK
.KBKBBWWBBKBKBBK
..K.KBBBBK.KBBK.
....KBKKBK..KK..
....KKK.KKK.....
"""
PUMPKIN = """
.....LL..GG.......
......LLGG........
....KKKGGKKKKK....
..KKOOoOOOoOOOKK..
.KOOoOOOoOOOoOOOK.
.KOYYoOOoOOoYYOOK.
KOOYYYOOoOOYYYoOOK
KOoOYYYOoOYYYOoOOK
KOoOOOoOOoOOOOoOOK
KOoKOoOOoOOoOKoOOK
KOoKKKOKKKOKKKoOOK
.KOKDDKDDDKDDKOOK.
.KOoKDDDKDDDKoOOK.
..KKOKKKOKKKOOKK..
....KKKKKKKKKK....
...GK..GG..KG.....
..GG...GG...GG....
"""


def sprite(rows, colours, k):
    """A sprite map as SVG paths, k units a pixel."""
    rows = rows.strip("\n")
    w, h = max(map(len, rows.split("\n"))), rows.count("\n") + 1
    a = Art(w, h)
    a.map(0, 0, rows, colours)
    a.im, a.w, a.h = a.im.resize((w * k, h * k), 0), w * k, h * k
    return a.svg()


def game(th):
    c, base, h = THEME[th], 84, 104
    a = Art(W, h, INK); sky(a, base, th, 41)
    if th == "day":
        cloud(a, 176, 8); cloud(a, 252, 16)
    for x in (180, 262):  # round island trees
        a.r(x + 5, 66, 4, 18, "#8A6246"); a.oval(x - 3, 48, 20, 20, c["blade"]); a.oval(x, 50, 11, 9, c["grass"])
    a.r(0, base, W, 20, c["grass"])
    for x in range(2, W, 7):
        a.r(x, base + 3 + x % 11, 2, 1, c["blade"])
    a.panel(6, 6, 162, 92)
    a.t(14, 14, "MONSTER INDUSTRIES", GOLD, BIG)
    for k, line in enumerate(wrap("My Roblox game. Raise pet monsters and fight giant bosses with friends.", 146)):
        a.t(14, 27 + k * 12, line)
    a.r(14, 70, 100, 20, INK); a.r(16, 72, 96, 16, PINK); a.r(16, 85, 96, 3, ROSE); a.r(16, 72, 96, 1, CREAM)
    a.mid(14, 100, 75, "PLAY FREE")
    boss = sprite(PUMPKIN, dict(K=INK, O="#F0862E", o="#C9621B", Y="#A6F04A", D="#5A1F2A", G="#4E8F4A", L="#7FCB62"), 3)
    fox = sprite(FOX, dict(K=INK, B="#3C8DE0", W=CREAM, R=PINK, O="#F08A3C"), 2)
    body = (a.svg() + f'<g class="m"><g transform="translate(218 24)">{boss}</g></g>'
            f'<g class="f"><g transform="translate(180 60)">{fox}</g></g>')
    save(f"game-{th}", W, h, body, "Monster Industries, a Roblox game: a blue fox runs from a giant pumpkin boss",
         "@keyframes m{0%,to{transform:translateY(0)}50%{transform:translateY(-3px)}}"
         ".m{animation:m 1.6s steps(3) infinite}.f{animation:m .8s steps(3) infinite}")


def footer(th):
    rows = (ROOT / "qr-cv.txt").read_text().split()
    n, base, h = len(rows), 92, 106
    a = Art(W, h, INK); sky(a, base, th, 31)
    if th == "day":
        cloud(a, 30, 12)
    skyline(a, base, th)
    side = n * 2 + 16  # two units a module, four modules of quiet zone
    x, y = W - side - 8, 4
    a.r(x + 10, y + side, 4, base - y - side, "#8A6246"); a.r(x + side - 14, y + side, 4, base - y - side, "#8A6246")
    a.r(x - 2, y - 2, side + 4, side + 4, INK); a.r(x, y, side, side, "#FFFFFF")
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "1":
                a.r(x + 8 + i * 2, y + 8 + j * 2, 2, 2, "#000000")
    ground(a, base, 14, th)
    a.panel(8, 8, 150, 34); a.t(16, 14, "SCAN FOR MY CV", GOLD, BIG); a.t(16, 25, "or click the billboard", CREAM, BODY)
    k = Art(16, 16); k.png(0, 0, "kakai-designer")
    save(f"footer-{th}", W, h, a.svg() + f'<g transform="translate(158 {base - 20})">{yhoga()}</g><g transform="translate(138 {base - 15})">{k.svg()}</g>',
         "A billboard with a QR code to the CV")


def button(key, label, w, col=PINK, dark=ROSE):
    a = Art(w, 20)
    a.r(1, 0, w - 2, 20, INK); a.r(0, 1, w, 18, INK); a.r(2, 2, w - 4, 16, col); a.r(2, 15, w - 4, 3, dark); a.r(2, 2, w - 4, 1, CREAM)
    a.mid(0, w, 5, label, CREAM if col != GOLD else INK)
    save(f"btn-{key}", w, 20, a.svg(), label)


OUT.mkdir(exist_ok=True)
for old in OUT.glob("*.svg"):
    old.unlink()
for th in THEME:
    hero(th); stages(th); farm(th); game(th); footer(th)
    for i in range(len(SHOPS)):
        shop(i, th)
items()
for key, label in (("stages", "STAGES"), ("items", "ITEMS"), ("farm", "FARM"), ("shops", "SHOPS")):
    button(key, label, 68, GOLD, "#C4902B")
for key, label in (("app", "APP"), ("website", "SITE"), ("email", "MAIL"), ("linkedin", "IN"), ("instagram", "IG"), ("cv", "CV")):
    button(key, label, 45)
print("built", len(list(OUT.glob("*.svg"))), "files,", sum(f.stat().st_size for f in OUT.glob("*.svg")) // 1024, "KB")
