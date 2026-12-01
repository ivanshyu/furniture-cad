"""D04 joint assembly. Coordinates in mm. Run with CadQuery 2.8 and NumPy."""
from pathlib import Path
import sys, json, itertools, math, csv
import cadquery as cq
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent.parent/'ENVY_Restudy_D02'))
import build as old
box,drill=old.box,old.drill
parts={}
wood=(.72,.48,.28);steel=(.50,.52,.54);metal=(.19,.21,.23)
def add(name,s,colour):
    s=s.clean()
    assert s.isValid() and len(s.Solids())>=1,name
    parts[name]=(s,colour)
def rounded_profile(pts,y0,y1,r):
    # Radius on every edge parallel to tool axis, including inside corners of the pocket.
    return cq.Workplane('XZ').polyline(pts).close().extrude(y1-y0).edges('|Y').fillet(r).val().translate((0,y1,0))
def bore_y(x,y,z,r,d):return drill(x,y,z,r,d,(0,1,0))
def plate_y(x,y,z,w,h,t,r):
    return box(0,0,0,w,h,t,r).rotate((0,0,0),(1,0,0),90).translate((x,y+t,z))
def stock(z,h):
    return cq.Workplane('XY').box(330,332,h,centered=False).edges().fillet(1.5).val().translate((0,0,z))
def relieved_hole(x,y,z,r,h,ex,ey):
    if ex==ey==0:return drill(x,y,z,r,h)
    return box(x-r-ex,y-r-ey,z,2*(r+ex),2*(r+ey),h,r-.01)
base=cq.Assembly.load(str(HERE.parent.parent/'ENVY_Restudy_D02/CAD/ENVY-D02.step'))
prior={n.split('/')[-1]:(s.moved(loc),c.toTuple()[:3] if c else metal) for s,n,loc,c in base}
upper_front=[(63,35),(267,35)]
upper_rear=[(62,82.5),(268,82.5)]
lower_xy=list(itertools.product((13,317),(59,173,289)))
top=stock(60,40).cut(box(13,12,55,304,305,33,3.2),box(11,197,53,307,112,56,3.2))
low=stock(0,39).cut(box(24,16,-2,282,300,50,4))
for is_top in (True,False):
    s=top if is_top else low
    cut=rounded_profile(old.valley(100 if is_top else 0,is_top),-1,198 if is_top else 333,1.6)
    s=s.cut(cut)
    if is_top:
        # E03: shallow open-bottom stepped rebate with a timber back, not a long tunnel.
        # Depths measured from the front face Y=0; profile dimensions are trial estimates.
        s=s.cut(bore_y(165,-1,49.5,36.5,3.5),bore_y(165,2.5,49.5,34.5,3))
    else:
        s=s.cut(bore_y(165,-1,49.5,38.5,10),bore_y(165,9,49.5,36,12))
    if is_top:top=s
    else:low=s
for x,y in old.SOCKETS:top=top.cut(drill(x,y,52,21.5,55),drill(x,y,87,25,4.5))
# Factory CNC footage 5:23-5:36: keep two timber webs below the removable insert.
for y in (59,101,141):
    top=top.cut(box(154,y,84,22,34,12,2.5))
top=top.cut(box(135,25,87,60,9,16,3))
for x in (105,225):top=top.cut(drill(x,35,82,2,22))
for x,y in upper_front:top=top.cut(relieved_hole(x,y,82,2.75,24,.8 if x>165 else 0,.8))
for a in (22,215):
    pts=[(a-2,39),(a+2,39),(a+22,24.8),(a+71,24.8),(a+91,39),(a+95,39),(a+95,45),(a-2,45)]
    low=low.cut(rounded_profile(pts,-1,16.6,1.6))
rear=[(21,39),(26,38),(42,27),(46,26),(284,26),(288,27),(304,38),(309,39)]
lo_cut=old.profile(rear+[(309,43),(21,43)],315,333)
up_cut=old.profile([(x,99-z) for x,z in rear]+[(309,56),(21,56)],315,333)
# Fillet only pocket corners along Y. Exterior metal trims also use their own shallow seat.
def softened(cutter,r):
    return cq.Workplane(obj=cutter).edges('|Y').fillet(r).val()
low=low.cut(softened(lo_cut,1.1));top=top.cut(softened(up_cut,1.1))
# The removable rear garnish is seated in an end-face pocket, with relief around sharp trim corners.
for is_top in (True,False):
    shape=prior['R_recess_trim_'+str(int(is_top))][0]
    # simple round-ended bounding recess; cover hides the pocket and retaining plate.
    seat=plate_y(19.5,331.15,9 if not is_top else 56,291,34.5,.85,1.55)
    if is_top:top=top.cut(seat)
    else:low=low.cut(seat)
for x,z in upper_rear:
    ex=.8 if x>165 else 0
    slot=relieved_hole(0,0,0,2.75,34,ex,0).rotate((0,0,0),(1,0,0),-90).translate((x,300,z))
    top=top.cut(plate_y(x-15.25-ex,327,z-6.25,30.5+2*ex,12.5,7,2.1),slot)
for x,y in lower_xy:
    ex=.8 if x>165 else 0;ey=.8 if y!=173 else 0
    low=low.cut(relieved_hole(x,y,-1,2.75,42,ex,ey),relieved_hole(x,y,-1,8.5,9,ex,ey))
for x in (21,309):
    for y in old.TABS:
        ear_x=18.5 if x==21 else 311.5
        low=low.cut(box(14 if x==21 else 304,y-13,-1,12,26,11,2.5),drill(ear_x,y,9,1.2,14))
        side=int(x>165);ix=35 if not side else 295
        ear=box(15 if not side else 290,y-10,7,25,20,3,2).cut(drill(ear_x,y,6,2,6),drill(ix,y,6,1.65,6))
        add(f'L_ear_{side}_{y}',ear,metal)
        add(f'L_ear_screw_{side}_{y}',drill(ear_x,y,4.7,3.2,2.3).fuse(drill(ear_x,y,7,1.15,13)),steel)
# Flat-bottom M5 socket-head stack, major thread represented at pitch/minor clearance in CAD.
def bolt_up(x,y,seat,length):
    add(f'LOW_washer_{x}_{y}',drill(x,y,seat-1.6,8,1.6).cut(drill(x,y,seat-2,2.65,3)),steel)
    sh=drill(x,y,seat-6.6,4.25,5).fuse(drill(x,y,seat-1.6,2.05,length))
    add(f'LOW_M5x45_{x}_{y}',sh,steel)
for x,y in lower_xy:bolt_up(x,y,8,45)
for x,y in upper_front:
    add(f'UP_washer_{x}',drill(x,y,100,8,1.6).cut(drill(x,y,99,2.65,4)),steel)
    add(f'UP_M5x30_{x}',drill(x,y,101.6,4.25,5).fuse(drill(x,y,71.6,2.05,30)),steel)
for x,z in upper_rear:
    # 90 degree countersink. Countersunk screw overall length includes its head.
    plate=plate_y(x-15,327,z-6,30,12,4,2)
    cone=cq.Solid.makeCone(5,2.75,2.25,cq.Vector(x,331,z),cq.Vector(0,-1,0))
    add(f'REAR_pressure_plate_{x}',plate.cut(cone,bore_y(x,326,z,2.75,6)),steel)
    head=cq.Solid.makeCone(4.9,2.05,2.85,cq.Vector(x,331,z),cq.Vector(0,-1,0))
    add(f'REAR_M5x25_{x}',head.fuse(bore_y(x,306,z,2.05,22.16)),steel)
# Remove obsolete taps and replace in a clean longitudinal flange; original outer rail profile retained.
for side in (0,1):
    n=f'M_side_{side}';s=prior[n][0]
    oldx=18 if side==0 else 312
    for y in old.ROWS:s=s.fuse(drill(oldx,y,39,1.65,10))
    for y in old.UPFIX:
        # Never extend fill past the old material boundary at the end of the lower flange.
        fill=drill(oldx,y,39,4.1,18).fuse(drill(oldx,y,57,2.25,3))
        stockmask=box(12 if side==0 else 300,10,39,18,312,8).fuse(box(12 if side==0 else 300,10,47,18,318,13))
        s=s.fuse(fill.intersect(stockmask))
    for y in old.ROWS:s=s.cut(drill(13 if not side else 317,y,38,2.1,19))
    add(n,s,metal)
deck=box(30,17,84,270,298,4)
for x,y in old.SOCKETS:deck=deck.cut(drill(x,y,83,19,7))
for y in (59,101,141):deck=deck.cut(box(154,y,83,22,34,8,2.5))
# V01: non-dimensional reference; preserve the four centres and screw lands.
for x,y in old.SOCKETS:
    for a in ((0,90,-90) if x<165 else (180,90,-90)):
        def xy(r,d):
            t=math.radians(a+d)
            return (x+r*math.cos(t),y+r*math.sin(t))
        arc=(cq.Workplane('XY').moveTo(*xy(23,-16)).threePointArc(xy(23,0),xy(23,16))
             .lineTo(*xy(21.4,16)).threePointArc(xy(21.4,0),xy(21.4,-16)).close()
             .extrude(6).val().translate((0,0,83)))
        deck=deck.cut(arc)
for x in (114,193):
    for y in (114,120,126):deck=deck.cut(box(x,y,83,23,2,6,.8))
for x,y in ((96,238),(160,252),(227,238)):
    deck=deck.cut(box(x,y,83,6,25,6,1.5))
frontbeam=box(30,23,58,270,24,26)
for x,y in upper_front:
    deck=deck.cut(drill(x,y,83,2.75,6))
    frontbeam=frontbeam.cut(drill(x,y,65,2.1,21))
add('M_deck',deck,metal);add('M_front_crossmember',frontbeam,metal)
rear_bar=box(30,288,62,270,29,26)
deck=deck.cut(rear_bar)
for x,z in upper_rear:
    rear_bar=rear_bar.cut(bore_y(x,300,z,2.1,19))
    deck=deck.cut(bore_y(x,300,z,2.1,19))
parts['M_deck']=(deck.clean(),metal)
add('M_rear_crossmember',rear_bar,metal)
cover=prior['M_service_cover'][0]
for x,y in itertools.product((39,291),(40,293)):cover=cover.cut(drill(x,y,3,15.4,6))
add('M_service_cover',cover,metal)
spine=box(150,56,92,30,122,.7,1.2)
for y in (59,101,141):
    for off in (3,10,17,24):spine=spine.cut(box(155,y+off,91,20,2,3,.8))
# valley inside radius may require slight edge relief at strip. Derive directly against milled wood.
add('T_centre_spine',spine.cut(top),metal)
# Independent front bridge; feet contact deck through the existing wood relief.
bridge=box(141,25.5,96,48,8,3.5,1.5)
for x in (143,183):bridge=bridge.fuse(box(x,26.5,88,4,6,8.2,1))
add('T_front_bridge',bridge.cut(top),metal)
for x in (28,109,207,302):
    for z in (19,80):
        pilot=bore_y(x,320,z,.9,13)
        if z==80:top=top.cut(pilot)
        else:low=low.cut(pilot)
        # Ø2.5 wood screw, simplified root. The head holds the removable rear trim.
        add(f'TRIM_screw_{x}_{z}',bore_y(x,324,z,.85,8).fuse(bore_y(x,332,z,2.4,1.2)),steel)
add('W01_UPPER',top,wood);add('W02_LOWER',low,wood)
# The front register and the narrow control surrounds form one machined faceplate.
face=prior['F_face'][0].fuse(prior['F_upper_lip'][0],prior['F_lower_lip'][0]).cut(low,top).clean()
assert len(face.Solids())==1
add('F_face',face,metal)
for n,(s,c) in prior.items():
    if n in parts or n.startswith(('U_insert','U_bolt','L_bolt')) or n in ('T_pin_63','T_pin_267','M_beam_288','F_upper_lip','F_lower_lip'):continue
    if n=='T_hood':
        # Only the visible right wall; preserve the roof and outer envelope.
        for y in (212,240,268):
            for z in (148,151.5,155):
                s=s.cut(box(312,y,z,6,20,1.5))
    if n=='F_dial_bezel':
        # Upper cheeks follow the front face, rather than a plain circular disk.
        cheek=old.profile([(125,52),(125,95),(133,97),(144,93),(186,93),
                           (197,97),(205,95),(205,52)],-5,0)
        cheek=cheek.cut(bore_y(165,-6,49.5,35,8))
        s=s.fuse(cheek)
        for x in (132,198):s=s.cut(bore_y(x,-6,89,1.8,8))
    if n=='R_panel':s=s.cut(top,low)
    if n.startswith('F_'):s=s.cut(low,top)
    if n.startswith('R_recess_trim'):s=s.cut(top,low)
    add(n,s,c)
# Geometrically verify tool 접근 along the bolt axis at its assembly stage.
def verify_clear(tool,excluded):
    bb=tool.BoundingBox()
    for n,(s,c) in parts.items():
        if excluded(n):continue
        if overlaps(bb,s.BoundingBox()):
            v=tool.intersect(s).Volume()
            assert v<.02,('access',n,v)
def overlaps(a,b):
    return all(min(getattr(a,k+'max'),getattr(b,k+'max'))-max(getattr(a,k+'min'),getattr(b,k+'min'))>1e-5 for k in 'xyz')
for x,y in upper_front:verify_clear(drill(x,y,106.61,5,80),lambda n:False)
for x,z in upper_rear:verify_clear(bore_y(x,331.01,z,5,70),lambda n:n.startswith('R_recess_trim'))
for x,y in lower_xy:verify_clear(drill(x,y,-65,5,66.39),lambda n:False)
assembly=cq.Assembly(name='ENVY_D04'); prior_list=[];errors=[]
for n,(s,c) in parts.items():
    bb=s.BoundingBox()
    for nn,ss,bb2 in prior_list:
        if overlaps(bb,bb2):
            v=s.intersect(ss).Volume()
            if v>.025:errors.append((n,nn,round(v,3)))
    assembly.add(s,name=n,color=cq.Color(*c));prior_list.append((n,s,bb))
print('interferences',errors,flush=True);assert not errors
for n in ('W01_UPPER','W02_LOWER','T_centre_spine','T_front_bridge','M_deck','T_hood','F_dial_bezel'):
    cq.exporters.export(parts[n][0],str(HERE/(n+'.step')))
assembly.export(str(HERE/'ENVY-D04.step'))
check=cq.importers.importStep(str(HERE/'ENVY-D04.step')).val()
assert check.isValid()
print('solids',len(check.Solids()),flush=True)
