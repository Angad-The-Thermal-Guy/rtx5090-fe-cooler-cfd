"""Progressive geometry-evolution strip (PNG) and slideshow (GIF) from the stage renders."""
import pathlib
from PIL import Image, ImageDraw, ImageFont
import imageio.v2 as imageio, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[1]; S = ROOT / "renders" / "stages"
try:
    F1 = ImageFont.truetype("DejaVuSans-Bold.ttf", 30); F2 = ImageFont.truetype("DejaVuSans.ttf", 22)
except OSError:
    F1 = F2 = ImageFont.load_default()
STAGES = [
    ("s0_original.png", "S0  Original CAD", "3 fin stacks, vapour chamber, 5 x 8 mm pipes, fan scoops, M3 holes"),
    ("s1_underside.png", "S1  Defeatured", "M3 mount holes removed: no effect on flow, fewer tiny cells"),
    ("s2_flow_domain.png", "S2  Flow domain", "Fan zones + enclosure; air = box minus solids (20.19 L, 1,747 faces)"),
    ("s3_quarter.png", "S3  Quarter symmetry", "Mirror planes x = 0, y = 0: 1/4 of the cells, 581 air faces"),
    ("s4_sweep_split_geometry_v1.png", "S4  Sweep decomposition = Geometry V1", "71 channel slabs + 73 fin plates: 58 M tets -> 0.75-4.4 M cells"),
    ("geometry_v2_wip_scoop_slots.png", "Geometry V2 (work in progress)", "Red: 11,638 mm3 of 1.5 mm slots still in the outer air -> cap with the scoop"),
]
W, H = 1200, 860
frames = []
for f, t1, t2 in STAGES:
    im = Image.open(S / f).convert("RGB"); im.thumbnail((W, H - 140))
    c = Image.new("RGB", (W, H), "white"); c.paste(im, ((W - im.width) // 2, 120))
    d = ImageDraw.Draw(c); d.text((40, 28), t1, font=F1, fill="#2C2C2A"); d.text((40, 72), t2, font=F2, fill="#5F5E5A")
    frames.append(c)
imageio.mimsave(ROOT / "gifs" / "geometry_evolution.gif", [np.array(fr.resize((720, 516))) for fr in frames], duration=2.2, loop=0)
tw, th = 600, 430
strip = Image.new("RGB", (tw * 3, th * 2), "white")
for i, fr in enumerate(frames):
    strip.paste(fr.resize((tw, th)), ((i % 3) * tw, (i // 3) * th))
strip.save(ROOT / "renders" / "geometry_evolution_strip.png")
print("ok")
