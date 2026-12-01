"""Illustrate actual X=165 upper-frame STEP section through the volume knob rebate."""
from pathlib import Path
import cadquery as cq
p=Path(__file__).resolve().parent
s=cq.importers.importStep(str(p/'W01_UPPER.step')).val()
# Sample parallel rays within the first 20 mm; scale is identical in Y and Z.
a=['<svg xmlns="http://www.w3.org/2000/svg" width="640" height="430" viewBox="0 0 640 430"><rect width="640" height="430" fill="#f6f4ef"/><g font-family="sans-serif" fill="#273d37"><text x="22" y="35" font-size="23">上木框 · VR 凹座中心剖面</text><text x="22" y="60">X = 165 mm　｜　左為旋鈕，向右進入箱內 →</text>']
for i in range(200):
    y=(i+.5)/10
    ray=cq.Edge.makeLine(cq.Vector(165,y,55),cq.Vector(165,y,101))
    for e in s.intersect(ray).Edges():
        b=e.BoundingBox();a.append(f'<rect x="{70+8*i/10:.2f}" y="{90+8*(92-b.zmax):.2f}" width=".83" height="{8*b.zlen:.2f}" fill="#ac7950"/>')
for z,label in [(92,'92'),(86,'86'),(84,'84'),(60,'60')]:
    a.append(f'<text x="36" y="{94+8*(92-z)}" font-size="13">{label}</text>')
for y in [0,2.5,5.5,12,20]:
    x=70+8*y
    a.append(f'<path d="M{x},352v8" stroke="#364f46"/><text x="{x}" y="380" text-anchor="middle" font-size="12">{y}</text>')
a+=['<text x="50" y="407">Y 深度（mm）</text><text x="278" y="122">棕色＝木料；空白＝去料</text><text x="278" y="170">第一階：深至 2.5，頂部留 6 mm</text><text x="278" y="205">第二階：深至 5.5，頂部留 8 mm</text><text x="278" y="240">背壁：Y5.5–12，保留 6.5 mm</text><text x="278" y="304">截面取自本案 STEP；非原廠尺寸。</text></g></svg>']
(p/'reference/vr-section.svg').write_text(''.join(a))
