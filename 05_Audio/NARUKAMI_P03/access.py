"""Check straight driver envelopes at installation stage; export cosmetic ISO 4762 envelopes."""
from pathlib import Path
import csv,json,math
import FreeCAD as A, Part as P, Import
D=Path(__file__).resolve().parent;V=A.Vector
parts={f.stem:P.read(str(f)) for f in (D/'CAD/parts').glob('*.step')}
doc=A.newDocument('P03_Installed');objs=[]
def obj(n,s):
 o=doc.addObject('Part::Feature',n);o.Label=n;o.Shape=s;objs.append(o)
for k,s in sorted(parts.items()):obj(k,s)
joints=list(csv.DictReader((D/'joints.csv').open(encoding='utf-8-sig')))
def near(a,b):
 x=a.BoundBox;y=b.BoundBox
 return all(min(getattr(x,f+'Max'),getattr(y,f+'Max'))-max(getattr(x,f+'Min'),getattr(y,f+'Min'))>.02 for f in 'XYZ')
def level(k):
 if k.startswith(('A1','A2')):return 1
 if k.startswith(('F','P')):return 2
 if k in ('SL','SR'):return 3
 if k=='A30':return 4
 if k=='A40':return 5
 if k.startswith('G4'):return 6
 if k.startswith(('K','H')):return 7
 if k in ('D01','R01'):return 8
 if k in ('G01','G02','G03'):return 9
 if k in ('B01','B02','C01','W01'):return 10
 if k in ('T01','T02'):return 11
 return 12
bad=[];done=[]
for ii,j in enumerate(joints):
 name=j['joint'];ss=j['clearance_parts_in_order'].split('+');B=j['tapped_part']
 m=int(j['M']);cb=float(j['counterbore_depth']);t=float(j['stack']);l=float(j['screw_L']);p=V(*[float(j[k]) for k in 'xyz']);u=V(*[float(j['u'+k]) for k in 'xyz'])
 seat=p+u*cb;top=seat-u*m; rhead={3:2.75,4:3.5,5:4.25,6:5}[m];hexaf={3:2.5,4:3,5:4,6:5}[m]
 # 40 mm straight tool shank; driver handle / regrip requires physical confirmation.
 tool=P.makeCylinder(hexaf*.62,40,top,-u)
 ex={'J18':{'T01','T02'},'J19':{'B01','B02'}}.get(name)
 stage=max(level(k) for k in ss+[B])
 for k,s in parts.items():
  if (ex is not None and k not in ex) or (ex is None and level(k)>stage):continue
  if near(tool,s) and tool.common(s).Volume>.03:bad.append([name,ii+1,k])
 a=u.cross(V(0,0,1) if abs(u.z)<.9 else V(1,0,0));a.normalize();b=u.cross(a)
 corners=[top-u*.02+(a*math.cos(i*math.pi/3)+b*math.sin(i*math.pi/3))*(hexaf/math.sqrt(3)) for i in range(6)]
 socket=P.Face(P.makePolygon(corners+[corners[0]])).extrude(u*(m*.54))
 h=P.makeCylinder(rhead,m,top,u).cut(socket)
 sh=h.fuse(P.makeCylinder(m/2,t-cb,seat,u)).fuse(P.makeCylinder(({3:2.5,4:3.3,5:4.2,6:5}[m]-.08)/2,l-(t-cb),p+u*t,u))
 obj('Hdw_%s_%03d'%(name,ii+1),sh)
# Protected top-loading corridor for the biggest removable subassembly. Coordinates
# are conservative exterior envelopes; avoid counting intended bearing contact at end.
sweep=P.makeBox(352,352,370,V(-176,34,60.03))
obstructions=[k for k,s in parts.items() if level(k)<5 and near(sweep,s) and sweep.common(s).Volume>.03]
doc.recompute();Import.export(objs,str(D/'CAD/Narukami-P03-installed.step'))
r=P.read(str(D/'CAD/Narukami-P03-installed.step'));assert len(r.Solids)==len(parts)+len(joints)
out={'hardware':len(joints),'installed_solids':len(r.Solids),'installed_bbox':[round(n,2) for n in (r.BoundBox.XLength,r.BoundBox.YLength,r.BoundBox.ZLength)],'straight_tool_mm':40,'tool_conflicts':bad,'bare_tray_vertical_path_conflicts_before_cross_hardware':obstructions}
(D/'access.json').write_text(json.dumps(out,indent=2));print(out);assert not bad and not obstructions
