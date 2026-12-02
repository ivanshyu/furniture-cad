"""P04 modular overlay; uses verified P03 parts in sibling directory. FreeCAD 1.1."""
import FreeCAD as A,Part as P,Import
from math import sin,cos,radians
import csv,json
from pathlib import Path
D=Path(__file__).resolve().parent; old=D.parent/'NARUKAMI_P03'; out=D/'CAD';V=A.Vector
doc=A.newDocument('P04');objs={}; front=[];tx=[]
def add(k,s,group):
 assert s.isValid() and len(s.Solids)==1,k
 o=doc.addObject('Part::Feature',k);o.Shape=s;objs[k]=o;group.append(o);return o
def tube(x,y,z,r,h,axis=(0,0,1)):return P.makeCylinder(r,h,V(x,y,z),V(*axis))
def cy(x,y,z,r,h):return tube(x,y,z,r,h,(0,1,0))
def rim(x,z,ro,ri,depth):
 return cy(x,-depth,z,ro,depth).cut(cy(x,-depth-.1,z,ri,depth+.2))
def box(x,y,z,a,b,c):return P.makeBox(a,b,c,V(x,y,z))
def export(lst,name):Import.export(lst,str(out/(name+'.step')))
ref=[]
for f in sorted((old/'CAD/parts').glob('*.step')):
 if f.stem!='A40':add(f.stem,P.read(str(f)),ref)
tray=box(-208,34,60,416,352,6)
for x in (-150,150):
 for y in (55,205,365):tray=tray.cut(tube(x,y,59,3.3,8))
holes=[]
for i,x in enumerate((-151.5,-50.5,50.5,151.5)):
 for dx in (-37.5,37.5):
  for dy in (-17.5,17.5):
   xx=x+dx;yy=96+dy
   tray=tray.cut(tube(xx,yy,59,2.25,8)).cut(P.makeCone(4.5,2.25,2.25,V(xx,yy,60)))
   holes.append((i+1,xx,yy))
 # 97x55 base, 76 tall. Extra 5 mm each Y is reserved for uncertain body offset, not terminals.
 add('REF_TX%02d_Envelope'%(i+1),box(x-48.5,63.5,66,97,65,76),tx)
plate=add('A40T_LL2765',tray,[])
for x in (-145,-112,-80,61):
 z=80;name={-145:'Input',-112:'Output',-80:'Impedance',61:'Balance'}[x]
 add(name+'_Bezel',rim(x,z,10.4,8.25,3.6),front)
 knob=cy(x,-5,z,7.7,4.8)
 lever=box(x-1.65,-8,z-8,3.3,3.1,10)
 lever.rotate(V(x,0,z),V(0,1,0),0 if x==61 else -28)
 add(name+'_Paddle',knob.fuse(lever),front)
 for j,a in enumerate(((-36,0,36) if x!=61 else (0,))):
  add(name+'_Index'+str(j),cy(x+12*sin(radians(a)),-.22,z+12*cos(radians(a)),.68,.22),front)
add('Volume_Bezel',rim(4,82,20.5,18,4.5),front)
body=cy(4,-13,82,17,12.6)
body=body.makeFillet(2.4,[e for e in body.Edges if abs(e.CenterOfMass.y+13)<.01])
body=body.cut(cy(4,-13.1,88,1.05,1));add('Volume_Wood',body,front)
add('Volume_Dot',cy(4,-12.98,88,.98,.82),front)
add('XLR4_Bezel',rim(143,83,13.8,10.3,4.5),front)
xlr=cy(143,-3.8,83,9.8,3.8)
for x,z in [(-5,1.3),(5,1.3),(-2.7,-4.1),(2.7,-4.1)]:xlr=xlr.cut(cy(143+x,-4,83+z,1.3,4.2))
xlr=xlr.cut(box(141,-4,89,4,4.2,5));add('XLR4_Keyed_Female',xlr,front)
add('Phones_Bezel',rim(180,83,10.1,5,4),front);add('Phones_Sleeve',rim(180,83,4.95,3.175,4.3),front)
# Static component interference checks, including P03 screw heads (full previous assembly).
hardware=[s for s in P.read(str(old/'CAD/Narukami-P03-installed.step')).Solids if s.Volume<3000]
# Use joint table for screw head envelopes to avoid ambiguous size filtering.
hardware=[]
for j in csv.DictReader((old/'joints.csv').open(encoding='utf-8-sig')):
 v=V(*[float(j[h]) for h in ('ux','uy','uz')]);m=int(j['M']);p=V(*[float(j[h]) for h in 'xyz'])+v*(float(j['counterbore_depth'])-m)
 hardware.append((j['joint'],P.makeCylinder({3:2.75,4:3.5,5:4.25,6:5}[m],m,p,v)))
new=front+tx+[plate];collision=[]
seen=[(o.Name,o.Shape) for o in ref]+hardware
for o in new:
 s=o.Shape
 for n,b in seen:
  if s.BoundBox.intersect(b.BoundBox) and s.common(b).Volume>.03:collision.append((o.Name,n))
 seen.append((o.Name,s))
assert not collision,collision
export([plate],'A40T');export(front,'Front_trim');export(tx,'REF_4xLL2765_clearance');export(ref+new,'P04_Study')
s=P.read(str(out/'A40T.step'));assert s.isValid() and len(s.Solids)==1
for _,x,y in holes:
 assert not s.isInside(V(x,y,63),.001,False) and not s.isInside(V(x+3.6,y,60.3),.001,False) and s.isInside(V(x+3.6,y,64),.001,False)
with (D/'hole_map.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['group','X','Y','through_d','underside_csink_D','included_deg'])
 for g,x,y in holes:w.writerow([g,x,y,4.5,9,90])
 for x in (-150,150):
  for y in (55,205,365):w.writerow(['P03_J04',x,y,6.6,'',''])
# Two 1:1 DXF views; explicit separate machining layer, not a laser-only cut file.
d=[]
def emit(*x):d.extend(map(str,x))
emit(0,'SECTION',2,'HEADER',9,'$INSUNITS',70,4,0,'ENDSEC',0,'SECTION',2,'ENTITIES')
pts=[(-208,34),(208,34),(208,386),(-208,386)]
for (x,y),(a,b) in zip(pts,pts[1:]+pts[:1]):emit(0,'LINE',8,'OUTLINE',10,x,20,y,11,a,21,b)
for row in csv.DictReader((D/'hole_map.csv').open()):
 for r,layer in [(row['through_d'],'THRU'),(row['underside_csink_D'],'BOTTOM_CSINK_90')]:
  if r:emit(0,'CIRCLE',8,layer,10,row['X'],20,row['Y'],40,float(r)/2)
emit(0,'ENDSEC',0,'EOF');(out/'A40T-top-datum.dxf').write_text('\n'.join(d)+'\n')
(D/'verification.json').write_text(json.dumps(dict(clearance_checks='body envelopes/front trim/tray vs P03 parts and screw heads',conflicts=collision,readback='single valid tray; 16 through holes and underside countersinks probed',envelope_gap_X=4,standard_LL2765_total_kg=5.2),indent=2))
