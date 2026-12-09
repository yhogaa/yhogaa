"""Builds the answer-sheet SVGs for the profile README. Run: python3 build.py"""
import sys
from datetime import date
from html import escape
from pathlib import Path
from textwrap import wrap

PAPER, INK, LEAD, FAINT = "#FBF7EF", "#C63A55", "#232323", "#E9B9C2"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
OUT = Path(__file__).parent / "assets"
W = 896

STYLE = f"""<style>
  text {{ font-family: {MONO}; }}
  .ink {{ fill: {INK}; }} .lead {{ fill: {LEAD}; }}
  .ring {{ fill: none; stroke: {INK}; stroke-width: .9; }}
  .box {{ fill: none; stroke: {INK}; stroke-width: .9; }}
  .dot {{ fill: {LEAD}; animation: pencil .25s ease-out both; }}
  .sig {{ fill: none; stroke: {LEAD}; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round;
          stroke-dasharray: 600; animation: sign 1.6s ease-in-out both; }}
  @keyframes pencil {{ from {{ opacity: 0; transform: scale(.4); }} to {{ opacity: 1; transform: scale(1); }} }}
  @keyframes sign {{ from {{ stroke-dashoffset: 600; }} to {{ stroke-dashoffset: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ .dot, .sig {{ animation: none; }} }}
</style>"""


def t(x, y, s, size, cls="lead", **kw):
    attrs = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in kw.items())
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}"{attrs}>{escape(s)}</text>'


def sheet(w, h, body, title):
    # Timing marks down the left edge, like the OMR track on a real sheet.
    marks = "".join(f'<rect x="10" y="{y}" width="9" height="4" class="lead"/>' for y in range(28, h - 20, 18))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f"<title>{escape(title)}</title>{STYLE}"
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="10" fill="{PAPER}" stroke="{FAINT}"/>'
            f"{marks}{body}</svg>")


def section_head(title, hint, right=W - 44):
    return (t(44, 36, title, 12, "ink", font_weight=700, letter_spacing=1)
            + t(right, 36, hint, 9, "ink", text_anchor="end")
            + f'<line x1="44" y1="46" x2="{right}" y2="46" stroke="{INK}" stroke-width="1.4"/>')


def bubble(cx, cy, label, filled, delay):
    s = f'<circle cx="{cx}" cy="{cy}" r="4.6" class="ring"/>'
    s += t(cx, cy + 1.9, label, 5.4, "ink", text_anchor="middle")
    if filled:
        s += (f'<circle cx="{cx}" cy="{cy}" r="5" class="dot" '
              f'style="animation-delay:{delay:.2f}s;transform-origin:{cx}px {cy}px"/>')
    return s


def header():
    name, letters = "FADRIAN YHOGA", "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    x0, top, col, row = 44, 96, 21, 11.6
    b = [t(44, 38, "LEMBAR JAWABAN", 15, "ink", font_weight=700, letter_spacing=1),
         t(44, 54, "answer sheet · use a 2B pencil", 9, "ink"),
         t(852, 38, "github.com/yhogaa", 11, "ink", text_anchor="end"),
         f'<line x1="44" y1="64" x2="852" y2="64" stroke="{INK}" stroke-width="1.4"/>',
         t(44, 82, "CANDIDATE NAME", 8, "ink")]
    filled = 0
    for i, ch in enumerate(name):
        x = x0 + i * col
        b.append(f'<rect x="{x}" y="{top - 8}" width="{col - 3}" height="16" class="box"/>')
        b.append(t(x + (col - 3) / 2, top + 4, ch.strip(), 11, text_anchor="middle"))
        for j, L in enumerate(letters):
            hit = ch == L
            b.append(bubble(x + (col - 3) / 2, top + 22 + j * row, L, hit, .4 + filled * .18))
            filled += hit
    fx, fields = 340, [
        ("FULL NAME", ["Fadrian Yhoga Pratama"]),
        ("ROLE", ["Founding Product Engineer, aimasukptn", "prev. Software Engineer, Moladin"]),
        ("EDUCATION", ["Computer Science, Universitas Indonesia"]),
        ("LOCATION", ["Jakarta, Indonesia"]),
    ]
    y = 88
    for label, lines in fields:
        hgt = 14 + 17 * len(lines)
        b.append(t(fx, y, label, 8, "ink"))
        b.append(f'<rect x="{fx}" y="{y + 5}" width="512" height="{hgt}" class="box"/>')
        b += [t(fx + 10, y + 22 + k * 17, line, 13) for k, line in enumerate(lines)]
        y += hgt + 24
    b.append(t(fx, y, "SIGNATURE", 8, "ink"))
    b.append(f'<rect x="{fx}" y="{y + 5}" width="200" height="58" class="box"/>')
    sig = (f"M{fx+18} {y+48} C{fx+26} {y+18} {fx+40} {y+14} {fx+38} {y+34} S{fx+30} {y+56} {fx+44} {y+44} "
           f"C{fx+56} {y+34} {fx+60} {y+26} {fx+66} {y+40} S{fx+78} {y+50} {fx+86} {y+36} "
           f"C{fx+92} {y+26} {fx+100} {y+30} {fx+98} {y+42} S{fx+112} {y+52} {fx+124} {y+36} "
           f"C{fx+132} {y+26} {fx+142} {y+30} {fx+140} {y+44} L{fx+150} {y+30} M{fx+30} {y+56} L{fx+176} {y+50}")
    b.append(f'<path d="{sig}" class="sig" style="animation-delay:{.4 + filled * .18:.2f}s"/>')
    b.append(t(fx + 220, y + 26, "Do not fold.", 9, "ink"))
    b.append(t(fx + 220, y + 42, "Commit often.", 9, "ink"))
    hop_svg, hop_css = hopper(668, 404, "ABCDE", 40, 4.0, .62, 20)
    b.append(hop_svg)
    return with_css(sheet(W, 430, "".join(b), "Answer sheet with the name Fadrian Yhoga filled in bubble by bubble"), hop_css)


# (start, end, role, place, notes). end "now" = still active; a single year means it started and ended that year.
EXPERIENCE = [
    ("2026", "now", "Founding Product Engineer", "aimasukptn",
     "Build the aimasukptn mobile app (iOS, Android) and web for students preparing for UTBK and TKA on their own."),
    ("2026", "2026", "Software Engineer", "Moladin",
     "Built and maintained internal products used by real teams, shipping software end to end."),
    ("2026", "2026", "Teaching Assistant, HCI", "Fasilkom UI",
     "Guided lab sessions, walked students through HCI principles, assessed projects and assignments."),
    ("2025", "2026", "Frontend Developer Intern", "Moladin",
     "Built and maintained internal web tools used by real teams, in React."),
    ("2025", "2026", "Co-Founder", "Parfum Orang Biasa",
     "Ran a local fragrance brand end to end: product, branding, digital marketing, e-commerce."),
]


def digit_grid(x, y, value, delay, now=False):
    """Four 0-9 columns like the participant-number grid on a real answer sheet."""
    s = []
    for c in range(4):
        cx = x + c * 13
        s.append(f'<rect x="{cx - 5.5}" y="{y}" width="11" height="13" class="box"/>')
        if value:
            s.append(t(cx, y + 10, value[c], 9, text_anchor="middle"))
        for d in range(10):
            hit = bool(value) and value[c] == str(d)
            s.append(bubble(cx, y + 21 + d * 8.6, str(d), hit, delay + c * .12))
    return "".join(s)


def experience():
    b = [section_head("SECTION 1 · EXPERIENCE", "write the year, then fill in the matching bubbles")]
    y = 60
    for i, (start, end, role, org, note) in enumerate(EXPERIENCE):
        d = .3 + i * .45
        b.append(f'<rect x="44" y="{y}" width="26" height="22" class="box"/>' + t(57, y + 15, f"{i + 1:02d}", 11, text_anchor="middle", font_weight=700))
        b.append(t(84, y + 8, "START", 7, "ink") + digit_grid(90, y + 12, start, d))
        b.append(t(150, y + 8, "END", 7, "ink") + digit_grid(156, y + 12, "" if end == "now" else end, d + .5))
        b.append(bubble(182, y + 5, "", end == "now", d + .5) + t(190, y + 8, "NOW", 7, "ink"))
        fx = 232
        b.append(t(fx, y + 8, "ROLE", 7, "ink") + f'<rect x="{fx}" y="{y + 12}" width="370" height="26" class="box"/>'
                 + t(fx + 9, y + 30, role, 12.5, font_weight=700))
        b.append(t(612, y + 8, "PLACE", 7, "ink") + f'<rect x="612" y="{y + 12}" width="240" height="26" class="box"/>'
                 + t(621, y + 30, org, 12, "ink", font_weight=700))
        b.append(t(fx, y + 56, "NOTES", 7, "ink"))
        lines = wrap(note, 92)[:3]
        for k in range(3):
            ly = y + 76 + k * 19
            b.append(f'<line x1="{fx}" y1="{ly + 4}" x2="852" y2="{ly + 4}" stroke="{FAINT}" stroke-width="1"/>')
            if k < len(lines):
                b.append(t(fx + 4, ly, lines[k], 10.5))
        y += 132
        if i < len(EXPERIENCE) - 1:
            b.append(f'<line x1="44" y1="{y - 10}" x2="852" y2="{y - 10}" stroke="{INK}" stroke-width=".6" stroke-dasharray="3 3"/>')
    return sheet(W, y + 10, "".join(b), "Experience")


STACK = [
    ("LANGUAGES", ["TypeScript", "JavaScript", "SQL", "Java", "Dart"]),
    ("MOBILE", ["React Native", "Expo", "EAS Build", "Flutter"]),
    ("WEB", ["React", "Next.js", "Tailwind CSS", "Vercel"]),
    ("BACKEND & DATA", ["Supabase", "PostgreSQL", "Deno edge functions", "MySQL"]),
    ("AI", ["Claude Code", "Gemini API", "pgvector (RAG)"]),
    ("PRODUCT & DESIGN", ["Figma", "Linear", "RevenueCat", "GitHub"]),
]


def stack():
    b = [section_head("SECTION 2 · TECH STACK", "fill in every bubble that applies")]
    colw, top, row = 274, 64, 22
    n = 0
    for g, (label, items) in enumerate(STACK):
        x = 44 + (g % 3) * colw
        y = top + (g // 3) * 172
        b.append(t(x, y + 8, label, 8, "ink", letter_spacing=1))
        b.append(f'<rect x="{x}" y="{y + 14}" width="{colw - 14}" height="{14 + 5 * row}" class="box"/>')
        for k, item in enumerate(items):
            iy = y + 34 + k * row
            b.append(bubble(x + 16, iy, "", True, .3 + n * .1) + t(x + 30, iy + 4, item, 11.5, font_weight=700 if k == 0 else 400))
            n += 1
        for k in range(len(items), 5):
            iy = y + 34 + k * row
            b.append(f'<line x1="{x + 30}" y1="{iy + 5}" x2="{x + colw - 30}" y2="{iy + 5}" stroke="{FAINT}" stroke-width="1"/>')
    return sheet(W, top + 2 * 172 + 4, "".join(b), "Tech stack: " + "; ".join(f"{l}: {', '.join(i)}" for l, i in STACK))


# (name, year, kind, description)
PROJECTS = [
    ("yukmasak", "2026", "Personal project", "Finds recipes from the ingredients already in your fridge."),
    ("Setahun.id", "2026", "Personal project", "A year-long mood journal drawn as a dot calendar, with AI daily notes."),
    ("GymYuk", "2026", "Personal project", "A gym training tracker with exercise guides."),
    ("Ana & co", "2026", "Professional project", "A platform where creators join brand affiliate and KOL programs."),
    ("AV's Intelligence Portal", "2025", "Personal project", "A flood map with real-time and historical data."),
    ("LANCAR", "2025", "Course project, industry partner", "A point-of-sale system for small businesses."),
]


def project_card(i, name, year, kind, desc):
    w, h = 440, 168
    b = [t(36, 30, f"ESSAY {i + 1:02d}", 8, "ink", letter_spacing=1),
         t(w - 20, 30, year, 9, "ink", text_anchor="end"),
         f'<line x1="36" y1="38" x2="{w - 20}" y2="38" stroke="{INK}" stroke-width="1"/>',
         t(36, 66, name, 17, font_weight=700),
         t(36, 84, kind, 9, "ink")]
    lines = wrap(desc, 58)
    for k in range(2):
        ly = 110 + k * 19
        b.append(f'<line x1="36" y1="{ly + 4}" x2="{w - 20}" y2="{ly + 4}" stroke="{FAINT}" stroke-width="1"/>')
        if k < len(lines):
            b.append(t(38, ly, lines[k], 10.5))
    b.append(t(w - 20, h - 16, "open project", 9, "ink", text_anchor="end", text_decoration="underline"))
    return sheet(w, h, "".join(b), f"{name}: {desc}")


def footer():
    # QR to the CV, from qr-cv.txt (made once with the qrcode npm package; regenerate it if the CV URL changes).
    rows = (Path(__file__).parent / "qr-cv.txt").read_text().split()
    cell, qx, qy = 3, 760, 18
    qr = "".join(f'<rect x="{qx + x * cell}" y="{qy + y * cell}" width="{cell}" height="{cell}" class="lead"/>'
                 for y, r in enumerate(rows) for x, c in enumerate(r) if c == "1")
    size = len(rows) * cell
    b = [t(44, 44, "END OF SHEET", 13, "ink", font_weight=700, letter_spacing=1),
         t(44, 66, "Check your answers before you submit.", 10.5),
         t(44, 86, "Pencils down. Say hi below.", 10.5, "ink"),
         f'<rect x="{qx - 6}" y="{qy - 6}" width="{size + 12}" height="{size + 12}" fill="#fff" stroke="{INK}" stroke-width=".9"/>',
         qr, t(qx - 16, qy + size / 2 - 4, "SCAN FOR", 8, "ink", text_anchor="end", letter_spacing=1),
         t(qx - 16, qy + size / 2 + 10, "MY CV", 11, text_anchor="end", font_weight=700, letter_spacing=1)]
    return sheet(W, size + 36, "".join(b), "End of sheet. QR code to the CV.")


def chip(label):
    w, h = 132, 40
    b = (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="6" fill="{PAPER}" stroke="{INK}"/>'
         + bubble(20, 20, "", True, .2) + t(34, 24, label, 10.5 if len(label) > 9 else 11, font_weight=700, letter_spacing=.6))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f"<title>{escape(label)}</title>{STYLE}{b}</svg>")


CHIPS = [("app", "AIMASUKPTN"), ("website", "WEBSITE"), ("email", "EMAIL"), ("linkedin", "LINKEDIN"),
         ("instagram", "INSTAGRAM"), ("cv", "CV")]

def pencil_body():
    """A cartoon 2B pencil, tip at (0, 0), pointing down."""
    return (f'<polygon points="0,0 -9,-18 9,-18" fill="#E9C58F"/><polygon points="0,0 -3,-6 3,-6" fill="{LEAD}"/>'
            f'<rect x="-9" y="-78" width="18" height="60" fill="#F2C230"/><rect x="-3" y="-78" width="6" height="60" fill="#F7D65C"/>'
            f'<rect x="-9" y="-88" width="18" height="10" fill="#BDBDBD"/><rect x="-9" y="-84" width="18" height="2" fill="#9E9E9E"/>'
            f'<rect x="-9" y="-102" width="18" height="15" rx="4" fill="#F09AA8"/>'
            f'<g class="eyes"><circle cx="-4" cy="-52" r="2.1" fill="{LEAD}"/><circle cx="4" cy="-52" r="2.1" fill="{LEAD}"/></g>'
            f'<ellipse cx="-6.5" cy="-46" rx="2.2" ry="1.3" fill="#F09AA8"/><ellipse cx="6.5" cy="-46" rx="2.2" ry="1.3" fill="#F09AA8"/>'
            f'<path d="M-2.4 -46 q2.4 2.6 4.8 0" fill="none" stroke="{LEAD}" stroke-width="1.2" stroke-linecap="round"/>')


BLINK = ("@keyframes blink { 0%, 44%, 52%, 100% { transform: scaleY(1); } 48% { transform: scaleY(.1); } }\n"
         ".eyes { animation: blink 2.4s infinite; transform-box: fill-box; transform-origin: center; }\n")


def hopper(x0, by, labels, step, loop, scale, hop_h):
    """Pencil hopping across a row of bubbles, filling each as it lands. Returns (svg, css)."""
    n, hop = len(labels), loop / len(labels)
    css = ["@keyframes move { " + " ".join(f"{k * 100 / n:.2f}% {{ transform: translateX({k * step}px); }}" for k in range(n))
           + " 100% { transform: translateX(0px); } }",
           f".move {{ animation: move {loop}s linear infinite; }}",
           f"@keyframes hop {{ 0%, 100% {{ transform: translateY(0); animation-timing-function: ease-out; }}"
           f" 50% {{ transform: translateY(-{hop_h}px); animation-timing-function: ease-in; }} }}",
           f".hop {{ animation: hop {hop:.3f}s infinite; }}",
           "@keyframes shadow { 0%, 100% { transform: scale(1); opacity: .25; } 50% { transform: scale(.55); opacity: .12; } }",
           f".shadow {{ animation: shadow {hop:.3f}s infinite; transform-box: fill-box; transform-origin: center; }}", BLINK]
    out = []
    for k, label in enumerate(labels):
        on = k * 100 / n + .5
        css.append(f"@keyframes f{k} {{ 0%, {max(on - .4, 0):.2f}% {{ opacity: 0; }} {on:.2f}%, 96% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}")
        cx = x0 + k * step
        out.append(f'<circle cx="{cx}" cy="{by}" r="7" class="ring" stroke-width="1.2"/>'
                   + t(cx, by + 3, label, 7.5, "ink", text_anchor="middle")
                   + f'<circle cx="{cx}" cy="{by}" r="7.6" fill="{LEAD}" style="animation: f{k} {loop}s linear infinite"/>')
    out.append(f'<g transform="translate({x0} 0)"><g class="move">'
               f'<ellipse cx="0" cy="{by + 10}" rx="10" ry="2.6" fill="{LEAD}" class="shadow"/>'
               f'<g class="hop"><g transform="translate(0 {by}) rotate(-16) scale({scale})">{pencil_body()}</g></g></g></g>')
    return "".join(out), "\n".join(css)


def with_css(svg, css):
    return svg.replace("</style>", css + "\n</style>", 1)


def load_calendar(fetch):
    path = Path(__file__).parent / "contrib.json"
    if fetch:
        # Refreshed daily by .github/workflows/attendance.yml.
        import json, os, urllib.request
        q = ('{user(login:"yhogaa"){contributionsCollection{contributionCalendar{totalContributions '
             'weeks{contributionDays{date contributionCount contributionLevel}}}}}}')
        req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": q}).encode(),
                                     headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}"})
        path.write_text(urllib.request.urlopen(req, timeout=30).read().decode())
    import json
    return json.loads(path.read_text())["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def attendance(cal):
    weeks = cal["weeks"]
    gx, gy, sp = 84, 92, 14.4
    sweep, loop = 5.5, 7.5
    lvl = {"FIRST_QUARTILE": .3, "SECOND_QUARTILE": .55, "THIRD_QUARTILE": .8, "FOURTH_QUARTILE": 1}
    b = [section_head("SECTION 3 · ATTENDANCE", f"{cal['totalContributions']:,} contributions in the last year")]
    css = [BLINK]
    last_month = None
    for k, w in enumerate(weeks):
        x = gx + k * sp
        m = w["contributionDays"][0]["date"][5:7]
        if m != last_month and k < len(weeks) - 2:
            b.append(t(x - 4, gy - 14, "JanFebMarAprMayJunJulAugSepOctNovDec"[(int(m) - 1) * 3:int(m) * 3], 8, "ink"))
            last_month = m
        on = k / len(weeks) * sweep / loop * 100
        css.append(f"@keyframes c{k} {{ 0%, {on:.2f}% {{ opacity: 0; }} {on + .3:.2f}%, 95% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}")
        for day in w["contributionDays"]:
            row = (date.fromisoformat(day["date"]).weekday() + 1) % 7  # Sunday on top, like GitHub
            cy = gy + row * sp
            b.append(f'<circle cx="{x}" cy="{cy}" r="5" class="ring" stroke-width=".8"/>')
            f = lvl.get(day["contributionLevel"])
            if f:
                b.append(f'<circle cx="{x}" cy="{cy}" r="5.6" fill="{LEAD}" fill-opacity="{f}" '
                         f'style="animation: c{k} {loop}s linear infinite"/>')
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b.append(t(44, gy + row * sp + 3, name, 8, "ink"))
    end_x = gx + (len(weeks) - 1) * sp
    css += [f"@keyframes glide {{ 0% {{ transform: translateX({gx}px); }} {sweep / loop * 100:.2f}%, 95% {{ transform: translateX({end_x}px); }}"
            f" 100% {{ transform: translateX({gx}px); }} }}",
            f".glide {{ animation: glide {loop}s linear infinite; }}",
            f"@keyframes scrib {{ from {{ transform: translateY({gy}px); }} to {{ transform: translateY({gy + 6 * sp}px); }} }}",
            f".scrib {{ animation: scrib {sweep / len(weeks) * 2:.3f}s ease-in-out infinite alternate; }}"]
    b.append(f'<g class="glide"><g class="scrib"><g transform="rotate(-16) scale(.7)">{pencil_body()}</g></g></g>')
    ly = int(gy + 7 * sp + 14)
    b.append(t(44, ly + 4, "Every commit fills a bubble. Darker means more that day.", 9.5, "ink"))
    lx = 852 - 5 * 16
    b.append(t(lx - 8, ly + 4, "light", 8, "ink", text_anchor="end"))
    for i, f in enumerate([0, .3, .55, .8, 1]):
        cx = lx + i * 16 + 6
        b.append(f'<circle cx="{cx}" cy="{ly}" r="5" class="ring" stroke-width=".8"/>')
        if f:
            b.append(f'<circle cx="{cx}" cy="{ly}" r="5.6" fill="{LEAD}" fill-opacity="{f}"/>')
    b.append(t(852, ly + 18, "heavy", 8, "ink", text_anchor="end"))
    svg = sheet(W, ly + 34, "".join(b), f"Contribution calendar as answer bubbles, {cal['totalContributions']} contributions")
    return with_css(svg, "\n".join(css))


def divider():
    """Transparent strip between sheets: the pencil rules a dashed line across the gap."""
    h, y, x0, x1, loop, draw = 70, 52, 60, W - 60, 5.0, 3.4
    pct = draw / loop * 100
    seg, gap = 10, 7
    xs = range(x0, x1 - seg, seg + gap)
    css = [f"@keyframes write {{ 0% {{ transform: translateX({x0}px); }} {pct:.1f}%, 88% {{ transform: translateX({x1}px); }} 100% {{ transform: translateX({x0}px); }} }}",
           f".write {{ animation: write {loop}s linear infinite; }}",
           "@keyframes wob { from { transform: translateY(-2px) rotate(-3deg); } to { transform: translateY(1px) rotate(3deg); } }",
           ".wob { animation: wob .18s ease-in-out infinite alternate; }", BLINK]
    dashes = []
    for i, x in enumerate(xs):
        on = (x + seg - x0) / (x1 - x0) * pct
        css.append(f"@keyframes d{i} {{ 0%, {on:.2f}% {{ opacity: 0; }} {on + .2:.2f}%, 88% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}")
        dashes.append(f'<line x1="{x}" y1="{y}" x2="{x + seg}" y2="{y}" stroke="{INK}" stroke-width="2.4" stroke-linecap="round" '
                      f'style="animation: d{i} {loop}s linear infinite"/>')
    css = "\n".join(css)
    b = ("".join(dashes)
         + f'<g class="write"><g transform="translate(0 {y})"><g class="wob"><g transform="rotate(24) scale(.5)">{pencil_body()}</g></g></g></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img">'
            f"<title>A pencil rules a dashed line between the sheets</title>{STYLE.replace('</style>', css + '</style>')}{b}</svg>")


OUT.mkdir(exist_ok=True)
for old in OUT.glob("*"):
    old.unlink()
(OUT / "header.svg").write_text(header())
(OUT / "divider.svg").write_text(divider())
(OUT / "experience.svg").write_text(experience())
(OUT / "stack.svg").write_text(stack())
(OUT / "attendance.svg").write_text(attendance(load_calendar("--fetch" in sys.argv)))
for i, p in enumerate(PROJECTS):
    (OUT / f"project-{i + 1}.svg").write_text(project_card(i, *p))
(OUT / "footer.svg").write_text(footer())
for key, label in CHIPS:
    (OUT / f"chip-{key}.svg").write_text(chip(label))
print("built", len(list(OUT.iterdir())), "files")
