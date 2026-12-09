"""Builds the answer-sheet SVGs for the profile README. Run: python3 build.py"""
import base64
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
  .tick {{ fill: none; stroke: {INK}; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round;
           stroke-dasharray: 40; animation: sign .5s ease-out both; }}
  .stamp {{ animation: stamp .35s cubic-bezier(.2,1.6,.4,1) both; }}
  @keyframes stamp {{ from {{ opacity: 0; transform: scale(1.6); }} to {{ opacity: 1; transform: scale(1); }} }}
  .sig {{ fill: none; stroke: {LEAD}; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round;
          stroke-dasharray: 600; animation: sign 1.6s ease-in-out both; }}
  @keyframes pencil {{ from {{ opacity: 0; transform: scale(.4); }} to {{ opacity: 1; transform: scale(1); }} }}
  @keyframes sign {{ from {{ stroke-dashoffset: 600; }} to {{ stroke-dashoffset: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ .dot, .sig, .tick, .stamp {{ animation: none; }} }}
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
    return sheet(W, 430, "".join(b), "Answer sheet with the name Fadrian Yhoga filled in bubble by bubble")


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


def tick(x, y, delay):
    return f'<path d="M{x} {y} l4 5 l9 -11" class="tick" style="animation-delay:{delay:.2f}s"/>'


def stack():
    qs = [
        ("Language I think in", ["Java", "Python", "TypeScript", "Go", "Dart"], 2),
        ("Mobile apps", ["Flutter", "React Native", "SwiftUI", "Kotlin", "Ionic"], 1),
        ("Web", ["Vue", "Angular", "React/Next", "Svelte", "Django"], 2),
        ("Backend", ["Firebase", "Supabase", "Express", "NestJS", "Laravel"], 1),
        ("Database", ["MongoDB", "MySQL", "Postgres", "Oracle", "SQLite"], 2),
        ("Serverless", ["Lambda", "Deno edge", "Workers", "Cloud Run", "Netlify"], 1),
        ("AI in the product", ["GPT", "Llama", "Mistral", "Gemini", "Cohere"], 3),
        ("In-app payments", ["Stripe", "Xendit", "RevenueCat", "Paddle", "Adyen"], 2),
        ("Design", ["Sketch", "Figma", "XD", "Canva", "Framer"], 1),
        ("Ship mobile builds", ["Jenkins", "EAS Build", "Bitrise", "CircleCI", "Codemagic"], 1),
    ]
    b = [section_head("SECTION 2 · TECH STACK", "choose the one best answer")]
    for i, (q, opts, ans) in enumerate(qs):
        x, y = 44 + (i % 2) * 420, 74 + (i // 2) * 46
        d = .3 + i * .16
        b.append(t(x, y, f"{i + 1:02d}. {q}", 11))
        for k, opt in enumerate(opts):
            ox = x + k * 80
            b.append(bubble(ox + 6, y + 18, "ABCDE"[k], k == ans, d))
            b.append(t(ox + 15, y + 21, opt, 8, "lead" if k == ans else "ink", **({"font_weight": 700} if k == ans else {})))
        b.append(tick(x + 300, y - 6, d + 1.8))
    sy = 74 + 5 * 46
    b.append(f'<line x1="44" y1="{sy}" x2="852" y2="{sy}" stroke="{INK}" stroke-width=".6" stroke-dasharray="3 3"/>')
    b.append(t(44, sy + 22, "FOR THE GRADER ONLY", 7, "ink", letter_spacing=1))
    b.append(t(44, sy + 40, "correct 10 · wrong 0 · blank 0", 10))
    cx, cy = 770, sy + 26
    b.append(f'<g class="stamp" style="animation-delay:3.8s;transform-origin:{cx}px {cy}px">'
             f'<g transform="rotate(-9 {cx} {cy})" opacity=".9">'
             f'<ellipse cx="{cx}" cy="{cy}" rx="44" ry="26" fill="none" stroke="{INK}" stroke-width="2.2"/>'
             f'<ellipse cx="{cx}" cy="{cy}" rx="39" ry="21" fill="none" stroke="{INK}" stroke-width=".8"/>'
             + t(cx, cy + 9, "100", 26, "ink", text_anchor="middle", font_weight=700) + "</g></g>")
    return sheet(W, sy + 66, "".join(b), "Tech stack as a multiple-choice answer sheet, graded 100")


PROJECTS = [
    ("yukmasak", "2026", "Finds recipes from the ingredients already in your fridge."),
    ("Setahun.id", "2026", "A year-long mood journal drawn as a dot calendar, with AI daily notes."),
    ("GymYuk", "2026", "A gym training tracker with exercise guides."),
    ("Ana & co", "2026", "A platform where creators join brand affiliate and KOL programs."),
    ("AV's Intelligence Portal", "2025", "A flood map with real-time and historical data."),
    ("LANCAR", "2025", "A point-of-sale system for small businesses, built with an industry partner."),
]


def project_card(i, name, year, desc):
    w, h = 440, 330
    shot = base64.b64encode((Path(__file__).parent / "shots" / f"project-{i + 1}.jpg").read_bytes()).decode()
    px, py, pw, ph = 36, 48, 384, 196
    b = [t(36, 30, f"ATTACHMENT {i + 1:02d}", 8, "ink", letter_spacing=1),
         t(w - 20, 30, year, 9, "ink", text_anchor="end"),
         f'<line x1="36" y1="38" x2="{w - 20}" y2="38" stroke="{INK}" stroke-width="1"/>',
         f'<clipPath id="c{i}"><rect x="{px}" y="{py}" width="{pw}" height="{ph}"/></clipPath>',
         f'<image href="data:image/jpeg;base64,{shot}" x="{px}" y="{py}" width="{pw}" height="{ph}" '
         f'preserveAspectRatio="xMidYMin slice" clip-path="url(#c{i})"/>',
         f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="none" stroke="{LEAD}" stroke-width="1"/>',
         # Tape holding the photo to the sheet.
         f'<rect x="{px - 10}" y="{py - 6}" width="54" height="16" fill="#F3E3B5" opacity=".85" transform="rotate(-24 {px + 17} {py + 2})"/>',
         f'<rect x="{px + pw - 44}" y="{py - 6}" width="54" height="16" fill="#F3E3B5" opacity=".85" transform="rotate(22 {px + pw - 17} {py + 2})"/>',
         t(36, 272, name, 16, font_weight=700),
         t(w - 20, 272, "open ->", 9, "ink", text_anchor="end", text_decoration="underline")]
    for k, line in enumerate(wrap(desc, 60)[:2]):
        b.append(f'<line x1="36" y1="{295 + k * 17}" x2="{w - 20}" y2="{295 + k * 17}" stroke="{FAINT}" stroke-width="1"/>')
        b.append(t(38, 291 + k * 17, line, 10))
    return sheet(w, h, "".join(b), f"{name}: {desc}")


def footer():
    # Decorative barcode, widths taken from the profile URL so it never changes between builds.
    bars, x = [], 560
    for ch in "github.com/yhogaa" * 2:
        for bit in format(ord(ch), "07b")[:4]:
            wbar = 1 + int(bit) * 2
            bars.append(f'<rect x="{x}" y="26" width="{wbar}" height="44" class="lead"/>')
            x += wbar + 2
            if x > 852:
                break
        if x > 852:
            break
    b = [t(44, 40, "END OF SHEET", 13, "ink", font_weight=700, letter_spacing=1),
         t(44, 60, "Check your answers before you submit.", 10.5),
         t(44, 80, "Pencils down. Say hi below.", 10.5, "ink"),
         "".join(bars), t(706, 84, "YHOGAA-2026-12", 8, "ink", text_anchor="middle", letter_spacing=2)]
    return sheet(W, 104, "".join(b), "End of sheet")


def chip(label):
    w, h = 132, 40
    b = (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="6" fill="{PAPER}" stroke="{INK}"/>'
         + bubble(20, 20, "", True, .2) + t(34, 24, label, 11, font_weight=700, letter_spacing=1))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f"<title>{escape(label)}</title>{STYLE}{b}</svg>")


CHIPS = ["APP", "WEBSITE", "EMAIL", "LINKEDIN", "INSTAGRAM", "CV"]

OUT.mkdir(exist_ok=True)
for old in OUT.glob("*.svg"):
    old.unlink()
(OUT / "header.svg").write_text(header())
(OUT / "experience.svg").write_text(experience())
(OUT / "stack.svg").write_text(stack())
for i, p in enumerate(PROJECTS):
    (OUT / f"project-{i + 1}.svg").write_text(project_card(i, *p))
(OUT / "footer.svg").write_text(footer())
for c in CHIPS:
    (OUT / f"chip-{c.lower()}.svg").write_text(chip(c))
print("built", len(list(OUT.iterdir())), "files")
