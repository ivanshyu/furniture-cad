"""Underside review, mm. Reference plane at cavity floor; X right, Y rear."""
from pathlib import Path
import cadquery as cq
import ezdxf
from PIL import Image,ImageDraw,ImageFont
from ezdxf.path import make_path
ROOT=Path(__file__).resolve().parent
# Build on the previous outer envelope only; remove the previous proposed mount system.
src=ROOT.parent/'ENVY_Restudy_D02'/'CAD'/'Upper.step'
s=cq.importers.importStep(str(src)).val()
def cyl(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,cq.Vector(x,y,z))
def box(x,y,z,w,d,h,r=0):
    b=cq.Workplane('XY').box(w,d,h,centered=False)
    if r:b=b.edges('|Z').fillet(r)
    return b.val().translate((x,y,z))
for x in (18,312):
    for y in (46,167,322):s=s.fuse(cyl(x,y,60,3.15,10))
# Patch the thin central strip to relocate three openings. Its original groove floor is Z92.
for y in (47,88,129):s=s.fuse(box(153,y,88,24,34,4,2.6))
s=s.clean().cut(box(13,12,54,304,305,34,3))
sockets=[(83,67),(247,67),(51,134),(279,134)]
for x,y in sockets:s=s.cut(cyl(x,y,87,25,4.5))
for y in (59,101,141):s=s.cut(box(154,y,84,22,34,12,2.5))
# Only image-visible dots; unspecified holes are graphical locations in the DXF.
candidates={'H1':(21,57),'H2':(315,58),'H3':(21,165),'H4':(104,167)}
frontdots=[(118,22),(210,22),(139,31),(189,30)]
# Explicit provisional small recesses so the hole locations remain visible in shaded CAD.
for x,y in [*candidates.values(),*frontdots]:s=s.cut(cyl(x,y,87,1.6,3))
s=s.clean();assert s.isValid() and len(s.Solids())==1
cq.exporters.export(s,str(ROOT/'Upper-D03.step'))
# 2D is an observed-feature map; view from below with front at top.
# CAD model axes remain X right, Y rear. DXF page flips Y for reading.
doc=ezdxf.new('R2010');doc.units=4;ms=doc.modelspace()
layers={'OUTLINE':7,'BORE_STEP':4,'SLOTS':3,'EDGE_TRACE':30,'SMALL_HOLE_REVIEW':1,'FRONT_DETAIL':6,'REAR_FACE_REVIEW':5,'LABEL_NO_CUT':8}
for n,c in layers.items():doc.layers.new(n,dxfattribs={'color':c})
curves=[];circles=[]
def line(points,lay,closed=False):
    ms.add_lwpolyline([(x,-y) for x,y in points],close=closed,dxfattribs={'layer':lay});curves.append((points,lay,closed))
def circle(x,y,r,lay):
    ms.add_circle((x,-y),r,dxfattribs={'layer':lay});circles.append((x,y,r,lay))
def outline(x,y,w,d,r,lay):
    import math
    pts=[]
    for a,b,start in [(x+w-r,y+r,-90),(x+w-r,y+d-r,0),(x+r,y+d-r,90),(x+r,y+r,180)]:
        for k in range(10):
            ang=math.radians(start+10*k);pts.append((a+r*math.cos(ang),b+r*math.sin(ang)))
    line(pts,lay,True)
outline(0,0,330,332,1.5,'OUTLINE');outline(13,12,304,305,3,'OUTLINE')
outline(11,197,307,112,3,'OUTLINE')
for x,y in sockets:
    circle(x,y,21.5,'OUTLINE');circle(x,y,25,'BORE_STEP')
for y in (59,101,141):outline(154,y,22,34,2.5,'SLOTS')
for pts in [[(104,54),(225,54)],[(71,116),(146,116)],[(186,82),(186,117),(263,117)]]:line(pts,'EDGE_TRACE')
for k,(x,y) in candidates.items():
    circle(x,y,1.6,'SMALL_HOLE_REVIEW')
    ms.add_text(k,dxfattribs={'height':4,'layer':'LABEL_NO_CUT'}).set_placement((x+3,-y+2))
for x,y in frontdots:circle(x,y,1.6,'FRONT_DETAIL')
for x in (63,105,225,267):circle(x,35,2,'FRONT_DETAIL')
# Rear dots appear on the rear crosspiece; drawing-plane projection only.
for x in (35,294):circle(x,316,2,'REAR_FACE_REVIEW')
ms.add_text('UNDERSIDE / FRONT AT TOP / REVIEW ONLY / mm',dxfattribs={'height':5,'layer':'LABEL_NO_CUT'}).set_placement((0,8))
doc.saveas(ROOT/'Upper-underside-D03.dxf')
assert not ezdxf.readfile(ROOT/'Upper-underside-D03.dxf').audit().errors
reloaded=cq.importers.importStep(str(ROOT/'Upper-D03.step')).val();assert reloaded.isValid() and len(reloaded.Solids())==1
im=Image.new('RGB',(1640,1060),'#faf9f5');d=ImageDraw.Draw(im)
def font(sz,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('msjhbd.ttc' if b else 'msjh.ttc'),sz)
def txt(x,y,st,size=21,b=False,fill='#203839'):d.text((x,y),st,font=font(size,b),fill=fill)
txt(45,20,'ENVY   /   上木件 D03',22,True,'#925332')
txt(44,55,'翻面後的開孔與固定候選位置',43,True)
txt(46,121,'依工廠影片 05:23–05:25 重建　｜　從機箱內側看木件；旋鈕在圖上方。',22)
d.line((44,169,1590,169),fill='#a5b1ac',width=2)
scale=2.25
def px(pt):return (round(90+pt[0]*scale),round(238+pt[1]*scale))
colors={'OUTLINE':'#654e38','BORE_STEP':'#167f80','SLOTS':'#32736f','EDGE_TRACE':'#a26a28','SMALL_HOLE_REVIEW':'#ad322c','FRONT_DETAIL':'#796787','REAR_FACE_REVIEW':'#4868a0'}
d.rounded_rectangle((px((0,0)),px((330,332))),radius=5,fill='#e8ceab')
d.rounded_rectangle((px((13,12)),px((317,317))),radius=7,fill='#f3e3c9')
d.rounded_rectangle((px((11,197)),px((318,309))),radius=7,fill='#faf9f5')
for pts,lay,closed in curves:
    points=[px(p) for p in pts];d.line(points+([points[0]] if closed else []),fill=colors[lay],width=3)
    if lay=='SLOTS':d.polygon(points,fill='#faf9f5',outline=colors[lay])
for x,y,r,lay in circles:
    u,v=px((x,y));rr=r*scale
    d.ellipse((u-rr,v-rr,u+rr,v+rr),fill=('#faf9f5' if lay=='OUTLINE' else colors[lay] if r<3 else None),outline=colors[lay],width=3)
for k,(x,y) in candidates.items():
    u,v=px((x,y));d.ellipse((u-12,v-12,u+12,v+12),outline='#ad322c',width=2);txt(u+(16 if x<200 else -52),v+4,k,18,True,'#ad322c')
txt(89,188,'前方  /  音量旋鈕',23,True);txt(89,995,'後方  /  變壓器罩窗',21,True)
for y,title,body in [
(216,'管孔背面有第二圈台階',['四個管孔以同心雙圓表示。D03 暫取通孔 Ø43、','背面座 Ø50；台階深度為建模假設。']),
(383,'中央三窗與台階邊線',['三個長窗依翻面畫面重定位。棕線為可辨的','加工分界，實際槽寬、深度與右後遮擋段待量。']),
(550,'H1–H4　內面可見的小孔',['紅圈為影格可定位、可能與固定有關的小孔。','H1 / H2 靠兩側，H3 / H4 在後排管孔後方。','影格沒有拍到螺絲穿過金屬的位置。']),
(756,'前端小孔與後橫檔',['紫點位於前端，其中四點與上表面小孔對位。','後橫檔有兩處深色點（藍），所在面及孔軸待核。','右後區有手遮住，保留空白。'])]:
    txt(906,y,title,28,True); 
    for j,st in enumerate(body):txt(906,y+56+j*39,st,22)
txt(906,957,'D03　外形核對用；紅圈不可作為正式鑽孔表。',22,True,'#9b392e')
im.save(ROOT/'上木框底視圖.png')
