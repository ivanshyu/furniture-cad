"""FreeCAD 1.1 / mm. All joint IDs describe physical drill axes, not cosmetic screw symbols."""
import FreeCAD as A, Part as P, Import
from pathlib import Path
from math import pi,sin,cos,hypot,ceil
import csv,json,collections
D=Path(__file__).resolve().parent; CAD=D/'CAD'; R=D/'reference'/'R02_geometry';V=A.Vector
parts={};info={};js=[];doc=A.newDocument("Narukami_P03")
AL='6082-T6';SS='304';WOOD='黑柿薄片／穩定木背材'; RUB='耐熱防滑墊'
def put(k,s,material,op):
    parts[k]=s;info[k]=(material,op)
def box(x,y,z,w,d,h):return P.makeBox(w,d,h,V(x,y,z))
def cyl(p,v,r,h):return P.makeCylinder(r,h,V(*p),V(*v))
def read(f):return P.read(str(R/(f+'.step')))
def table(file,headers,rows):
    with (D/file).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(rows)
def translate(p,u,d):return tuple(a+d*b for a,b in zip(p,u))
def joint(code,stack,B,p,u,m,L,cb=0):
    # Numerically check both bearing stack and parent metal before cutting.
    pilot={3:2.5,4:3.3,5:4.2,6:5.0}[m];clear={3:3.4,4:4.5,5:5.5,6:6.6}[m]
    t=sum(h for a,h in stack);e=L-(t-cb); deep=e+1.8
    assert e>=m and e<=3*m,(code,e)
    off=0
    for a,h in stack:
        for z in ((cb+.15 if off==0 and cb else .15),h/2,h-.15):
            assert parts[a].isInside(V(*translate(p,u,off+z)),.001,False),(code,a,'clear',p,z)
        off+=h
    for z in (.12,e,deep):
        assert parts[B].isInside(V(*translate(p,u,t+z)),.001,False),(code,B,'tap',p,z)
    for a,h in stack:parts[a]=parts[a].cut(cyl(translate(p,u,-.1),u,clear/2,t+.2))
    cbd={3:6.4,4:8.0,5:9.6,6:11.5}[m]
    if cb:parts[stack[0][0]]=parts[stack[0][0]].cut(cyl(translate(p,u,-.01),u,cbd/2,cb+.01))
    parts[B]=parts[B].cut(cyl(translate(p,u,t-.02),u,pilot/2,deep+.02))
    js.append([code,'+'.join(a for a,h in stack),B,*p,*u,m,L,round(t,2),cb,cbd if cb else 0,round(e,2),round(deep,2)])
def makeface(pts):return P.Face(P.makePolygon([V(*p) for p in pts+[pts[0]]]))
for tag,sg in [('L',-1),('R',1)]:
    put('A1'+tag,box(-230 if sg<0 else 202,8,20,28,397,30),AL,'鋸切實心扁條、六面定位鑽攻')
for i,y in enumerate((55,205,365)):put('A2'+str(i+1),box(-202,y-15,20,404,30,30),AL,'30方實心橫梁端銑、端面攻牙')
put('A30',box(-229.5,12,50,459,392,10),AL,'基板 CNC；四周保留裝配間隙')
put('A40',box(-176,34,60,352,352,6),AL,'可換配重／變壓器托盤；底面沉頭')
for x in (-100,100):
    for y in (113,285):
        for dx in (-28,28):
            for dy in (-25,25):
                p=(x+dx,y+dy,60);parts['A40']=parts['A40'].cut(cyl(p,(0,0,1),2.75,6)).cut(P.makeCone(5.6,2.75,2.85,V(*p),V(0,0,1)))
for si,(tag,sg) in enumerate([('L',-1),('R',1)]):
    rail='A1'+tag
    for i,y in enumerate((55,205,365)):
        for j,off in enumerate((-7.5,7.5)):joint('J01',[(rail,28)],'A2'+str(i+1),(sg*230,y+off,38),(-sg,0,0),6,35,7)
    for y in (128,278):joint('J02',[('A30',10)],rail,(sg*216,y,60),(0,0,-1),5,20,0)
    for y in (55,365):
        n=tag+str(y);p=(sg*216,y,2)
        put('F'+n,cyl(p,(0,0,1),21,18),AL,'車削腳座；底部螺絲頭沉入')
        put('P'+n,cyl((p[0],y,0),(0,0,1),21,2).cut(cyl((p[0],y,0),(0,0,1),6,2)),RUB,'沖切環形墊並黏接；中央保留工具孔')
        joint('J03',[('F'+n,18)],rail,p,(0,0,1),6,25,7)
    for i,y in enumerate((55,205,365)):
        joint('J04',[('A40',6),('A30',10)],'A2'+str(i+1),(sg*150,y,66),(0,0,-1),6,30,0)
fsol=sorted(read('Flow_frames').Solids,key=lambda s:s.CenterOfMass.x)
wood=read('Woodwork').Solids
for i,(tag,sg) in enumerate([('L',-1),('R',1)]):
    frame='S'+tag;rail='A1'+tag;put(frame,fsol[i],AL,'CNC雙面；花紋非承重；內側盲攻')
    for y in (100,235,345):joint('J05',[(rail,28)],frame,(sg*202,y,34),(sg,0,0),5,35,2)
    for n,s in enumerate(sorted([s for s in wood if sg*s.CenterOfMass.x>200],key=lambda s:s.CenterOfMass.z)):
        put('W'+tag+str(n+1),s,WOOD,'側飾薄片；耐熱柔性膠膜貼於可卸金屬側框，外廓修齊')
put('T01',read('Waterscape_top'),AL,'雙面CNC；保留水紋；底面另鑽盲孔')
put('R01',read('Rear_shelf'),AL,'鋁板切槽、去毛刺')
put('D01',box(-229.5,128,173,459,172,4),AL,'管座平台；先作冷機空白板，選定管座另開孔')
# Flat grilles reserve a solid fixing margin. One-piece lower panel + its developed blank.
def mesh(name,w,h,t,nx,ny,axis,origin,margin=13):
    # XY blank: parallel skew slots clipped to individual cells.
    s=box(-w/2,0,0,w,h,t);cut=[]
    for ix in range(nx):
        dx=(w-2*margin)/nx;dx0=-w/2+margin+(ix+.5)*dx
        for iy in range(ny):
            dy=(h-14)/ny;yy=7+(iy+.5)*dy
            a=dx*.41;b=min(dy*.21,2.0)*(-1)**ix;r=min(dy*.22,1.35)
            v=V(2*a,2*b,0);v.normalize();n=V(-v.y,v.x,0)*r
            l=V(dx0-a,yy-b,-.1);q=V(dx0+a,yy+b,-.1)
            wire=P.Wire([P.makeLine(l+n,q+n),P.Arc(q+n,q+v*r,q-n).toShape(),P.makeLine(q-n,l-n),P.Arc(l-n,l-v*r,l+n).toShape()])
            cut.append(P.Face(wire).extrude(V(0,0,t+.2)))
    s=s.cut(P.makeCompound(cut))
    if axis=='front':s.rotate(V(),V(1,0,0),90)
    if axis=='side':
        s.rotate(V(),V(1,0,0),90);s.rotate(V(),V(0,0,1),90)
    s.translate(V(*origin));put(name,s,SS,'1.2 mm 304 雷切真孔；雙面去毛刺')
mesh('G01',456,166,1.2,12,25,'front',(0,112,177))
mesh('G03',456,88,1.2,12,14,'front',(0,313,254))
for tag,sg in [('L',-1),('R',1)]:
    mesh('G4'+tag,165,145,1.2,6,20,'side',(-230 if sg<0 else 228.8,193,180))
# Continuous single roll-formed shell with tangent straight lands, neutral radius R53.4.
t=1.2;rad=54;rn=53.4;arc=pi*rn/2;lead=14;tail=47;length=lead+arc+tail
def v(y,z):return V(-228,y,z)
def arcq(r,rev=False):
    a,b,c=[v(63-r*cos(i*pi/4),116+r*sin(i*pi/4)) for i in range(3)]
    return P.Arc(c,b,a).toShape() if rev else P.Arc(a,b,c).toShape()
def line(a,b):return P.makeLine(v(*a),v(*b))
outer=P.Wire([line((9,102),(9,116)),arcq(54),line((63,170),(110,170)),line((110,170),(110,168.8)),line((110,168.8),(63,168.8)),arcq(52.8,True),line((10.2,116),(10.2,102)),line((10.2,102),(9,102))])
shell=P.Face(outer).extrude(V(456,0,0));flat=box(-228,0,0,456,length,t)
cuts=[];flats=[]
for i in range(20):
    for j in range(22):
        x=-209+i*22; ss=lead+3+j*(arc+tail-18)/21
        dy=(-1)**i*1.2; ext=8.8; r=1.1
        # Rounded slot cutter in X / tangent plane; approximate change in normal over one narrow slot.
        def capsule():
            a=V(x-ext,-dy,-2);b=V(x+ext,dy,-2);u=b-a;u.normalize();n=V(-u.y,u.x,0)*r
            return P.Face(P.Wire([P.makeLine(a+n,b+n),P.Arc(b+n,b+u*r,b-n).toShape(),P.makeLine(b-n,a-n),P.Arc(a-n,a-u*r,a+n).toShape()])).extrude(V(0,0,4))
        sh=capsule();f=sh.copy();f.translate(V(0,ss,0));flats.append(f)
        a=min(pi/2,(ss-lead)/rn);yy=63-rn*cos(a)+max(0,ss-lead-arc);zz=116+rn*sin(a)
        sh.rotate(V(),V(1,0,0),90-a*180/pi);sh.translate(V(0,yy,zz));cuts.append(sh)
put('G02',shell.cut(P.makeCompound(cuts)),SS,'單片雷切後整段滾彎，不焊793根格條')
flat=flat.cut(P.makeCompound(flats))
# Rectangular rails mounted between the two side frames; screws from exterior into beam ends.
for k,y,z,d,h in [('H01',10.2,103,18,13),('H02',92,154.8,18,14)]:
    put(k,box(-230,y,z,460,d,h),AL,'實心面罩座條')
    for tag,sg in [('L',-1),('R',1)]:
        joint('J06',[('S'+tag,13.75)],k,(sg*243.75,y+d/2,z+h/2),(-sg,0,0),4,20,4.2)
for x in (-195,-65,65,195):
    joint('J07',[('G02',1.2)],'H01',(x,9,109),(0,1,0),4,10)
    joint('J08',[('G02',1.2)],'H02',(x,102,170),(0,0,-1),4,10)
    for ss in (7,length-8):flat=flat.cut(cyl((x,ss,-.1),(0,0,1),2.25,2))
# Flat versus formed datum: s=0 at z102; hole z109 at s7.
# four front / rear grille posts, six independent flat-bearing ledgers
for tag,sg in [('L',-1),('R',1)]:
    frame='S'+tag
    for name,y,z,h in [('K1',112,177,166),('K2',296.8,254,88)]:
        k=name+tag
        put(k,box(-230 if sg<0 else 214,y,z,16,15,h),AL,'格柵端壓條；側向裝於實心側框')
        for cz in ([182,334] if name=='K1' else [267,330]):
            joint('J09',[(k,16)],frame,(sg*214,y+7.5,cz),(sg,0,0),4,25)
        g='G01' if name=='K1' else 'G03';direction=1 if name=='K1' else -1
        for cz in ([197,312] if name=='K1' else [271,322]):
            joint('J10',[(g,1.2)],k,(sg*223,110.8 if direction==1 else 313,cz),(0,direction,0),4,10)
    for prefix,panel,y,d,z,th,yholes in [('K3','T01',133,159,327.5,9,(157,269)),('K4','D01',138,150,157,4,(162,262)),('K5','R01',324,72,234,3,(346,371))]:
        k=prefix+tag;put(k,box(-230 if sg<0 else 210,y,z,20,d,16),AL,'支承台條，向側框盲攻牙；托面不可上漆')
        for cy in (y+11,y+d-11):
            # Avoid the triangular side window and align to solid parent.
            joint('J11',[(k,20)],frame,(sg*210,cy,z+7),(sg,0,0),4,28)
        for cy in yholes:
            joint('J12',[(panel,th)],k,(sg*222,cy,z+16+th),(0,0,-1),4,{9:12,4:12,3:10}[th],4.4 if th==9 else 0)
    parts['G4'+tag]=parts['G4'+tag].cut(box(-240 if sg<0 else 210,109,176,30,18.5,167))
    for cy,cz in [(134,183),(265,184),(134,321),(265,321)]:
        joint('J13',[('G4'+tag,1.2)],frame,(sg*228.8,cy,cz),(sg,0,0),3,8)
# Blank rear panel, front veneer over metal. No component penetration below floor at z50.
put('B01',box(-229.5,405,20,459,4,230),AL,'後蓋冷機空白；I/O開口依所選端子核准後另加工')
put('C01',box(-229.5,3,20,459,5,96),AL,'前承板；冷機可用實心塞或無孔板')
put('W01',box(-229.5,0,20,459,3,96),WOOD,'貼合前承板；上膠前預鑽維修孔')
for tag,sg in [('L',-1),('R',1)]:
    rail='A1'+tag
    for z in (28,43):
        joint('J14',[('C01',5)],rail,(sg*216,3,z),(0,1,0),4,14)
        parts['W01']=parts['W01'].cut(cyl((sg*216,-.1,z),(0,1,0),4.2,3.2))
    joint('J15',[('B01',4)],rail,(sg*216,409,35),(0,-1,0),4,14)
    # Rear panel upper corners secure into independent end cleats.
    k='K6'+tag;put(k,box(-230 if sg<0 else 214,391,190,16,14,24),AL,'後面板固定塊')
    joint('J16',[(k,16)],'S'+tag,(sg*214,397,201),(sg,0,0),4,25)
    joint('J17',[('B01',4)],k,(sg*221,409,206),(0,-1,0),4,12)
# Move control row above the structural shelf; no holes or component hardware carry weight.
front_ports=[(-192,80,6),(-192,101,2.5),(-145,80,6),(-112,80,6),(-80,80,6),(4,82,9),(61,80,6),(143,83,11),(180,83,5)]
for x,z,r in front_ports:
    for n in ('W01','C01'):parts[n]=parts[n].cut(cyl((x,-1,z),(0,1,0),r,11))
# Interchangeable I/O plate. Supply closed; final connector cut-outs are component-specific.
parts['B01']=parts['B01'].cut(box(-165,404,91,330,6,64))
put('B02',box(-180,397,81,360,8,84),AL,'可換背板坯；實機端子另開孔')
for x in (-174,174):
    for z in (87,159):joint('J19',[('B01',4)],'B02',(x,409,z),(0,-1,0),3,8)
for x in (-195,-65,65,195):
    for n in ('W01','C01'):parts[n]=parts[n].cut(cyl((x,-.1,109),(0,1,0),5,8.2))
# Tube-guard keeper replaces loose individual bars; held from underside of removable lid.
mesh('T02',365,104,1.2,24,19,'flat',(0,160,342.3),8)
for x in (-178,178):
    for y in (168,256):joint('J18',[('T02',1.2)],'T01',(x,y,342.3),(0,0,1),3,6)
# Final-export and B-rep checks. Thread roots modelled as pilot cylinders;
# optical/accessory electronics are intentionally absent from load path.
def flatdxf(s,plane,height,path):
    axis={'XY':V(0,0,1),'XZ':V(0,1,0),'YZ':V(1,0,0)}[plane]
    ws=s.slice(axis,height);assert ws,path
    fields=[]
    def emit(*a):fields.extend(str(i) for i in a)
    emit(0,'SECTION',2,'HEADER',9,'$ACADVER',1,'AC1015',9,'$INSUNITS',70,4,0,'ENDSEC',0,'SECTION',2,'ENTITIES')
    for w in ws:
        assert w.isClosed(),path
        pts=w.discretize(Deflection=.025)
        emit(0,'LWPOLYLINE',100,'AcDbEntity',8,'CUT_MM',100,'AcDbPolyline',90,len(pts)-1,70,1)
        for v in pts[:-1]:
            a,b=(v.x,v.y) if plane=='XY' else ((v.x,v.z) if plane=='XZ' else (v.y,v.z))
            emit(10,round(a,5),20,round(b,5))
    emit(0,'ENDSEC',0,'EOF');path.write_text('\n'.join(fields)+'\n')
flatdxf(flat,'XY',.6,D/'flat/G02-developed.dxf')
for k,plane,height in [('G01','XZ',111.4),('G03','XZ',312.4),('G4L','YZ',-229.4),('G4R','YZ',229.4),('T02','XY',342.9)]:
    flatdxf(parts[k],plane,height,D/('flat/'+k+'.dxf'))
labels=['joint','clearance_parts_in_order','tapped_part','x','y','z','ux','uy','uz','M','screw_L','stack','counterbore_depth','counterbore_d','usable_engagement','pilot_cyl_depth']
table('joints.csv',labels,js)
items=[];masses=[]; named={}
for k,s in parts.items():
    assert s.isValid() and len(s.Solids)==1,k
    s=s.Solids[0];parts[k]=s
    ob=doc.addObject('Part::Feature',k);ob.Label=k;ob.Shape=s;named[k]=ob
    Import.export([ob],str(CAD/'parts'/(k+'.step')))
    r=P.read(str(CAD/'parts'/(k+'.step')));assert r.isValid() and len(r.Solids)==1,k
    b=s.BoundBox;mat,op=info[k];kg=s.Volume*{AL:2.71e-6,SS:7.93e-6,WOOD:.75e-6,RUB:1.2e-6}[mat]
    masses.append((kg,s.CenterOfMass));items.append([k,1,mat,*[round(v,2) for v in (b.XLength,b.YLength,b.ZLength)],round(kg,3),op,'CAD/parts/'+k+'.step'])
table('parts.csv',['ID','qty','material','X_stock_min','Y_stock_min','Z_stock_min','est_kg','process','file'],items)
table('fasteners.csv',['joint','spec','installed','purchase_incl_spares'],[[c,'ISO 4762 8.8 M%s×%s'%(m,l),n,n+max(1,ceil(n*.1))] for (c,m,l),n in sorted(collections.Counter((j[0],j[9],j[10]) for j in js).items())])
doc.recompute();Import.export(list(named.values()),str(CAD/'Narukami-P03.step'))
p=P.read(str(CAD/'Narukami-P03.step'));assert len(p.Solids)==len(parts)
# Broad/narrow check for overlap and for screw head clearance in final installed state.
def candidates(a,others):
    for k,s in others:
        b=a.BoundBox;c=s.BoundBox
        if all(min(getattr(b,f+'Max'),getattr(c,f+'Max'))-max(getattr(b,f+'Min'),getattr(c,f+'Min'))>.015 for f in 'XYZ'):yield k,s
conflicts=[]
for i,(k,s) in enumerate(parts.items()):
    for q,b in candidates(s,list(parts.items())[i+1:]):
        v=s.common(b).Volume
        if v>.03:conflicts.append((k,q,round(v,2)))
heads=[]
for j in js:
    code,stack,B,*_=j;p0=tuple(j[3:6]);u=tuple(j[6:9]);m,l,t,cb=j[9:13];start=translate(p0,u,cb-m)
    head=cyl(start,u,{3:2.75,4:3.5,5:4.25,6:5}[m],m)
    for k,s in candidates(head,parts.items()):
        if head.common(s).Volume>.03:conflicts.append((code,str(p0),'head:'+k))
    shank=cyl(translate(p0,u,cb),u,m/2,l)
    for k,s in candidates(shank,parts.items()):
        if k not in stack.split('+')+[B] and shank.common(s).Volume>.03:conflicts.append((code,str(p0),'shank:'+k))
    fast=head.fuse(shank)
    for old,prev in candidates(fast,heads):
        if fast.common(prev).Volume>.03:conflicts.append((code,str(p0),'screw:'+old))
    heads.append((code+str(p0),fast))
total=sum(m for m,v in masses);cg=sum((v*m for m,v in masses),V())/total
result=dict(solids=len(parts),joints=len(js),body=[round(v,2) for v in (p.BoundBox.XLength,p.BoundBox.YLength,p.BoundBox.ZLength)],est_bare_kg=total,est_cg=[cg.x,cg.y,cg.z],collision_tolerance_mm3=.03,conflicts=conflicts,lower_grille_solids=len(parts['G02'].Solids),flat_developed_length=length)
(D/'verification.json').write_text(json.dumps(result,indent=2));print(result,flush=True)
assert not conflicts
