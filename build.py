"""Builds the answer-sheet SVGs for the profile README. Run: python3 build.py"""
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
    return sheet(W, 430, "".join(b), "Answer sheet with the name Fadrian Yhoga filled in bubble by bubble")


EXPERIENCE = [
    ("2026", "now", "Founding Product Engineer", "aimasukptn",
     "Build the aimasukptn mobile app (iOS, Android) and web for students preparing for UTBK and TKA."),
    ("2026", "", "Software Engineer", "Moladin",
     "Built and maintained internal products used by real teams, shipping end to end."),
    ("2026", "", "Teaching Assistant, HCI", "Fasilkom UI",
     "Guided lab sessions, taught HCI principles, and assessed student projects."),
    ("2025", "26", "Frontend Developer Intern", "Moladin",
     "Built and maintained internal web tools in React."),
    ("2025", "26", "Co-Founder", "Parfum Orang Biasa",
     "Ran a local fragrance brand: product, branding, digital marketing, e-commerce."),
]


def experience():
    b = [section_head("SECTION 1 · EXPERIENCE", "fill in the bubble if still active")]
    cols = [(44, "PERIOD"), (150, "ROLE / PLACE"), (470, "NOTES")]
    b += [t(x, 66, label, 8, "ink") for x, label in cols]
    y = 78
    for i, (start, end, role, org, note) in enumerate(EXPERIENCE):
        h = 54
        b.append(f'<line x1="44" y1="{y + h}" x2="852" y2="{y + h}" stroke="{FAINT}" stroke-width="1"/>')
        b.append(bubble(50, y + 18, "", end == "now", .3 + i * .2))
        b.append(t(62, y + 22, f"{start} – {end}" if end else start, 11))
        b.append(t(150, y + 22, role, 12, font_weight=700))
        b.append(t(150, y + 40, org, 11, "ink"))
        b += [t(470, y + 20 + k * 15, line, 10) for k, line in enumerate(wrap(note, 62)[:2])]
        y += h
    return sheet(W, y + 26, "".join(b), "Experience")


def stack():
    qs = [
        ("Language I think in", ["Java", "Python", "TypeScript", "Go", "Dart"], 2),
        ("Mobile apps", ["Flutter", "React Native", "SwiftUI", "Kotlin", "Ionic"], 1),
        ("Web", ["Vue", "Angular", "React/Next", "Svelte", "Django"], 2),
        ("Backend", ["Firebase", "Supabase", "Express", "NestJS", "Laravel"], 1),
        ("Database", ["MongoDB", "MySQL", "Postgres", "Oracle", "SQLite"], 2),
        ("Design", ["Sketch", "Figma", "XD", "Canva", "Framer"], 1),
    ]
    b = [section_head("SECTION 2 · TECH STACK", "choose the one best answer")]
    for i, (q, opts, ans) in enumerate(qs):
        x, y = 44 + (i % 2) * 420, 74 + (i // 2) * 62
        b.append(t(x, y, f"{i + 1:02d}. {q}", 11))
        for k, opt in enumerate(opts):
            ox = x + k * 80
            b.append(bubble(ox + 6, y + 20, "ABCDE"[k], k == ans, .3 + i * .22))
            b.append(t(ox + 15, y + 23, opt, 8, "lead" if k == ans else "ink", **({"font_weight": 700} if k == ans else {})))
    return sheet(W, 262, "".join(b), "Tech stack as a multiple-choice answer sheet")


PROJECTS = [
    ("yukmasak", "2026", "Finds recipes from the ingredients already in your fridge."),
    ("Setahun.id", "2026", "A year-long mood journal drawn as a dot calendar, with AI daily notes."),
    ("GymYuk", "2026", "A gym training tracker with exercise guides."),
    ("Ana & co", "2026", "A platform where creators join brand affiliate and KOL programs."),
    ("AV's Intelligence Portal", "2025", "A flood map with real-time and historical data."),
    ("LANCAR", "2025", "A point-of-sale system for small businesses, built with an industry partner."),
]


def project_card(i, name, year, desc):
    w, h = 440, 128
    b = [t(36, 30, f"SECTION 3 · PROJECT {i + 1:02d}", 8, "ink", letter_spacing=1),
         t(w - 20, 30, year, 9, "ink", text_anchor="end"),
         f'<line x1="36" y1="38" x2="{w - 20}" y2="38" stroke="{INK}" stroke-width="1"/>',
         t(36, 62, name, 15, font_weight=700)]
    b += [t(36, 84 + k * 15, line, 10) for k, line in enumerate(wrap(desc, 58)[:2])]
    b.append(t(w - 20, h - 14, "open the answer", 8, "ink", text_anchor="end", text_decoration="underline"))
    return sheet(w, h, "".join(b), f"{name}: {desc}")


def footer():
    b = [t(44, 40, "END OF SHEET", 12, "ink", font_weight=700, letter_spacing=1),
         t(44, 58, "Check your answers before you submit.", 10),
         t(852, 40, "pencils down", 9, "ink", text_anchor="end"),
         f'<line x1="44" y1="70" x2="852" y2="70" stroke="{INK}" stroke-width="1.4"/>']
    return sheet(W, 92, "".join(b), "End of sheet")


OUT.mkdir(exist_ok=True)
for old in OUT.glob("*.svg"):
    old.unlink()
(OUT / "header.svg").write_text(header())
(OUT / "experience.svg").write_text(experience())
(OUT / "stack.svg").write_text(stack())
for i, p in enumerate(PROJECTS):
    (OUT / f"project-{i + 1}.svg").write_text(project_card(i, *p))
(OUT / "footer.svg").write_text(footer())
print("built", *sorted(p.name for p in OUT.iterdir()))
