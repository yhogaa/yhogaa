"""Builds the answer-sheet SVGs for the profile README. Run: python3 build.py"""
from pathlib import Path

PAPER, INK, LEAD, FAINT = "#FBF7EF", "#C63A55", "#232323", "#E9B9C2"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
OUT = Path(__file__).parent / "assets"

STYLE = f"""<style>
  text {{ font-family: {MONO}; }}
  .ink {{ fill: {INK}; }} .lead {{ fill: {LEAD}; }}
  .ring {{ fill: none; stroke: {INK}; stroke-width: .9; }}
  .dot {{ fill: {LEAD}; animation: pencil .25s ease-out both; }}
  .sig {{ fill: none; stroke: {LEAD}; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round;
          stroke-dasharray: 600; animation: sign 1.6s ease-in-out both; }}
  @keyframes pencil {{ from {{ opacity: 0; transform: scale(.4); }} to {{ opacity: 1; transform: scale(1); }} }}
  @keyframes sign {{ from {{ stroke-dashoffset: 600; }} to {{ stroke-dashoffset: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ .dot, .sig {{ animation: none; }} }}
</style>"""


def sheet(w, h, body, title):
    # Timing marks down the left edge, like the OMR track on a real sheet.
    marks = "".join(f'<rect x="10" y="{y}" width="9" height="4" class="lead"/>' for y in range(28, h - 20, 18))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f"<title>{title}</title>{STYLE}"
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="10" fill="{PAPER}" stroke="{FAINT}"/>'
            f"{marks}{body}</svg>")


def bubble(cx, cy, label, filled, delay):
    s = f'<circle cx="{cx}" cy="{cy}" r="4.6" class="ring"/>'
    s += f'<text x="{cx}" y="{cy + 1.9}" font-size="5.4" text-anchor="middle" class="ink">{label}</text>'
    if filled:
        s += (f'<circle cx="{cx}" cy="{cy}" r="5" class="dot" '
              f'style="animation-delay:{delay:.2f}s;transform-origin:{cx}px {cy}px"/>')
    return s


def header():
    name, letters = "FADRIAN YHOGA", "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    x0, top, col, row = 44, 96, 21, 11.6
    b = [f'<text x="44" y="38" font-size="15" font-weight="700" class="ink" letter-spacing="1">LEMBAR JAWABAN</text>',
         f'<text x="44" y="54" font-size="9" class="ink">ANSWER SHEET · gunakan pensil 2B</text>',
         f'<text x="852" y="38" font-size="11" text-anchor="end" class="ink">github.com/yhogaa</text>',
         f'<line x1="44" y1="64" x2="852" y2="64" stroke="{INK}" stroke-width="1.4"/>',
         f'<text x="44" y="82" font-size="8" class="ink">NAMA PESERTA</text>']
    filled = 0
    for i, ch in enumerate(name):
        x = x0 + i * col
        b.append(f'<rect x="{x}" y="{top - 8}" width="{col - 3}" height="16" fill="none" stroke="{INK}" stroke-width=".9"/>')
        b.append(f'<text x="{x + (col - 3) / 2}" y="{top + 4}" font-size="11" text-anchor="middle" class="lead">{ch.strip()}</text>')
        for j, L in enumerate(letters):
            hit = ch == L
            b.append(bubble(x + (col - 3) / 2, top + 22 + j * row, L, hit, .4 + filled * .18))
            filled += hit
    # Right-hand fields.
    fx, fields = 340, [
        ("NAMA LENGKAP", ["Fadrian Yhoga Pratama"]),
        ("PEKERJAAN", ["Founding Product Engineer, aimasukptn", "prev. Software Engineer, Moladin"]),
        ("KAMPUS", ["Ilmu Komputer, Universitas Indonesia"]),
        ("DOMISILI", ["Jakarta"]),
    ]
    y = 88
    for label, lines in fields:
        hgt = 14 + 17 * len(lines)
        b.append(f'<text x="{fx}" y="{y}" font-size="8" class="ink">{label}</text>')
        b.append(f'<rect x="{fx}" y="{y + 5}" width="512" height="{hgt}" fill="none" stroke="{INK}" stroke-width=".9"/>')
        for k, line in enumerate(lines):
            b.append(f'<text x="{fx + 10}" y="{y + 22 + k * 17}" font-size="13" class="lead">{line}</text>')
        y += hgt + 24
    b.append(f'<text x="{fx}" y="{y}" font-size="8" class="ink">TANDA TANGAN</text>')
    b.append(f'<rect x="{fx}" y="{y + 5}" width="200" height="58" fill="none" stroke="{INK}" stroke-width=".9"/>')
    sig = (f"M{fx+18} {y+48} C{fx+26} {y+18} {fx+40} {y+14} {fx+38} {y+34} S{fx+30} {y+56} {fx+44} {y+44} "
           f"C{fx+56} {y+34} {fx+60} {y+26} {fx+66} {y+40} S{fx+78} {y+50} {fx+86} {y+36} "
           f"C{fx+92} {y+26} {fx+100} {y+30} {fx+98} {y+42} S{fx+112} {y+52} {fx+124} {y+36} "
           f"C{fx+132} {y+26} {fx+142} {y+30} {fx+140} {y+44} L{fx+150} {y+30} M{fx+30} {y+56} L{fx+176} {y+50}")
    b.append(f'<path d="{sig}" class="sig" style="animation-delay:{.4 + filled * .18:.2f}s"/>')
    b.append(f'<text x="{fx + 220}" y="{y + 26}" font-size="9" class="ink">Jangan dilipat, jangan dicoret.</text>')
    b.append(f'<text x="{fx + 220}" y="{y + 42}" font-size="9" class="ink">Do not fold. Commit often.</text>')
    return sheet(896, 430, "".join(b), "Answer sheet with the name Fadrian Yhoga filled in bubble by bubble")


def stack():
    qs = [
        ("Language I think in", ["Java", "Python", "TypeScript", "Go", "Dart"], 2),
        ("Mobile apps", ["Flutter", "React Native", "SwiftUI", "Kotlin", "Ionic"], 1),
        ("Web", ["Vue", "Angular", "React/Next", "Svelte", "Django"], 2),
        ("Backend", ["Firebase", "Supabase", "Express", "NestJS", "Laravel"], 1),
        ("Database", ["MongoDB", "MySQL", "Postgres", "Oracle", "SQLite"], 2),
        ("Design", ["Sketch", "Figma", "XD", "Canva", "Framer"], 1),
    ]
    b = [f'<text x="44" y="36" font-size="12" font-weight="700" class="ink" letter-spacing="1">BAGIAN 2 · TECH STACK</text>',
         f'<text x="852" y="36" font-size="9" text-anchor="end" class="ink">pilih satu jawaban yang paling tepat</text>',
         f'<line x1="44" y1="46" x2="852" y2="46" stroke="{INK}" stroke-width="1.4"/>']
    for i, (q, opts, ans) in enumerate(qs):
        x, y = 44 + (i % 2) * 420, 74 + (i // 2) * 62
        b.append(f'<text x="{x}" y="{y}" font-size="11" class="lead">{i + 1:02d}. {q}</text>')
        for k, opt in enumerate(opts):
            ox = x + k * 80
            b.append(bubble(ox + 6, y + 20, "ABCDE"[k], k == ans, .3 + i * .22))
            b.append(f'<text x="{ox + 15}" y="{y + 23}" font-size="8" class="{"lead" if k == ans else "ink"}"'
                     f'{" font-weight=\"700\"" if k == ans else ""}>{opt}</text>')
    return sheet(896, 262, "".join(b), "Tech stack as a multiple-choice answer sheet")


OUT.mkdir(exist_ok=True)
(OUT / "header.svg").write_text(header())
(OUT / "stack.svg").write_text(stack())
print("built", *sorted(p.name for p in OUT.iterdir()))
