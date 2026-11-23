"""Build P01 carcasses. Python 3.12, CadQuery 2.8, ezdxf 1.4 and reportlab."""
from pathlib import Path
from dataclasses import dataclass, field
from collections import Counter, defaultdict
import csv
import math
import sys

import cadquery as cq
import ezdxf
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import landscape,A3
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parent
CONFIG = { # cabinet width, depth, metal side height, upper wood thickness, roof elevation above feet, target payload kg
    "ENVY": (330,350,72,10,185,20),
    "BLISS": (470,470,90,12,270,32),
    "EOS": (470,470,95,12,250,32),
}
AL="6061-T6"
WOOD="Walnut-faced birch ply"
STEEL="DC01 steel"
PAD="Neoprene 70 Shore A"

# Local XY front face. Geometry tuples: lower left + width/height/corner radius, or center + radius.
def rect(x,y,w,h,r=0): return ("R",x,y,w,h,r)
def circ(x,y,r): return ("C",x,y,r)
def grid(xs,ys): return [(x,y) for x in xs for y in ys]
def holes(points,d): return [circ(x,y,d/2) for x,y in points]

@dataclass
class Part:
    id:str
    name:str
    mat:str
    t:float
    outline:tuple
    cuts:list=field(default_factory=list)
    notes:list=field(default_factory=list)
    # Edge drills as (point on entrance, inward direction, pilot diameter, total cylindrical depth).
    edge:list=field(default_factory=list)

def project(model):
    w,d,h,tw,height,load=CONFIG[model]
    wall,base,deck=14,3,6
    cheek=8 if model=="EOS" else 0
    foot=16 if model=="ENVY" else 10
    z=base+h
    ya,yb=13,d-3
    rail=yb-ya
    cy=round(.65*d)
    cx=30
    cw,cd=w-2*cx,d-12-cy
    roof=height-foot
    ch=roof-z-deck
    beams=[cy+16,cy+cd-16]
    edge_y=[24,round(d*.37),round(d*.59),d-24]
    parts={}; placements=[]
    def put(id,name,mat,t,out,cut,notes,axis,points,edge=()):
        parts[id]=Part(id,name,mat,t,out,cut,notes,list(edge))
        placements.extend((id,axis,p) for p in points)
    rim=grid([cheek+7,w-cheek-7],edge_y)
    n=6 if model=="BLISS" else 2
    xs=([44+i*(w-88)/5 for i in range(6)] if n==6 else [round(.22*w),w-round(.22*w)])
    sockets=grid(xs,[round(d*.17),round(d*.45)])
    ring=[(0,29),(-25.115,-14.5),(25.115,-14.5)]
    flange=[(x+a,y+b) for x,y in sockets for a,b in ring]
    # Two bands of rounded ventilation slots; leave tube adapters and rear load zone intact.
    vx=[x for x in range(34,w-33,22)]
    vents=[rect(x-6,round(.31*d)-3,12,6,2) for x in vx]
    beamholes=grid([55,w-55],beams)
    capholes=grid([cx+10,w-cx-10],[cy+33,cy+cd-33])
    wire=(w/2,cy+cd/2)
    topcut=holes(rim,4.5)+holes(sockets,50)+holes(flange,2.5)+vents+holes(beamholes,5.5)+holes(capholes,4.5)+holes([wire],24)
    put("01","Load deck",AL,deck,rect(0,0,w,d,3),topcut,
        ["Tap all D2.50 pilots M3 x 0.5 THRU. Other circles THRU as drawn.",
         "D24 rear feedthrough: fit edge protection matched to the final wiring harness."],
        "XY",[(0,0,z)])
    bottomvents=[rect(x-4,y,8,32,3) for x in vx for y in (round(d*.23),round(d*.48),round(d*.73))]
    put("02","Removable floor",AL,base,rect(0,0,w,d,3),holes(rim,4.5)+bottomvents,[],
        "XY",[(0,0,0)])
    # Rail local X = depth, local Y = height, extrusion = global +X.
    ends=[17,h-17]
    rail_edge=[((y-ya,v,7),(0,sgn,0),3.3,13) for y in edge_y for v,sgn in ((0,1),(h,-1))]
    rail_edge += [((v,k,7),(sgn,0,0),3.3,13) for k in ends for v,sgn in ((0,1),(rail,-1))]
    beam_ends=grid([b-ya for b in beams],[h-22,h-8])
    cheek_mount=[(y,h/2) for y in (36,round(rail/2),rail-36)]
    put("03","Longitudinal side rail",AL,wall,rect(0,0,rail,h),
        holes(beam_ends,5.5)+(holes(cheek_mount,3.3) if cheek else []),
        ["All edge pilots D3.3 x 13 deep, tap M4 x 0.7 full thread 10 min.",
         "D5.5 THRU: countersink both faces D10.4 x 90 deg. EOS broad face D3.3: tap M4 THRU."],"YZ",[(cheek,ya,base),(w-wall-cheek,ya,base)],rail_edge)
    # Beam top pilots and blind end taps.
    bw,bh=25,30
    bx=wall+cheek
    be=[((v,bw/2,k),(sgn,0,0),4.2,17) for v,sgn in ((0,1),(w-2*bx,-1)) for k in (8,22)]
    put("04","Transformer crossbeam",AL,bh,rect(0,0,w-2*bx,bw),
        holes([(55-bx,bw/2),(w-55-bx,bw/2)],4.2),
        ["Broad-face D4.2: tap M5 x 0.8 THRU. End pilots D4.2 x 17, tap M5 full thread 14 min."],
        "XY",[(bx,b-bw/2,z-bh) for b in beams],be)
    facefix=grid([cheek+7,w-cheek-7],ends)
    front=holes(facefix,4.5)
    knobs=([round(w*.23),round(w*.77)] if model=="BLISS" else [w/2])
    knob_z=18 if model=="EOS" else h/2
    knob_r={"EOS":14,"BLISS":26,"ENVY":26}[model]
    front+=holes([(x,knob_z) for x in knobs],7.2)
    grilles=[]
    if model!="ENVY":
        gw=round(.33*w) if model=="EOS" else round(.24*w)
        gh=h-30
        grilles=[(15,15),(w-15-gw,15)] if model=="EOS" else [((w-gw)/2,18)]
        gp=grid([6,gw-6],[6,gh-6])
        front+=holes([(gx+x,gy+y) for gx,gy in grilles for x,y in gp],2.5)
    fascia=model=="ENVY"
    trimxs=[28,w/2,w-28]
    trimh=18
    if fascia: front+=holes(grid(trimxs,[trimh/2,h-trimh/2]),3.5)
    if model=="BLISS":front+=holes(grid(trimxs,[6]),3.5)
    # Large EOS screen window provision, closed by detachable plate.
    if model=="EOS":
        front += [rect(w/2-35,h/2-13,70,26,3)]+holes(grid([w/2-40,w/2+40],[h/2-17,h/2+17]),3.4)
    put("05","Service front panel",AL,3,rect(0,0,w,h),front,
        ["D7.2 shaft bushing interface. D2.5 holes tap M3 THRU. Complete I/O for selected parts.",
         "D4.5 rail screws: countersink D8.4 x 90 deg on outer face (local Z=3)."],
        "XZ",[(0,ya,base)])
    put("06","Rear I-O blank",AL,3,rect(0,0,w,h),holes(facefix,4.5),
        ["D4.5: countersink D8.4 x 90 deg on outside (local Z=0)."],
        "XZ",[(0,d,base)])
    woodcut=holes(rim,4.5)+holes(sockets,68)+vents+[rect(cx-3,cy-3,cw+6,cd+6,2)]
    put("07","Upper wood escutcheon",WOOD,tw,rect(0,0,w,d,6),woodcut,
        ["Face grain along X. Seal all cut edges. Large rear aperture clears welded hood."],"XY",[(0,0,z+deck)])
    put("08","Socket adapter blank",AL,3,circ(0,0,33),holes(ring,3.4),
        ["Centre bore reserved for selected tube socket; use actual maker drill template.",
         "Keep fastener lands and bolt circle intact. Origin at disc centre."],"XY",[(x,y,z+deck) for x,y in sockets])
    # A five-panel welded transformer cover, top laps side and end walls.
    put("09","Hood roof",STEEL,2,rect(0,0,cw,cd),[],[],"XY",[(cx,cy,roof-2)])
    put("10","Hood end wall",STEEL,2,rect(0,0,cw,ch-2),[],[],"XZ",
        [(cx,cy+2,z+deck),(cx,cy+cd,z+deck)])
    hood_vents=[rect(u-2.5,v,5,19,2) for u in range(17,int(cd)-15,12) for v in (12,ch-33)]
    put("11","Hood side wall",STEEL,2,rect(0,0,cd-4,ch-2),hood_vents,[],"YZ",
        [(cx,cy+2,z+deck),(cx+cw-2,cy+2,z+deck)])
    put("12","Hood weld lug",STEEL,6,rect(0,0,16,20),holes([(8,10)],3.3),
        ["Tap M4 x 0.7 THRU after welding. Lug underside flush with hood underside."],"XY",
        [(x-8,y-10,z+deck) for x,y in capholes])
    if fascia or model=="BLISS":
        band_h=trimh if fascia else 12
        put("13","Front wood band",WOOD,10,rect(0,0,w,band_h,3),[],
            ["Inside face: pilot D2 x 7 deep at listed points. Fit from rear of front panel."],"XZ",
            [(0,10,base+y) for y in ([0,h-trimh] if fascia else [0])],
            [((x,band_h/2,0),(0,0,1),2,7) for x in trimxs])
    if model=="EOS":
        put("14","Display blanking plate",AL,4,rect(0,0,90,44,2),
            holes(grid([5,85],[5,39]),2.5),["Tap M3 x 0.5 THRU. Black finish towards window."],
            "XZ",[(w/2-45,ya+4,base+h/2-22)])
    pad_x=3 if model=="ENVY" else cheek
    padloc=grid([pad_x,w-pad_x-24],[38,d-62])
    put("15","Bonded foot pad",PAD,foot,rect(0,0,24,24,3),[],
        ["Bond on cleaned floor with neoprene-to-metal contact adhesive per supplier TDS."],
        "XY",[(x,y,-foot) for x,y in padloc])
    put("16","Turned control knob",AL,18,circ(0,0,knob_r),[],
        ["Ream blind axial bore D6 H7 x 14 deep from rear. Radial pilot D2.5: tap M3 to bore.",
         "M3 x 4 cup-point grub screw on shaft flat. Shaft fit requires selected control."],"XZ",
        [(x,-1 if fascia else 9,base+knob_z) for x in knobs],
        [((0,0,0),(0,0,1),6,14),((0,-knob_r,7),(0,1,0),2.5,knob_r)])
    if grilles:
        slots=[rect(14,y,gw-28,3,1) for y in range(8,gh-6,7)]
        put("17","Removable slotted face trim",AL,5,rect(0,0,gw,gh,3),holes(gp,3.4)+slots,
            ["Mill slots THRU. Mount to tapped front panel with four M3 screws."],
            "XZ",[(x,10,base+y) for x,y in grilles])
    if model=="ENVY":
        put("18","Lower wood escutcheon",WOOD,6,rect(0,0,w,d,4),
            bottomvents+holes(rim,4.5)+[rect(x-1,y-1,26,26,3) for x,y in padloc],
            ["Match vents to floor. Feet contact metal floor through four relief windows."],"XY",[(0,0,-6)])
    if cheek:
        for id,x in [("19",0),("20",w-cheek)]:
            put(id,"Side cheek "+("LH" if id=="19" else "RH"),WOOD,cheek,rect(0,0,rail,h,3),
                holes(beam_ends,12)+holes(cheek_mount,4.5),
                ["D4.5 holes: outer face CSK D8.4 x 90 deg. D12 holes clear beam fasteners."],
                "YZ",[(x,ya,base)])
    tx,ty=50,cy+4
    tray_w,tray_d=w-2*tx,cd-8
    slotw=38 if model=="ENVY" else 64
    sx=[tray_w*f for f in (.2,.5,.8)]
    sy=[beams[0]+17-ty,beams[1]-17-ty]
    put("21","Transformer mounting tray",AL,6,rect(0,0,tray_w,tray_d,3),
        holes([(x-tx,y-ty) for x,y in beamholes],5.5)+holes([(wire[0]-tx,wire[1]-ty)],24)+
        [rect(x-slotw/2,y-3.25,slotw,6.5,3) for x,y in grid(sx,sy)],
        ["Six adjustable M5 mounting slots. Install component bolts before fastening tray.",
         "Use large OD washers. Maintain minimum 3 mm clearance under bolt heads."],
        "XY",[(tx,ty,z+deck+10)])
    put("22","Tray bearing strip",AL,10,rect(0,0,tray_w,18),
        holes([(x-tx,9) for x in (55,w-55)],5.5),
        ["Place directly above beam centreline. M5 x 35 passes tray, strip and deck."],
        "XY",[(tx,y-9,z+deck) for y in beams])
    return parts,placements

def prism(shape,t):
    wp=cq.Workplane("XY")
    if shape[0]=="C":
        _,x,y,r=shape
        return wp.center(x,y).circle(r).extrude(t)
    _,x,y,w,h,r=shape
    p=wp.box(w,h,t,centered=False)
    if r: p=p.edges("|Z").fillet(r)
    return p.translate((x,y,0))

def solid(p):
    obj=prism(p.outline,p.t)
    tools=[prism(s,p.t+2).translate((0,0,-1)).val() for s in p.cuts]
    for s in p.cuts:
        if s[0]!="C" or p.id not in ("03","05","06","19","20"):continue
        r=s[3]
        if r != (2.75 if p.id=="03" else 2.25):continue
        outer=5.2 if p.id=="03" else 4.2
        ends=([0,p.t] if p.id=="03" else [p.t if p.id in ("05","20") else 0])
        for face in ends:
            tools.append(cq.Solid.makeCone(outer,r,outer-r,cq.Vector(s[1],s[2],face),cq.Vector(0,0,1 if face==0 else -1)))
    for pt,axis,d,depth in p.edge:
        tools.append(cq.Solid.makeCylinder(d/2,depth,cq.Vector(*pt),cq.Vector(*axis)))
    return obj.val().cut(*tools) if tools else obj.val()

def coords(p):
    if p[0]=="C": return (p[1]-p[3],p[2]-p[3],2*p[3],2*p[3])
    return p[1:5]

def poly(s):
    _,x,y,w,h,r=s
    if not r: return [(x,y,0),(x+w,y,0),(x+w,y+h,0),(x,y+h,0)]
    b=math.tan(math.pi/8)
    return [(x+r,y,0),(x+w-r,y,b),(x+w,y+r,0),(x+w,y+h-r,b),
            (x+w-r,y+h,0),(x+r,y+h,b),(x,y+h-r,0),(x,y+r,b)]

def export_dxf(p,path):
    doc=ezdxf.new("R2010");doc.units=4
    doc.layers.new("OUTLINE");doc.layers.new("THRU_OR_TAP_PILOT")
    ms=doc.modelspace()
    for i,s in enumerate([p.outline]+p.cuts):
        at={"layer":"OUTLINE" if i==0 else "THRU_OR_TAP_PILOT"}
        if s[0]=="C": ms.add_circle(s[1:3],s[3],dxfattribs=at)
        else: ms.add_lwpolyline(poly(s),format="xyb",close=True,dxfattribs=at)
    doc.saveas(path)

def oriented(s,axis,pt):
    if axis=="XZ": s=s.rotate((0,0,0),(1,0,0),90)
    if axis=="YZ": s=s.rotate((0,0,0),(1,1,1),120)
    return s.translate(pt)

def num(v): return f"{v:.3f}".rstrip("0").rstrip(".")

def pdf(model,parts,placements,out):
    pw,ph=landscape(A3); c=Canvas(str(out),pagesize=(pw,ph))
    c.setTitle(f"{model} | P01 mechanical drawings")
    def txt(x,y,s,size=11,bold=False):
        c.setFont("Helvetica-Bold" if bold else "Helvetica",size);c.drawString(x,y,s)
    def frame(title,idx):
        c.setFillColor(HexColor("#122f3a"));c.rect(0,ph-80,pw,80,fill=1,stroke=0)
        c.setFillColorRGB(1,1,1);txt(38,ph-32,f"MECHANICAL   /   {model}   /   P01",13)
        txt(38,ph-61,title,23,True);c.setFillColorRGB(0,0,0)
        txt(38,23,f"{model}-{idx}     |     P01     |     2026-11-22     |     mm     |     NTS     |     Codex   /   Checker: pending",10)
        txt(755,23,"PROTOTYPE - NOT FOR PRODUCTION",13,True)
    w,d,h,tw,height,load=CONFIG[model]
    frame("Assembly and load path","GA")
    c.drawImage(str(out.parent/"Assembly.png"),30,155,735,530,preserveAspectRatio=True,anchor="c")
    c.setFillColorRGB(0,0,0)
    txt(38,110,"Assembled mechanical parts. Purchased fasteners and amplifier electronics omitted.",10)
    txt(786,ph-124,"ASSEMBLED EMPTY CASE",15,True)
    for i,s in enumerate([f"Width {w}   /   body depth {d}   /   height {height}",f"Control knob projects {19 if model=='ENVY' else 9} mm ahead of body.",f"Nominal payload {load} kg on two rear beams.","Dimensions include feet and hood; exclude tubes.","Datum: left / front / floor underside (Z = 0).","Install beams against deck before fitting hood.","Fit adapters, escutcheon and service panels.","Attach hood from underside; fit floor last.","See shop guide for hardware, finish and test."]):
        txt(786,ph-153-23*i,s,11)
    txt(786,ph-395,"PART INDEX   /   QTY PER UNIT",14,True)
    counts=Counter(i for i,_,_ in placements)
    for j,(i,p) in enumerate(parts.items()):txt(786,ph-422-j*19,f"{i}     {p.name}    ({counts[i]})",10)
    c.showPage()
    frame("Frame assembly and transformer mounting","GA-02")
    for i,(file,label,caption) in enumerate([
        ("Frame.png","01   /   Structural frame","Fit beams 04 flush to rail tops. Two M5 screws per beam end."),
        ("Load-tray.png","02   /   Load tray with hood removed","Install two strips 22 under tray 21, directly over the beam axes.")]):
        left=35+i*570
        c.drawImage(str(out.parent/file),left,330,550,370,preserveAspectRatio=True,anchor="c")
        txt(left,302,label,17,True);txt(left,276,caption,11)
    txt(35,217,"REFERENCE PLANES",14,True)
    for i,s in enumerate(["XY parts: local X = right, Y = rear, thickness = up.",
                          "XZ parts: local X = right, Y = up, thickness = front.",
                          "YZ parts: local X = rear, Y = up, thickness = right.",
                          "See placement.csv for every part origin in assembly coordinates."]):txt(35,191-i*21,s,11)
    txt(605,217,"FIRST ARTICLE / STATIC VERTICAL LOAD",14,True)
    for i,s in enumerate([f"Service payload {load} kg. Proof load {1.5*load:g} kg, 30 min, room temperature.",
                          "Use four equal load pads on tray, two over each mounting slot row.",
                          "Measure beam and tray displacement relative to unloaded side rails.",
                          "Peak <= 1.0 mm; residual <= 0.10 mm. See shop guide for procedure."]):txt(605,191-i*21,s,11)
    c.showPage()
    for id,p in parts.items():
        frame(p.name,id); ox,oy,ww,hh=coords(p.outline)
        scale=min(690/ww,470/hh,5)
        px=75-ox*scale;py=195-oy*scale
        def shape(s):
            if s[0]=="C":c.circle(px+s[1]*scale,py+s[2]*scale,s[3]*scale)
            else:
                _,x,y,b,l,r=s;c.roundRect(px+x*scale,py+y*scale,b*scale,l*scale,r*scale)
        c.setLineWidth(.9);shape(p.outline)
        for s in p.cuts:shape(s)
        xx=px+ox*scale; yy=py+oy*scale
        for x in (xx,xx+ww*scale):c.line(x,yy-7,x,yy-32)
        c.line(xx,yy-25,xx+ww*scale,yy-25)
        txt(xx+ww*scale/2-9,yy-42,num(ww),12,True)
        for y in (yy,yy+hh*scale):c.line(xx-8,y,xx-28,y)
        c.line(xx-23,yy,xx-23,yy+hh*scale)
        c.saveState();c.translate(xx-29,yy+hh*scale/2-5);c.rotate(90);txt(0,0,num(hh),12,True);c.restoreState()
        txt(790,ph-128,"PART SPECIFICATION",16,True)
        for j,s in enumerate([f"{model}-{id}   /   {counts[id]} per unit",p.mat,f"Thickness {num(p.t)} mm",f"Local profile: {num(ww)} x {num(hh)} mm","1:1 DXF controls all planar positions.","Local origin at lower left or disc centre.","Edge drills are secondary machining.","See feature schedule for XYZ drill entry."]):
            txt(790,ph-162-26*j,s)
        for j,s in enumerate(p.notes):txt(48,108-j*19,s,11)
        txt(790,ph-410,"TOLERANCES  /  FINISHED PART",13,True)
        for j,s in enumerate(["Metal outline +/-0.20; wood +/-0.30.","Mating hole centres +/-0.10 per axis.","Hole diameter +0.10 / 0 unless tapped.","Deburr; break exposed edges 0.2-0.4."]):txt(790,ph-437-22*j,s)
        c.showPage()
        groups=defaultdict(list)
        for s in p.cuts:
            groups[(s[0],*s[3:])].append(s[1:3])
        ops=[]
        for sig,pts in groups.items():
            if sig[0]=="C":op="Through circle   D"+num(2*sig[1])
            else:op=f"Through window   {num(sig[1])} x {num(sig[2])}   R{num(sig[3])}"
            by_y=defaultdict(list)
            for x,y in pts:by_y[y].append(x)
            rows=defaultdict(list)
            for y,xs in by_y.items():rows[tuple(sorted(xs))].append(y)
            for xs,ys in rows.items():
                for k in range(0,len(xs),12):
                    ops.append((op,"  ".join(map(num,xs[k:k+12])),"  ".join(map(num,sorted(ys)))))
        for pt,axis,diam,depth in p.edge:
            ops.append((f"Pilot D{num(diam)} x {num(depth)} deep","Entry XYZ   "+", ".join(map(num,pt)),"Axis   "+str(axis)))
        for k in range(0,len(ops),22):
            frame(p.name+"   /   coordinate schedule",id+"-S"+str(k//22+1))
            txt(38,ph-118,"Use local part coordinates in mm. Each X combines with each Y on the same row.",13,True)
            txt(38,ph-144,"Circles locate by centre. Windows locate by lower left. Blind drill directions point into the workpiece.",11)
            txt(38,ph-166,"Refer to the preceding detail sheet for tapping, countersinks, orientation, material and finish.",11)
            for x,s in [(38,"Operation"),(347,"X positions or drill entry"),(826,"Y positions or drill direction")]:txt(x,ph-207,s,12,True)
            for j,(a,b,e) in enumerate(ops[k:k+22]):
                y=ph-236-j*22
                c.setStrokeColorRGB(.84,.86,.86);c.line(38,y-6,pw-38,y-6)
                for x,s in [(38,a),(347,b),(826,e)]:txt(x,y,s,11)
            c.showPage()
    c.save()

def render(placed,parts,path):
    import vtk
    r=vtk.vtkRenderer(); r.SetBackground(1,1,1)
    palette={WOOD:(.66,.43,.28),AL:(.27,.30,.32),STEEL:(.17,.19,.21),PAD:(.11,.11,.11)}
    for id,shape in placed:
        mapper=vtk.vtkPolyDataMapper();mapper.SetInputData(shape.toVtkPolyData(.12))
        actor=vtk.vtkActor();actor.SetMapper(mapper)
        actor.GetProperty().SetColor(*palette[parts[id].mat]); r.AddActor(actor)
    win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(1100,790)
    win.AddRenderer(r);cam=r.GetActiveCamera();cam.SetPosition(780,-1050,670)
    cam.SetFocalPoint(185,215,55);cam.SetViewUp(0,0,1);cam.ParallelProjectionOn()
    r.ResetCamera();cam.Zoom(1.24);win.Render()
    grab=vtk.vtkWindowToImageFilter();grab.SetInput(win);grab.Update()
    writer=vtk.vtkPNGWriter();writer.SetFileName(str(path));writer.SetInputConnection(grab.GetOutputPort());writer.Write();win.Finalize()

def build(model):
    parts,placements=project(model)
    path=ROOT/model;cad=path/"DXF";cad.mkdir(parents=True,exist_ok=True)
    counts=Counter(i for i,_,_ in placements);solids={}
    with (path/"parts.csv").open("w",newline="",encoding="utf-8-sig") as f,(path/"features.csv").open("w",newline="",encoding="utf-8-sig") as g:
        bom=csv.writer(f);feat=csv.writer(g)
        bom.writerow(["Part","description","qty","material","stock X","stock Y","thickness","operations"])
        feat.writerow(["part","type","X","Y","Z","size / width","height","corner R","drill axis XYZ","pilot depth"])
        for id,p in parts.items():
            name=f"{model}-{id}";export_dxf(p,cad/(name+".dxf"))
            bom.writerow([name,p.name,counts[id],p.mat,*coords(p.outline)[2:],p.t," ".join(p.notes)])
            for role,sh in [("OUTER",p.outline)]+[("THRU",s) for s in p.cuts]:
                if sh[0]=="C":feat.writerow([name,role+" circle centre",*sh[1:3],0,2*sh[3]])
                else:feat.writerow([name,role+" rectangle lower left",*sh[1:3],0,*sh[3:]])
            for pt,axis,d,depth in p.edge:feat.writerow([name,"blind pilot",*pt,d,"","",str(axis),depth])
            solids[id]=solid(p)
            assert solids[id].isValid() and solids[id].Volume()>0
    assy=cq.Assembly(name=model); materials={AL:(.21,.25,.27),WOOD:(.57,.36,.21),STEEL:(.12,.14,.15),PAD:(.08,.08,.08)}
    placed=[]
    for n,(id,ax,pos) in enumerate(placements):
        obj=oriented(solids[id],ax,pos)
        for oldid,other in placed:
            if obj.BoundingBox().xmax<other.BoundingBox().xmin:continue
            a=obj.BoundingBox();b=other.BoundingBox()
            if any(min(getattr(a,k+"max"),getattr(b,k+"max"))-max(getattr(a,k+"min"),getattr(b,k+"min"))<1e-5 for k in 'xyz'):continue
            overlap=obj.intersect(other).Volume()
            assert overlap<.01,(model,id,oldid,overlap)
        placed.append((id,obj))
        assy.add(obj,name=f"{model}-{id}-{n:02}",color=cq.Color(*materials[parts[id].mat]))
    assy.export(str(path/f"{model}-P01.step"))
    render(placed,parts,path/"Assembly.png")
    render([(i,s) for i,s in placed if i in {"02","03","04","15"}],parts,path/"Frame.png")
    render([(i,s) for i,s in placed if i not in {"09","10","11","12"}],parts,path/"Load-tray.png")
    with (path/"placement.csv").open("w",newline="",encoding="utf-8-sig") as f:
        writer=csv.writer(f);writer.writerow(["part","local XY plane","origin X","origin Y","origin Z"])
        for id,ax,pt in placements:writer.writerow([id,ax,*pt])
    pdf(model,parts,placements,path/f"{model}-P01.pdf")
    return placed

if __name__=="__main__":
    for name in sys.argv[1:] or CONFIG:
        build(name);print(name,"built",flush=True)
