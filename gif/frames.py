"""Joins gif/frames/*.png into assets/pencil.gif. Run after export.mjs: python3 gif/frames.py"""
from pathlib import Path
from PIL import Image

here = Path(__file__).parent
frames = [Image.open(f).convert("RGB") for f in sorted((here / "frames").glob("*.png"))]
pal = frames[0].quantize(colors=32, method=Image.Quantize.MEDIANCUT)
out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
out[0].save(here.parent / "assets" / "pencil.gif", save_all=True, append_images=out[1:], duration=40, loop=0, optimize=True)
print(len(out), "frames")
