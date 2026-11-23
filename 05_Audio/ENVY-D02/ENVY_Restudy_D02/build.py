"""ENVY D02 reconstruction. mm; X right, Y rear, Z up. Z=0 underside of wood."""
from pathlib import Path
import math
import cadquery as cq
from cadquery import Vector
import vtk
from PIL import Image,ImageDraw,ImageFont
import ezdxf
ROOT=Path(__file__).resolve().parent
CAD=ROOT/'CAD'
W,D=330,332
ROWS=(59,173,289)
TABS=(94,254)
UPFIX=(46,167,322)
SOCKETS=((83,67),(247,67),(51,134),(279,134))
C={'wood':(.72,.48,.28),'metal':(.19,.21,.23),'black':(.105,.115,.125),'screw':(.32,.34,.36),'rim':(.49,.50,.51),'silver':(.69,.70,.69)}
parts=[]
def box(x,y,z,w,d,h,r=0):
    b=cq.Workplane('XY').box(w,d,h,centered=False)
    if r:b=b.edges('|Z').fillet(r)
    return b.val().translate((x,y,z))
def drill(x,y,z,r,l,axis=(0,0,1)):
    return cq.Solid.makeCylinder(r,l,Vector(x,y,z),Vector(*axis))
def profile(points,front,back):
    return cq.Workplane('XZ').polyline(points).close().extrude(back-front).val().translate((0,back,0))
def entry(name,shape,material,group):
    assert shape.isValid() and shape.Volume()>0,name
    parts.append((name,shape,material,group))
def pocket(x,y,z,w,d,h,r):
    return box(x,y,z,w,d,h,r)
def valley(z,top):
    edge=[(135,z),(150,z+(-8 if top else 8)),(180,z+(-8 if top else 8)),(195,z)]
    return edge+[(195,z+(8 if top else -8)),(135,z+(8 if top else -8))]
def section_cut(shape,y0):
    return shape.cut(box(-20,-20,-25,380,y0+20,230))
def smooth_notch(a):
    # Soft transition into each front bay, located against the front elevation.
    return [(x+a,z) for x,z in [(0,39),(2,38.8),(4,38),(19,26),(21,25),(23,24.8),(70,24.8),(72,25),(74,26),(89,38),(91,38.8),(93,39)]]
def build():
    def blank(z,h):
        return cq.Workplane('XY').box(W,D,h,centered=False).edges().fillet(1.5).val().translate((0,0,z))
    top=blank(60,40).cut(pocket(24,16,55,282,300,33,3))
    top=top.cut(pocket(11,197,53,307,112,56,3))
    top=top.cut(profile(valley(100,True),-1,198))
    for x,y in SOCKETS:top=top.cut(drill(x,y,52,21.5,55))
    for y in (47,88,129):top=top.cut(pocket(153,y,55,24,34,52,2.6))
    for x in (63,105,225,267):top=top.cut(drill(x,35,82,2,22))
    top=top.cut(pocket(135,25,87,60,9,16,3))
    low=blank(0,39).cut(pocket(24,16,-2,282,300,50,4))
    low=low.cut(profile(valley(0,False),-1,D+1))
    for a in (22,215):
        pts=smooth_notch(a)
        low=low.cut(profile(pts+[(pts[-1][0],42),(a,42)],-1,16.6))
    # Paired halves of the front hub relief are visible in the factory wood blank.
    bore=drill(165,-1,49.5,43,10,(0,1,0)).fuse(drill(165,9,49.5,38,11,(0,1,0)))
    top=top.cut(bore);low=low.cut(bore)
    # Rear interface: long sloping shoulders seen from the rear.
    rear=[(21,39),(26,38),(42,27),(46,26),(284,26),(288,27),(304,38),(309,39)]
    low=low.cut(profile(rear+[(309,43),(21,43)],315,D+1))
    top=top.cut(profile([(x,99-z) for x,z in rear]+[(309,56),(21,56)],315,D+1))
    backtrim=profile([(21,10),(309,10)]+list(reversed(rear)),331.15,332)
    uppertrim=profile([(21,89),(309,89)]+[(x,99-z) for x,z in reversed(rear)],331.15,332)
    top=top.cut(uppertrim);low=low.cut(backtrim)
    for i,trim in enumerate((backtrim,uppertrim)):
        for x in (28,109,207,302):
            trim=trim.cut(drill(x,330.9,19 if i==0 else 80,1.5,2,(0,1,0)))
        entry('R_recess_trim_'+str(i),trim,'black','A')
    for side in (0,1):
        x=312 if side else 18
        for y in ROWS:
            low=low.cut(drill(x,y,-1,2.25,42),drill(x,y,-1,6.5,5))
        for y in TABS:
            lo=304 if side else 14
            low=low.cut(pocket(lo,y-13,-1,12,26,11,2.5))
            low=low.cut(drill(309 if side else 21,y,9,1.65,14))
        for y in UPFIX:top=top.cut(drill(x,y,59,3.15,11))
    entry('W01_UPPER',top,'wood','U');entry('W02_LOWER',low,'wood','L')
    # Metal side cheeks with wood fixing ledge, relief in central reveal and genuine pilot bores.
    for side in (0,1):
        x=lambda v: W-v if side else v
        rail=box(300 if side else 26,17,11,4,298,77)
        lip=box(300 if side else 12,10,39,18,312,8)
        # upper screw through clearance ledge at different stations from lower screws
        # end ledges extend to support the aft upper bolt.
        lip=lip.fuse(box(300 if side else 12,10,47,18,318,13))
        for y in ROWS:lip=lip.cut(drill(x(18),y,38,1.65,11))
        for y in UPFIX:lip=lip.cut(drill(x(18),y,38,2.25,23),drill(x(18),y,38,4.1,19))
        rail=rail.fuse(lip)
        for z,h,offset in [(39,8,0),(47,5,3),(52,8,0)]:
            rail=rail.fuse(box((W-13 if side else offset),3,z,13-offset,D-6,h))
        for y in (48,290):
            for z in (43,56):
                rail=rail.cut(drill(x(-1),y,z,2.5,9,(-1 if side else 1,0,0)))
        for y in (40,293):
            rail=rail.fuse(box(26 if not side else 282,y-8,11,22,16,10))
            rail=rail.fuse(drill(x(39),y,0,7.5,12))
        entry('M_side_'+str(side),rail,'metal','M')
        for y in ROWS:
            # Chief visible screw heads: flush inside a wood counterbore, rise into metal rail.
            bolt=drill(x(18),y,1.1,3.7,2.9).fuse(drill(x(18),y,4,1.58,40))
            bolt=bolt.cut(box(x(18)-2,y-.45,1,4,.9,1),box(x(18)-.45,y-2,1,.9,4,1))
            entry('L_bolt_%s_%s'%(side,y),bolt,'black','LF')
        for y in TABS:
            a=290 if side else 15
            foot=pocket(a,y-10,7,25,20,3,2)
            ox=x(21);ix=x(35)
            foot=foot.cut(drill(ox,y,6,2.1,6),drill(ix,y,6,1.65,6))
            entry('L_ear_%s_%s'%(side,y),foot,'metal','LF')
            bolt=drill(ox,y,4.7,3.2,2.3).fuse(drill(ox,y,7,1.5,13))
            entry('L_ear_screw_%s_%s'%(side,y),bolt,'black','LF')
            screw=drill(ix,y,1.5,3,2.5).fuse(drill(ix,y,4,1.2,6))
            entry('cover_screw_%s_%s'%(side,y),screw,'black','B')
        for y in UPFIX:
            bolt=drill(x(18),y,54.7,3.6,2.3).fuse(drill(x(18),y,57,1.65,10))
            sleeve=drill(x(18),y,60,3.05,9).cut(drill(x(18),y,59,1.7,12))
            entry('U_bolt_%s_%s'%(side,y),bolt,'black','UF')
            entry('U_insert_%s_%s'%(side,y),sleeve,'rim','U')
    for y in (219,288):
        entry('M_beam_'+str(y),box(30,y,59,270,18,25),'metal','M')
    deck=box(30,17,84,270,298,4)
    for x,y in SOCKETS:deck=deck.cut(drill(x,y,83,19,7))
    for y in (47,88,129):deck=deck.cut(pocket(153,y,83,24,34,8,2.5))
    entry('M_deck',deck,'metal','M')
    # A separate service cover screws onto the four ears. The illustrated bottom view removes it.
    cover=box(25,17,4,280,298,3,3)
    for x in (35,295):
        for y in TABS:cover=cover.cut(drill(x,y,3,2.25,5))
    for x in range(55,280,13):
        for y in (60,140,220):cover=cover.cut(pocket(x,y,3,5,50,5,2))
    for x in (39,291):
        for y in (40,293):
            cover=cover.cut(drill(x,y,3,9,6))
            entry('foot_%s_%s'%(x,y),drill(x,y,-5,14,5),'black','M')
    entry('M_service_cover',cover,'black','B')
    hood=box(13,199,88,303,108,92,2.5).cut(box(15,201,86,299,104,92))
    entry('T_hood',hood,'metal','A')
    for i,(x,y) in enumerate(SOCKETS):
        ring=drill(x,y,100,24,2).cut(drill(x,y,99,19.5,5))
        entry('T_ring_'+str(i),ring,'black','A')
    for x in (63,105,225,267):entry('T_pin_'+str(x),drill(x,35,100,2.4,3),'silver','A')
    spine=box(150,0,92,30,197,.7)
    for y in (47,88,129):
        for off in (3,10,17,24):spine=spine.cut(pocket(155,y+off,91,20,2,3,.8))
    entry('T_centre_spine',spine,'black','A')
    # Front visible black reveal, central dial and left/right control wells.
    face=box(0,0,39,W,3,21,1)
    for a in (22,215):
        pts=smooth_notch(a)
        face=face.fuse(profile(pts+[(a+93,40),(a,40)],0,3))
    for x,r in ((51,10),(91,7),(240,9),(278,9)):
        face=face.cut(drill(x,-1,39.7,r,7,(0,1,0)))
    top_lip=face.intersect(box(-1,-1,52,W+2,5,8))
    edge_lip=face.cut(face.translate((0,0,2.5)),top_lip)
    inset=face.translate((0,3,0)).intersect(box(13,2,0,304,5,61))
    entry('F_face',inset,'black','A')
    entry('F_upper_lip',top_lip,'metal','A')
    entry('F_lower_lip',edge_lip,'metal','A')
    for x,r,depth in ((51,10,2.4),(91,7,2.4),(240,10.5,6),(278,10.5,6)):
        s=drill(x,-depth,39.7,r,depth,(0,1,0)).fuse(drill(x,0,39.7,min(r,8),3,(0,1,0)))
        if x==51:
            for u,v in ((-3,-3),(3,-3),(-3,3),(3,3)):s=s.cut(drill(x+u,-depth-1,39.7+v,1.25,8,(0,1,0)))
        if x==91:s=s.cut(drill(x,-depth-1,39.7,3.15,9,(0,1,0)))
        entry('F_control_'+str(x),s,'black','A')
    entry('F_dial_bezel',drill(165,-5,49.5,44.5,5,(0,1,0)),'black','A')
    entry('F_dial',drill(165,-18,49.5,31.8,13,(0,1,0)),'metal','A')
    for i in range(49):
        a=math.radians(-135+270*i/48)
        s=box(-.23,-5.12,38.3,.46,.12,1.8).rotate((0,0,0),(0,1,0),math.degrees(a)).translate((165,0,49.5))
        entry('F_index_'+str(i),s,'rim','A')
    # Shallow trim at rear fits opening profiles without modifying visible timber.
    plate=profile(rear+[(x,99-z) for x,z in reversed(rear)],329,331.5)
    for x,z,r in [(v,60,4.8) for v in (125,144,168,187,229,248)]+[(v,42,9) for v in (136,179,229,272)]:
        plate=plate.cut(drill(x,328,z,r,6,(0,1,0)))
    plate=plate.cut(box(42,328,29,49,6,29,2))
    entry('R_panel',plate,'metal','A')
    return top,low
def render(items,direction,up,size,woodgrain=True):
    import numpy as np
    from vtk.util.numpy_support import numpy_to_vtk
    ren=vtk.vtkRenderer();ren.SetBackground(0.978,0.978,0.968)
    cam=ren.GetActiveCamera();cam.SetPosition(*direction);cam.SetFocalPoint(0,0,0);cam.SetViewUp(*up);cam.ParallelProjectionOn()
    tex=None
    if woodgrain:
        y,x=np.mgrid[0:512,0:768]
        rng=np.random.default_rng(77)
        v=y*.35+2*np.sin(x/140+y/87)+.8*np.sin(x/60+y/23)+.6*np.sin(x/85)
        grain=5*np.sin(v)+3*np.sin(v*2.7)+1.8*np.sin(v*4.8)+rng.normal(0,1.8,x.shape)
        rgb=np.clip(np.array([195,143,92])+grain[:,:,None]*np.array([1.6,1.2,.8]),0,255).astype('uint8')
        data=vtk.vtkImageData();data.SetDimensions(768,512,1)
        data.GetPointData().SetScalars(numpy_to_vtk(rgb.reshape(-1,3),deep=1))
        tex=vtk.vtkTexture();tex.SetInputData(data);tex.InterpolateOn();tex.RepeatOn()
    for name,s,mat,group in items:
        poly=s.toVtkPolyData(.05)
        mapper=vtk.vtkPolyDataMapper();mapper.SetInputData(poly)
        actor=vtk.vtkActor();actor.SetMapper(mapper)
        prop=actor.GetProperty();prop.SetColor(*C[mat]);prop.SetAmbient(.38);prop.SetDiffuse(.68)
        if mat=='wood' and tex:
            uv=vtk.vtkFloatArray();uv.SetNumberOfComponents(2)
            for k in range(poly.GetNumberOfPoints()):
                a,b,c=poly.GetPoint(k);uv.InsertNextTuple2((a+.35*b)/210,(b+.82*c)/140)
            poly.GetPointData().SetTCoords(uv);actor.SetTexture(tex);prop.SetColor(1,1,1)
        else:prop.SetSpecular(.14);prop.SetSpecularPower(25)
        ren.AddActor(actor)
    win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(*size);win.AddRenderer(ren)
    ren.ResetCamera();win.Render()
    b=ren.ComputeVisiblePropBounds()
    # Fit the non-white raster tightly after render so parallel projections retain their aspect.
    grab=vtk.vtkWindowToImageFilter();grab.SetInput(win);grab.Update()
    from vtk.util.numpy_support import vtk_to_numpy
    arr=vtk_to_numpy(grab.GetOutput().GetPointData().GetScalars()).reshape(size[1],size[0],3)
    im=Image.fromarray(np.flipud(arr).copy());win.Finalize()
    mask=np.any(np.abs(np.array(im,dtype=float)-np.array(im.getpixel((0,0))))>12,axis=2)
    yy,xx=np.where(mask)
    return im.crop((max(0,xx.min()-4),max(0,yy.min()-4),min(size[0],xx.max()+5),min(size[1],yy.max()+5)))
BG='#f9f9f7';INK='#182d32';MUT='#476169';ACC='#9b512e'
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('msjhbd.ttc' if b else 'msjh.ttc'),n)
def text(d,xy,s,n=22,b=False,col=INK):d.text(xy,s,font=font(n,b),fill=col)
def plac(im,sub,area):
    x,y,w,h=area;sub=sub.copy();sub.thumbnail((w,h),Image.Resampling.LANCZOS)
    im.paste(sub,(int(x+(w-sub.width)/2),int(y+(h-sub.height)/2)))
def page(title,subtitle):
    im=Image.new('RGB',(1900,1250),BG);d=ImageDraw.Draw(im)
    text(d,(55,27),'FELIKS AUDIO  /  ENVY     ·     D02',24,True,ACC)
    text(d,(55,74),title,48,True);text(d,(57,150),subtitle,23,False,MUT)
    d.line((55,208,1845,208),fill='#b2bfb9',width=2)
    return im,d
def select(groups):return [p for p in parts if p[3] in groups]
def shift(items,dt):
    return [(n,s.translate(dt),m,g) for n,s,m,g in items]
def save_views():
    top=[p for p in parts if p[0]=='W01_UPPER'];lower=[p for p in parts if p[0]=='W02_LOWER']
    im,d=page('上下木件與正面輪廓','橡木版外形重建　｜　前方朝讀者　｜　示意採用空機箱，管座以黑色孔環表示')
    front=render(parts,(0,-1000,0),(0,0,1),(1500,920))
    assembled=render(parts,(680,-1120,475),(0,0,1),(1300,950))
    plac(im,assembled,(50,225,920,540));plac(im,front,(987,237,850,480))
    text(d,(60,746),'裝配外觀',33,True);text(d,(989,746),'正視投影',33,True)
    for items,area,label in [(top,(40,810,615,300),'上木件　後窗、四圓孔、中央斜槽'),(lower,(665,810,615,300),'下木框　前緣雙凹口、大檢修窗')]:
        plac(im,render(items,(410,-690,540),(0,0,1),(1024,820)),area)
        text(d,(area[0]+12,1130),label,24,True)
    text(d,(1340,862),'可見輪廓的比例',29,True)
    for j,s in enumerate(('木體寬　330 mm（定位基準）','上木厚約 40　／　下木厚約 39','金屬腰帶約 21　／　旋鈕外徑約 89','前管偏內、後管偏外；不排成方陣。')):
        text(d,(1340,922+j*52),s,22)
    im.save(ROOT/'01_Exterior.png')
    im,d=page('拆下底蓋後，六顆螺絲與四個黑耳片','依 Upscale Audio 07:05–07:07 底面畫面重建　｜　左圖為由底向上看；前面板在下')
    bottom=select({'L','LF','M'})
    under=render(bottom,(0,0,-1000),(0,1,0),(1250,1250))
    plac(im,under,(50,245,900,795))
    for label,anchor,end in [('A',(148,626),(66,581)),('B',(160,813),(62,759)),('C',(193,813),(276,765))]:
        d.line([anchor,end],fill='#b45932',width=3)
        x,y=end;d.ellipse((x-17,y-17,x+17,y+17),fill='#a64e2d');d.text((x,y),label,font=font(20,True),fill='white',anchor='mm')
    text(d,(65,1058),'底視圖　移除底蓋、保留金屬機架',28,True)
    text(d,(65,1120),'左右各三處圓形沉孔；四個較寬的內緣凹槽另容納耳片。',22)
    # Detail views crop real solids, preserving the notch and hardware as modelled.
    detail=[]
    for n,s,m,g in bottom:
        if n.startswith('M_beam') or n=='M_deck':continue
        if s.BoundingBox().xmin>50 or s.BoundingBox().ymin>122 or s.BoundingBox().ymax<40:continue
        piece=s.intersect(box(-1,39,-6,55,85,75))
        if piece.Volume()>1e-4:detail.append((n,piece,m,g))
    plac(im,render(detail,(240,-140,-370),(0,1,0),(950,880)),(967,230,830,435))
    text(d,(990,689),'左側局部　從檢修窗看向木框',29,True)
    for j,s in enumerate(('A　木面沉孔：每側 3 顆，自底面可見螺絲頭。','B　內緣方槽：每側 2 個，黑耳片外端另有一顆螺絲。','C　耳片內端向檢修窗凸出，可見一個小孔。','本版把底蓋接到這四個耳片；原片未拍到蓋板。')):
        text(d,(990,752+64*j),s,23)
    text(d,(990,1070),'頭部和位置可見。牙徑、咬合端及槽深是設計估值。',21,True,ACC)
    im.save(ROOT/'02_Underside.png')
    im,d=page('木件如何落位與鎖固','左側為分解關係；右側是 D02 的可拆式固定方案。螺紋終點與上件固定方式仍待實機核對。')
    exploded=(shift(select({'U'}),(0,0,90))+select({'M'})+
              shift(select({'L','LF'}),(0,0,-65))+shift(select({'B'}),(0,0,-120)))
    plac(im,render(exploded,(460,-750,405),(0,0,1),(1450,1600)),(45,228,920,870))
    text(d,(55,1110),'由上往下　上木件 → 金屬機架 → 下木框 → 金屬底蓋',22,True)
    # Transverse sections of actual joint stacks (enlarged independently).
    def joint(ypos,kind,title,lines):
        if kind=='L': keep={'L','LF','M'}
        elif kind=='U':keep={'U','UF','M'}
        else:keep={'L','LF','B','M'}
        z0,z1=({'L':(-1,51),'U':(33,85),'E':(-1,28)})[kind]
        sl=box(0,ypos-.35,z0,43,.7,z1-z0)
        group=[]
        for n,s,m,g in select(keep):
            bb=s.BoundingBox()
            if bb.xmin>43 or bb.ymin>ypos+.35 or bb.ymax<ypos-.35:continue
            a=s.intersect(sl)
            if a.Volume()>1e-4:group.append((n,a,m,g))
        sect=render(group,(0,-900,0),(0,0,1),(630,590),False)
        return sect
    for j,(y,kind,title,lines) in enumerate([
        (59,'L','A　下木框 → 金屬側梁',['螺絲從底面沉孔向上穿過木框。','D02 採 M4，咬入腰帶內的金屬凸緣。']),
        (94,'E','B　黑耳片與底蓋',['外端螺絲鎖在木框凹槽。內端設 M3 孔。','D02 底蓋以四點固定，主機重量經側梁落腳。']),
        (46,'U','C　上木件 → 金屬側梁',['先移除下框，從凸緣下方鎖入上木件。','D02 採 M4 黃銅嵌件，可拆裝且頂面無外露頭。'])]):
        yy=249+j*296;text(d,(984,yy),title,29,True)
        plac(im,joint(y,kind,title,lines),(985,yy+50,220,208))
        for k,s in enumerate(lines):text(d,(1225,yy+73+k*52),s,20)
        text(d,(1225,yy+178),'剖切位置　Y = '+str(y)+' mm',17,False,MUT)
    text(d,(985,1165),'橙色為木材；深灰為金屬；剖面中的牙以簡化圓柱表示。',20,False,MUT)
    im.save(ROOT/'03_Joints.png')
def save_cad(top,low):
    CAD.mkdir(exist_ok=True)
    assembly=cq.Assembly(name='ENVY_D02')
    for n,s,m,g in parts:assembly.add(s,name=n,color=cq.Color(*C[m]))
    assembly.export(str(CAD/'ENVY-D02.step'))
    for label,s in [('Upper',top),('Lower',low)]:
        cq.exporters.export(s,str(CAD/(label+'.step')))
    for label,s,plane,slice_at in [('Upper-top',top,'XY',98),('Upper-channel',top,'XY',90),('Upper-inside',top,'XY',65),('Lower-recess',low,'XY',2),('Lower-ears',low,'XY',8),('Lower-frame',low,'XY',20),('Upper-front',top,'XZ',2),('Lower-front',low,'XZ',2),('Upper-rear',top,'XZ',330),('Lower-rear',low,'XZ',330)]:
        shape=s if plane=='XY' else s.rotate((0,0,0),(1,0,0),-90)
        level=slice_at if plane=='XY' else -slice_at
        cut=cq.Workplane('XY').newObject([shape]).section(level)
        cq.exporters.export(cut,str(CAD/(label+'.dxf')))
        doc=ezdxf.readfile(CAD/(label+'.dxf'));assert doc.units==4 and not doc.audit().errors
    # Check designed fits and separations across all solids.
    clashes=[]
    for i,(n,s,_,g) in enumerate(parts):
        bb=s.BoundingBox()
        for nn,ss,_,gg in parts[:i]:
            ab=ss.BoundingBox()
            if any(min(getattr(bb,a+'max'),getattr(ab,a+'max'))-max(getattr(bb,a+'min'),getattr(ab,a+'min'))<1e-5 for a in 'xyz'):continue
            v=s.intersect(ss).Volume()
            if v>.02:clashes.append((n,nn,round(v,3)))
    print('CLASHES',clashes,flush=True)
    assert not clashes
if __name__=='__main__':
    top,low=build()
    save_cad(top,low)
    save_views()
