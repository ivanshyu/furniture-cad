"""FreeCAD 1.1 + Pillow. Run with FreeCAD's Python and lib on PYTHONPATH."""
from pathlib import Path
from math import sin, cos, pi, hypot
import json
import FreeCAD as A, Part as P, Import
from PIL import Image,ImageDraw
V=A.Vector
root=Path(__file__).resolve().parent
out=root/'CAD';out.mkdir(exist_ok=True)
parts=[];doc=A.newDocument("NARUKAMI_R02")
wood=(118,68,30); black=(49,52,55);edge=(69,70,70);gold=(185,143,70);dark=(33,34,35);glass=(109,101,83)
def add(name,s,col=black):
    assert s.isValid() and s.Volume>0,name
    ob=doc.addObject('Part::Feature',name);ob.Label=name;ob.Shape=s;parts.append((ob,col))
    if ob.ViewObject:ob.ViewObject.ShapeColor=tuple(c/255 for c in col)
    return s
def box(x,y,z,w,d,h):return P.makeBox(w,d,h,V(x,y,z))
def cyl(x,y,z,r,h,axis=(0,0,1)):return P.makeCylinder(r,h,V(x,y,z),V(*axis))
def wire(pts):return P.makePolygon([V(*p) for p in pts+[pts[0]]])
def side(x,w,points):return P.Face(wire([(x,y,z) for y,z in points])).extrude(V(w,0,0))
def faceplate(name,y,w,z,h,t,holes,col):
    s=box(-w/2,y,z,w,t,h)
    for x,cz,r in holes:s=s.cut(cyl(x,y-1,cz,r,t+2,(0,1,0)))
    return add(name,s,col)
def ring(x,y,z,ro,ri,length,axis):
    return cyl(x,y,z,ro,length,axis).cut(cyl(x,y,z,ri,length,axis))
front=[(-192,57,6),(-192,80,2.5),(-145,57,6),(-112,57,6),(-80,57,6),(4,58,9),(61,57,6),(143,57,11),(180,57,5)]
faceplate('W01_Front_Persimmon',23,469,20,96,12,front,wood)
add('M01_Floor',box(-230,12,20,460,393,3))
add('M02_ValveDeck',box(-230,110,173,460,203,3))
for i,(x,z,r) in enumerate(front):
    if i<7:
        rad=[5,2.5,9,9,9,22,9][i];y=[9,21,15,15,15,8,15][i]
        add('F%02i_Control'%i,cyl(x,y,z,rad,23-y,(0,1,0)),gold)
        if i==5:
            # Recessed wood face inside a brass rim, both stop at the same datum.
            parts[-1][0].Shape=ring(x,y,z,rad,rad*.76,23-y,(0,1,0))
            add('F05_WoodInsert',cyl(x,y+.6,z,rad*.76,23-y-.6,(0,1,0)),wood)
        if i in (2,3,4,6):
            add('F%02i_Index'%i,box(x-.8,y-.5,z-6,1.6,.5,12),wood)
    else:add('J%02i_Output'%i,ring(x,19,z,13 if i==7 else 9,9 if i==7 else 3.15,4,(0,1,0)),gold)
insert=cyl(143,20,57,8.9,3,(0,1,0))
for x,z in [(140,60),(146,60),(140,54),(146,54)]:insert=insert.cut(cyl(x,19,z,1.5,5,(0,1,0)))
add('J07_XLR4_Insert',insert,dark)
for o,_ in parts:
    if o.Name.startswith(('F','J','W')):o.Placement.Base=V(0,-23,0)
for j,(x,y) in enumerate([(x,y) for x in (-181,181) for y in (56,374)]):
    add('B%i_Foot'%j,cyl(x,y,0,22,4).fuse(cyl(x,y,4,25,12)).fuse(cyl(x,y,16,20,4)),gold)
# Closed capsule wires in XZ; face builder nests all the holes before one extrusion.
def slots(y,x0,x1,z0,z1,nc,nr,slant,rad):
    outer=wire([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)])
    rings=[outer]; pitch=(x1-x0-12)/nc; dz=(z1-z0-12-2*abs(slant))/nr
    for c in range(nc):
        for row in range(nr):
            x=x0+6+pitch*(c+.5);z=z0+6+abs(slant)+(row+.5)*dz
            a=V(x-pitch*.39,y,z-(-1)**c*slant);b=V(x+pitch*.39,y,z+(-1)**c*slant)
            u=b-a;u.normalize();v=V(-u.z,0,u.x)*rad
            rings.append(P.Wire([P.makeLine(a+v,b+v),P.Arc(b+v,b+u*rad,b-v).toShape(),P.makeLine(b-v,a-v),P.Arc(a-v,a-u*rad,a+v).toShape()]))
    return P.makeFace(rings,'Part::FaceMakerBullseye').extrude(V(0,2,0))
exec((root/'forms.py').read_text())
add('G04_GuardSill',box(-230,107,170,460,5,6),edge)
add('G01_Upper_Chevron',slots(110,-228,228,176,345,12,25,3,1.8))
# Lower hood: developed length s starts at front and wraps over the 90-degree nose.
# A ruled strip connects identical cross-sections at the column ends, with opposite phase per bay.
arc=54*pi/2; length=arc+47
def yz(s,t):
    if s<=arc:return (63-(54-t)*cos(s/54),116+(54-t)*sin(s/54))
    return (63+s-arc,170-t)
def section(x,a,b):
    steps=18 if b-a>40 else 1
    ss=[a+(b-a)*i/steps for i in range(steps+1)]
    return wire([(x,*yz(s,t)) for t,seq in [(0,ss),(1.6,ss[::-1])] for s in seq])
def strip(x1,x2,a,b,shift=0):
    return P.makeLoft([section(x1,a,b),section(x2,a+shift,b+shift)],True,True)
width=454;pitch=width/24; rib=1.8; bands=[]
for c in range(25):
    x=-width/2+c*pitch
    bands.append(strip(x-rib/2,x+rib/2,0,length))
for c in range(24):
    x=-width/2+c*pitch+rib/2;end=x+pitch-rib
    for k in range(32):
        a=4+k*(length-10)/31;delta=1.7*(-1)**c
        bands.append(strip(x,end,a,a+2,delta))
# keep strip/rib bodies as a named removable grille group, not a texture
add('G02_Rolltop_Chevron',P.makeCompound(bands))
rear=[((297.5-u)*1.114,(523-v)*1.114,r) for u,r in [(155,4),(176,11),(198,4),(222,11),(249,11)] for v in (440,470)]
s=box(-230,405,20,460,4,230)
for x,z,r in rear:s=s.cut(cyl(x,404,z,r,6,(0,1,0)))
s=s.cut(box(-179,404,39,33,6,23)).cut(box(-121,404,42,113,6,77));add('M04_Rear_IO',s)
add('M07_RearServicePlate',box(-122,402.5,41,115,2.5,79),edge)
for j,(x,z,r) in enumerate(rear):add('J%02i_Rear'%(10+j),ring(x,406,z,r,r*.69,3,(0,1,0)),gold if r==4 else edge)
add('G03_RearVent',slots(313,-230,230,253,344,12,18,0,1.5))
exec((root/'roof.py').read_text())
# Envelope proxies only; no live circuitry.
for j,(x,y,r,h) in enumerate([(x,y,27 if j<4 else 19,132 if j<4 else 103) for j,(x,y) in enumerate(centres)]+[(x,140,10,47) for x in (-191,-89,89,191)]):
    add('V%02i_Base'%j,cyl(x,y,176,r*.79,17),gold)
    pts=[(0,0),(.67,0),(.73,.12),(.95,.32),(1,.55),(.85,.79),(.50,.93),(.13,1),(0,1)]
    profile=wire([(x+a*r,y,193+b*h) for a,b in pts]);add('V%02i_Envelope'%j,P.Face(profile).revolve(V(x,y,193),V(0,0,1),360),glass)
for j,x in enumerate((-164,-55,55,164)):add('TX%i_Proxy'%j,cyl(x-34,62,118,37,68,(1,0,0)),gold)
for j,x in enumerate((-171,-57,57,171)):add('M06_Saddle%i'%j,box(x-22,37,23,44,50,68),dark)
# Export each functional group in assembly coordinates. Headless Part.export keeps product names.
for n,prefix in [('Upper_guard','G01'),('Lower_guard','G02'),('Woodwork','W'),('Waterscape_top','M05'),('Flow_frames','S01'),('Rear_shelf','M08')]:
    Import.export([o for o,_ in parts if o.Name.startswith(prefix)],str(out/(n+'.step')))
# 1:1 X/Z reference section through the actual front wood; DXF group 70 = millimetres.
def front_dxf():
    data=[]
    def emit(*items):data.extend(map(str,items))
    emit(0,'SECTION',2,'HEADER',9,'$INSUNITS',70,4,0,'ENDSEC',0,'SECTION',2,'ENTITIES')
    pts=[(-234.5,20),(234.5,20),(234.5,116),(-234.5,116)]
    for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1]):
        emit(0,'LINE',8,'WOOD',10,x,20,z,30,0,11,u,21,v,31,0)
    for x,z,r in front:emit(0,'CIRCLE',8,'PROVISIONAL_HOLES',10,x,20,z,30,0,40,r)
    emit(0,'ENDSEC',0,'EOF');(out/'Front-reference.dxf').write_text('\n'.join(data)+'\n')
front_dxf()
doc.recompute();Import.export([o for o,_ in parts],str(out/'NARUKAMI-R02.step'))
s=P.read(str(out/'NARUKAMI-R02.step'));bb=s.BoundBox
dims=[bb.XLength,bb.YLength,bb.ZLength]
body=P.makeCompound([o.Shape for o,_ in parts if not o.Name.startswith(('F','J'))]).BoundBox
assert all(abs(a-b)<.03 for a,b in zip([body.XLength,body.YLength,body.ZLength],[493.5,409,352.5])),body
assert abs(bb.YMin+15)<.03 and abs(bb.YMax-409)<.03,(bb.YMin,bb.YMax)
piece=P.read(str(out/'Waterscape_top.step'))
assert piece.isValid() and len(piece.Solids)==1
for x,y in centres:assert not piece.isInside(V(x,y,348),1e-5,False)
for k in range(9):
    y=248+k*5.8
    assert not piece.isInside(V(205,y+.8,352),1e-5,False)
    assert piece.isInside(V(205,y+.8,351),1e-5,False)
    assert piece.isInside(V(205,y+2.8,352),1e-5,False)
verified={}
for f in out.glob('*.step'):
    if f.name.startswith('NARUKAMI'):continue
    part=P.read(str(f));assert part.isValid() and part.Volume>0,f.name
    verified[f.name]=len(part.Solids)
(out/'verification.json').write_text(json.dumps(dict(unit='mm',nominal_body=[body.XLength,body.YLength,body.ZLength],including_controls=dims,step_solids=len(s.Solids),checked_files=verified,aperture_count=6,groove_depth_checked=1.15,section_tests='9 grooves: void, floor and adjacent land; 6 open throats'),indent=2))
# Rasterise the same B-rep tessellation, orthographic front-left view, painter sorted.
def preview(detail=False):
    import numpy as np
    from PIL import ImageFont
    W,H=1420,1120
    rgb=np.empty((H,W,3),np.uint8);rgb[:]=(240,238,231)
    depth=np.full((H,W),-1e9,dtype=np.float32)
    eye=V(-.10,-.40,1.4) if detail else V(-.48,-.84,.42);eye.normalize();right=V(-eye.y,eye.x,0);right.normalize();up=eye.cross(right)
    for o,col in parts:
        if detail and not o.Name.startswith(("M05","T0","M08","G03")):continue
        pts,fs=o.Shape.tessellate(.20)
        center=V(0,245,330) if detail else V(0,205,170); scale=2.48 if detail else 1.78
        proj=[(710+scale*right.dot(p-center),580-scale*up.dot(p-center),eye.dot(p)) for p in pts]
        for a,b,c in fs:
            n=(pts[b]-pts[a]).cross(pts[c]-pts[a]);l=n.Length
            if not l or n.dot(eye)<=0:continue
            (ax,ay,az),(bx,by,bz),(cx,cy,cz)=[proj[i] for i in (a,b,c)]
            x0=max(0,int(min(ax,bx,cx)));x1=min(W,int(max(ax,bx,cx))+1)
            y0=max(0,int(min(ay,by,cy)));y1=min(H,int(max(ay,by,cy))+1)
            det=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
            if abs(det)<1e-7 or x0>=x1 or y0>=y1:continue
            y,x=np.ogrid[y0:y1,x0:x1];dx=x+.5-ax;dy=y+.5-ay
            u=(dx*(cy-ay)-dy*(cx-ax))/det;v=((bx-ax)*dy-(by-ay)*dx)/det
            z=az+u*(bz-az)+v*(cz-az);buf=depth[y0:y1,x0:x1]
            mask=(u>=0)&(v>=0)&(u+v<=1)&(z>buf)
            shade=.80+.33*n.dot(V(-.35,-.5,.78))/l
            # Reveal machined recesses using a uniform cavity shade based on real geometry.
            if o.Name.startswith('M05') and all(abs(pts[i].z-351.35)<.006 for i in (a,b,c)):shade*=.41
            if o.Name.startswith('S01') and all(abs(abs(pts[i].x)-242.75)<.01 for i in (a,b,c)):shade*=.48
            if col==wood:
                # Directional tonal grain only; not a scan of the original veneer.
                grain=1+.055*np.sin(.052*y+.72*np.sin(x*.014)+1.2*np.sin(y*.029))+.025*np.cos(.13*y+.016*x)
                rgb[y0:y1,x0:x1][mask]=(np.array(col)*shade*grain[mask,None]).astype(np.uint8)
            else:rgb[y0:y1,x0:x1][mask]=[min(255,int(k*shade)) for k in col]
            buf[mask]=z[mask]
    im=Image.fromarray(rgb);d=ImageDraw.Draw(im)
    def font(sz):
        try:return ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',sz)
        except OSError:return ImageFont.load_default()
    d.text((52,33),'NARUKAMI   /   HPA-KG NARU',font=font(32),fill=(43,45,44))
    d.text((54,81),'ENCLOSURE STUDY     /     R02',font=font(16),fill=(104,101,91))
    d.line((54,1055,1366,1055),fill=(177,171,155),width=2)
    d.text((54,1070),'ROOF STUDY    /    MILLED RELIEF' if detail else 'ASSEMBLED    /    FRONT LEFT',font=font(17),fill=(69,69,64))
    d.text((1060,1070),'493.5  x  409  x  352.5  mm',font=font(20),fill=(69,69,64))
    im.save(root/('02_Waterscape.png' if detail else '01_Exterior.png'))

preview(True)
preview()
