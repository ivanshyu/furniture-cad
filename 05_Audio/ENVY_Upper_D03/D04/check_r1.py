"""Check exported revision, not the Python construction objects (dimensions: mm)."""
from pathlib import Path
import cadquery as cq
P=Path(__file__).resolve().parent
a=cq.Assembly.load(str(P/'ENVY-D04.step'))
parts={n.split('/')[-1]:s.moved(loc) for s,n,loc,_ in a}
for name in ['M_deck','T_hood','W01_UPPER','T_centre_spine','T_front_bridge','F_dial_bezel']:
    s=parts[name]; disk=cq.importers.importStep(str(P/(name+'.step'))).val()
    assert disk.isValid() and len(disk.Solids())==1 and abs(disk.Volume()-s.Volume())<.02,name
def solid(n,x,y,z):return parts[n].isInside(cq.Vector(x,y,z),1e-5)
# Check actual STEP sections through both webs and the three intervening windows.
for y0,y1 in ((93,101),(135,141)):
    for x in (158,165,172):
        for y in (y0+.1,(y0+y1)/2,y1-.1):
            assert solid('W01_UPPER',x,y,90)
        for y in (y0-.1,y1+.1):
            assert not solid('W01_UPPER',x,y,90)
for y in (76,118,158):
    assert not solid('W01_UPPER',165,y,90) and solid('W01_UPPER',152,y,90)
# VR upper lip, inner step, rear timber web, unchanged lower lip (centre section).
for name,y,zlo,zhi in [('W01_UPPER',1.5,86,92),('W01_UPPER',4,84,92),
                       ('W01_UPPER',8,60,92),('W01_UPPER',11.5,60,92),
                       ('W02_LOWER',5,8,11)]:
    ray=cq.Edge.makeLine(cq.Vector(165,y,-1),cq.Vector(165,y,110))
    edges=parts[name].intersect(ray).Edges()
    assert len(edges)==1
    bb=edges[0].BoundingBox()
    assert abs(bb.zmin-zlo)<.001 and abs(bb.zmax-zhi)<.001,(name,y,bb)
assert solid('T_centre_spine',152,97,92.4) and not solid('T_centre_spine',165,62.9,92.4)
assert solid('T_front_bridge',165,29,98)
for z in (148.75,152.25,155.75):
    for y in (218,246,274):assert not solid('T_hood',315,y,z)
assert solid('T_hood',315,218,150.7)
assert not solid('M_deck',105.1,67,86) and solid('M_deck',103,67,86)
assert not solid('F_dial_bezel',132,-2,89) and solid('F_dial_bezel',135,-2,89)
# Vertical top-down assembly: sample poses, not a tolerance/motion certificate.
for name in ('T_centre_spine','T_front_bridge'):
    for h in (0,.25,1,3,6,10,20):
        moved=parts[name].translate((0,0,h))
        for other in ('W01_UPPER','M_deck','T_centre_spine','T_front_bridge'):
            if other!=name:assert moved.intersect(parts[other]).Volume()<.025,(name,other,h)
print('R1 STEP solids, features and seven vertical trial poses OK')
