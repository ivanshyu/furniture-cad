"""Render views from the exported STEP solids. No hand-redrawn assembly silhouettes."""
from pathlib import Path
import FreeCAD as A,Part
import numpy as np
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent; V=A.Vector
models={f.stem:Part.read(str(f)) for f in (p/'CAD/parts').glob('*.step')}
def color(k):
    if k.startswith('W'):return (143,91,49)
    if k.startswith('A2'):return (196,122,56)
    if k.startswith('A1'):return (76,111,124)
    if k.startswith('A4'):return (143,160,155)
    if k.startswith('A3'):return (113,126,130)
    if k.startswith('F'):return (185,150,92)
    if k.startswith('K') or k.startswith('H'):return (180,146,88)
    if k.startswith('G'):return (78,86,88)
    return (96,105,108)
def render(file,include,mode):
    eye=V(-.45,-.83,.63 if mode!='base' else .86);eye.normalize();right=V(-eye.y,eye.x,0);right.normalize();up=eye.cross(right)
    lst=[]
    for k,s in models.items():
        if not include(k):continue
        pts,fs=s.tessellate(.4);delta=V()
        if mode=='base':
            delta=V(0,0,110 if k=='A40' else 54 if k=='A30' else -22 if k[0] in 'FP' else 0)
        if mode=='frame' and k=='T01':delta=V(0,0,65)
        proj=[(right.dot(q+delta),-up.dot(q+delta),eye.dot(q+delta)) for q in pts]
        lst.append((k,pts,proj,fs))
    xx=[pt for _,_,ps,_ in lst for pt in ps]; xmin=min(q[0] for q in xx);xmax=max(q[0] for q in xx);ymin=min(q[1] for q in xx);ymax=max(q[1] for q in xx)
    W,H=960,620;sc=min((W-40)/(xmax-xmin),(H-40)/(ymax-ymin));rgb=np.empty((H,W,3),np.uint8);rgb[:]=(244,243,238);depth=np.full((H,W),-1e9)
    for k,pts,proj,fs in lst:
        pp=[(W/2+sc*(x-(xmin+xmax)/2),H/2+sc*(y-(ymin+ymax)/2),z) for x,y,z in proj]
        col=color(k)
        for a,b,c in fs:
            n=(pts[b]-pts[a]).cross(pts[c]-pts[a]); l=n.Length
            if not l or n.dot(eye)<=0:continue
            (ax,ay,az),(bx,by,bz),(cx,cy,cz)=[pp[i] for i in (a,b,c)]
            x0=max(0,int(min(ax,bx,cx)));x1=min(W,int(max(ax,bx,cx))+1);y0=max(0,int(min(ay,by,cy)));y1=min(H,int(max(ay,by,cy))+1)
            det=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
            if abs(det)<1e-7 or x0>=x1 or y0>=y1:continue
            y,x=np.ogrid[y0:y1,x0:x1];dx=x+.5-ax;dy=y+.5-ay
            u=(dx*(cy-ay)-dy*(cx-ax))/det;v=((bx-ax)*dy-(by-ay)*dx)/det;z=az+u*(bz-az)+v*(cz-az);buf=depth[y0:y1,x0:x1]
            mask=(u>=0)&(v>=0)&(u+v<=1)&(z>buf);sh=.76+.36*n.dot(V(-.35,-.48,.8))/l
            if k=='T01' and all(abs(pts[i].z-351.35)<.005 for i in (a,b,c)):sh*=.45
            rgb[y0:y1,x0:x1][mask]=[int(c*sh) for c in col];buf[mask]=z[mask]
    Image.fromarray(rgb).save(p/(file+'.png'))
render('01_case',lambda k:True,'case')
render('02_base',lambda k:k.startswith(('A','F','P')),'base')
render('03_frame',lambda k:not k.startswith(('W','G','B','C','T02','A40')),'frame')
