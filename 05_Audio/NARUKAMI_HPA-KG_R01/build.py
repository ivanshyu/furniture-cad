"""FreeCAD 1.1 + Pillow. Run with FreeCAD's Python and lib on PYTHONPATH."""
from pathlib import Path
from math import sin, cos, pi, hypot
import json
import FreeCAD as A, Part as P, Import
from PIL import Image,ImageDraw
V=A.Vector
root=Path(__file__).resolve().parent
out=root/'CAD';out.mkdir(exist_ok=True)
parts=[];doc=A.newDocument("NARUKAMI_R01")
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
add('M01_Floor',box(-231,35,20,462,370,3))
add('M02_ValveDeck',box(-230,156,173,460,249,3))
for i,(x,z,r) in enumerate(front):
    if i<7:
        rad=[5,2.5,9,9,9,22,9][i];y=[5,21,13,13,13,0,13][i]
        add('F%02i_Control'%i,cyl(x,y,z,rad,23-y,(0,1,0)),gold)
        if i==5:
            # Recessed wood face inside a brass rim, both stop at the same datum.
            parts[-1][0].Shape=ring(x,y,z,rad,rad*.76,23-y,(0,1,0))
            add('F05_WoodInsert',cyl(x,y+.6,z,rad*.76,22.4,(0,1,0)),wood)
        if i in (2,3,4,6):
            add('F%02i_Index'%i,box(x-.8,y-.5,z-6,1.6,.5,12),wood)
    else:add('J%02i_Output'%i,ring(x,19,z,13 if i==7 else 9,9 if i==7 else 3.15,4,(0,1,0)),gold)
insert=cyl(143,20,57,8.9,3,(0,1,0))
for x,z in [(140,60),(146,60),(140,54),(146,54)]:insert=insert.cut(cyl(x,19,z,1.5,5,(0,1,0)))
add('J07_XLR4_Insert',insert,dark)
for j,(x,y) in enumerate([(x,y) for x in (-181,181) for y in (65,367)]):
    add('B%i_Foot'%j,cyl(x,y,0,22,4).fuse(cyl(x,y,4,25,12)).fuse(cyl(x,y,16,20,4)),gold)
# Lower and upper wood cheeks: independent silhouettes, reveal follows the curved guard.
lower=[(27,21),(405,21),(405,233),(392,236),(196,170),(158,160),(83,155),(60,148),(43,134),(32,115),(27,95)]
upper=[(158,340),(164,350),(399,352.5),(407,347),(407,258),(391,250),(370,254),(335,282),(309,291),(188,297),(172,302),(162,319)]
for tag,x in [('L',-246.75),('R',234.75)]:
    add('W02_'+tag+'_Lower',side(x,12,lower),wood);add('W03_'+tag+'_Crown',side(x,12,upper),wood)
    xx=-234.75 if tag=='L' else 230
    web=side(xx,4.75,[(25,20),(406,20),(406,350),(158,350),(155,178),(86,178),(60,171),(40,154),(29,135),(25,116)])
    for yc in (205,241,277,313,349,385):
        for zc in range(189,300,7):
            web=web.cut(box(xx-1,yc-15,zc,7,30,3.3))
    add('M03_'+tag+'_Web',web)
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
add('G04_GuardSill',box(-230,154.5,170,460,4,6),edge)
add('G01_Upper_Chevron',slots(156,-228,228,176,345,12,25,3,1.8))
# Lower hood: developed length s starts at front and wraps over the 90-degree nose.
# A ruled strip connects identical cross-sections at the column ends, with opposite phase per bay.
arc=54*pi/2; length=arc+75
def yz(s,t):
    if s<=arc:return (81-(54-t)*cos(s/54),116+(54-t)*sin(s/54))
    return (81+s-arc,170-t)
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
s=box(-230,405,20,460,4,277)
for x,z,r in rear:s=s.cut(cyl(x,404,z,r,6,(0,1,0)))
s=s.cut(box(-179,404,39,33,6,23)).cut(box(-121,404,42,113,6,77));add('M04_Rear_IO',s)
add('M07_RearServicePlate',box(-122,402.5,41,115,2.5,79),edge)
for j,(x,z,r) in enumerate(rear):add('J%02i_Rear'%(10+j),ring(x,406,z,r,r*.69,3,(0,1,0)),gold if r==4 else edge)
add('G03_RearVent',slots(405,-230,230,297,346,12,8,0,1.45))
top=box(-234.75,156,346,469.5,253,6.5)
for j,(x,y) in enumerate([(-153,225),(-51,225),(51,225),(153,225),(-94,330),(94,330)]):
    top=top.cut(cyl(x,y,345,32,9));add('T%02i_VentLip'%j,ring(x,y,347,32,26,5.5,(0,0,1)),dark)
add('M05_Top',top)
# Envelope proxies only; no live circuitry.
for j,(x,y,r,h) in enumerate([(x,225,27,132) for x in (-153,-51,51,153)]+[(x,330,19,103) for x in (-94,94)]+[(x,185,10,47) for x in (-191,-89,89,191)]):
    add('V%02i_Base'%j,cyl(x,y,176,r*.79,17),gold)
    pts=[(0,0),(.67,0),(.73,.12),(.95,.32),(1,.55),(.85,.79),(.50,.93),(.13,1),(0,1)]
    profile=wire([(x+a*r,y,193+b*h) for a,b in pts]);add('V%02i_Envelope'%j,P.Face(profile).revolve(V(x,y,193),V(0,0,1),360),glass)
for j,x in enumerate((-164,-55,55,164)):add('TX%i_Proxy'%j,cyl(x-34,95,118,37,68,(1,0,0)),gold)
for j,x in enumerate((-171,-57,57,171)):add('M06_Saddle%i'%j,box(x-22,70,23,44,50,68),dark)
# Export each functional group in assembly coordinates. Headless Part.export keeps product names.
for n,prefix in [('Upper_guard','G01'),('Lower_guard','G02'),('Woodwork','W')]:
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
doc.recompute();Import.export([o for o,_ in parts],str(out/'NARUKAMI-R01.step'))
s=P.read(str(out/'NARUKAMI-R01.step'));bb=s.BoundBox
dims=[bb.XLength,bb.YLength,bb.ZLength];assert all(abs(a-b)<.02 for a,b in zip(dims,[493.5,409,352.5])),dims
(out/'verification.json').write_text(json.dumps(dict(unit='mm',bbox=dims,objects=len(parts),step_solids=len(s.Solids),upper_slots=300,lower_bays=24),indent=2))
# Rasterise the same B-rep tessellation, orthographic front-left view, painter sorted.
def preview():
    import numpy as np
    from PIL import ImageFont
    W,H=1420,1120
    rgb=np.empty((H,W,3),np.uint8);rgb[:]=(240,238,231)
    depth=np.full((H,W),-1e9,dtype=np.float32)
    eye=V(-.48,-.84,.31);eye.normalize();right=V(-eye.y,eye.x,0);right.normalize();up=eye.cross(right)
    for o,col in parts:
        pts,fs=o.Shape.tessellate(.30)
        proj=[(710+1.82*right.dot(p-V(0,205,170)),580-1.82*up.dot(p-V(0,205,170)),eye.dot(p)) for p in pts]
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
    d.text((54,81),'ENCLOSURE STUDY     /     R01',font=font(16),fill=(104,101,91))
    d.line((54,1055,1366,1055),fill=(177,171,155),width=2)
    d.text((54,1070),'ASSEMBLED    /    FRONT LEFT',font=font(17),fill=(69,69,64))
    d.text((1060,1070),'493.5  x  409  x  352.5  mm',font=font(20),fill=(69,69,64))
    im.save(root/'01_Exterior.png')

preview()
