"""Make the comparison from the actual STEP sections exported by build.py."""
from pathlib import Path
from html import escape
from collections import Counter
from PIL import Image, ImageDraw,ImageFont
import ezdxf
from ezdxf.path import make_path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader
from zipfile import ZipFile,ZIP_DEFLATED
import cadquery as cq
P=Path(__file__).resolve().parent
def read_sections(file):
    paths=[]
    for e in ezdxf.readfile(P/'CAD'/file).modelspace():
        coords=list(make_path(e).flattening(.10))
        paths.append([(p.x,p.y) for p in coords])
    return paths
def pathdata(file):
    return ' '.join('M'+' L'.join(f'{x:.2f},{-y:.2f}' for x,y in segment) for segment in read_sections(file))
def section_svg(file,color,clip=''):
    return f'<path d="{pathdata(file)}" stroke="{color}" fill="none" stroke-width=".75" {clip}/>'
front=section_svg('Upper-front.dxf','#ff742b','mask="url(#dial)"')+section_svg('Lower-front.dxf','#02c9de','mask="url(#dial)"')
html='''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ENVY D02 正面輪廓疊合</title><style>
*{box-sizing:border-box}body{font:17px/1.6 "Microsoft JhengHei",sans-serif;color:#193536;background:#f9f9f7;max-width:1100px;padding:24px;margin:auto}h1{font-size:32px}svg{background:#fff;width:100%;border:1px solid #bcc6c6}
label{padding-right:22px;white-space:nowrap}input[type=range]{width:180px;vertical-align:middle}a{color:#136564}small{display:block;margin:10px 0}button{padding:5px 15px}</style><h1>ENVY 正面輪廓疊合 · D02</h1>
<p>把原廠橡木正面照與木件 CAD 前緣剖線疊在同一個寬度基準上。橙色是上木件，青色是下木件，白色虛線是旋鈕外徑。旋鈕遮住的木件輪廓預設隱藏。</p>
<label>原廠照片 <input type="range" min="0" max="100" value="90" oninput="document.getElementById('photo').style.opacity=this.value/100"></label>
<label><input type="checkbox" checked onchange="document.getElementById('edges').style.display=this.checked?'':'none'"> CAD 剖線</label>
<label><input type="checkbox" onchange="document.getElementById('maskdisc').setAttribute('fill',this.checked?'white':'black')"> 顯示被旋鈕遮住的推定線</label>
<svg viewBox="-9 -128 348 143" role="img" aria-label="原廠正面照片與重建前緣疊合"><defs><mask id="dial"><rect x="-10" y="-200" width="360" height="300" fill="white"/><circle id="maskdisc" cx="165" cy="-49.5" r="44.5" fill="black"/></mask></defs>
<image id="photo" href="https://feliksaudio.pl/wp-content/uploads/2022/01/oak_front.png" x="-60.90" y="-355.39" width="452.99" height="452.99" opacity=".9"/>
<g id="edges">'''+front+'''<circle cx="165" cy="-49.5" r="44.5" fill="none" stroke="white" stroke-width=".5" stroke-dasharray="2 1"/></g></svg>
<small>照片由原廠網站載入，需連網。對位採木體左右外緣與下緣；攝影存在俯角，頂面投影和被遮住的倒角不提供深度尺寸。</small>
<p><a href="https://feliksaudio.pl/wp-content/uploads/2022/01/oak_front.png">原廠照片</a>　·　<a href="https://www.youtube.com/watch?v=dxZDeJ8MKjk&amp;t=332">工廠木胚 05:32</a>　·　<a href="https://www.youtube.com/watch?v=FRe9BbD5uU0&amp;t=425">拆底蓋 07:05</a></p></html>'''
(P/'正面輪廓疊合.html').write_text(html,encoding='utf-8')
def f(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('msjhbd.ttc' if b else 'msjh.ttc'),n)
im=Image.new('RGB',(1900,1250),'#f9f9f7');d=ImageDraw.Draw(im)
def t(x,y,s,sz=23,b=False,col='#1d3439'):d.text((x,y),s,font=f(sz,b),fill=col)
t(50,25,'FELIKS AUDIO  /  ENVY     ·     D02',24,True,'#a4502c');t(50,74,'木件輪廓與定位尺寸',48,True)
t(52,149,'單位 mm　｜　平面座標從木體左前外角量起　｜　圖內為反推名義值，實機核對前暫緩下料。',23)
d.line((52,208,1845,208),fill='#bac4c0',width=2)
def line(xy,col='#6d8585',width=2):d.line(xy,fill=col,width=width)
def drawgeom(file,mp,col):
    for seg in read_sections(file):
        d.line([mp(x,y) for x,y in seg],fill=col,width=3)
def pos(ox,oy,scale):return lambda x,y:(ox+x*scale,oy-y*scale)
def dims(p):
    tl=p(0,332);tr=p(330,332);bl=p(0,0)
    x0,y0=tl;x1,_=tr;_,y1=bl
    for x in (x0,x1):line((x,y0-45,x,y0-7))
    line((x0,y0-28,x1,y0-28));t((x0+x1)/2-20,y0-61,'330',20)
    for y in (y0,y1):line((x0-38,y,x0-6,y))
    line((x0-24,y0,x0-24,y1));t(x0-70,(y0+y1)/2,'332',19)
for ox,label,file,z in [(145,'上木件','Upper-top.dxf',98),(1050,'下木框','Lower-recess.dxf',2)]:
    scale=1.85;mp=pos(ox,953,scale)
    t(ox,238,label+'　平面剖線  Z = '+str(z),30,True)
    drawgeom(file,mp,'#834e31');dims(mp)
    if ox==145:
        for v in [(83,67),(247,67),(51,134),(279,134)]:
            x,y=mp(*v);line((x-8,y,x+8,y));line((x,y-8,x,y+8))
        # The groove is lower than Z98. Project its openings from the Z90 slice.
        for seg in read_sections('Upper-channel.dxf'):
            if all(145<x<185 and 39<y<178 for x,y in seg):d.line([mp(x,y) for x,y in seg],fill='#427278',width=2)
        t(ox,987,'前孔 (83, 67)、(247, 67)　　後孔 (51, 134)、(279, 134)',20)
        t(ox,1031,'四孔 Ø43；後窗 307 × 112，左前角 (11, 197)。',21)
        t(ox,1075,'藍綠色投影線為槽內三個長窗；中央槽下沉約 8。',20)
    else:
        for y in (59,173,289):
            x,yy=mp(312,y);line((x+10,yy,x+62,yy));t(x+67,yy-13,str(y),19)
        t(ox,987,'沉孔中心 X = 18、312　　Y = 59、173、289',20)
        t(ox,1031,'檢修窗 282 × 300；左前角 (24, 16)。',21)
        t(ox,1075,'耳片讓位中心 Y = 94、254。沉孔深度另見固定剖面。',20)
t(52,1163,'木件分層 DXF 隨附；Z=0 位於下木框底面，Y 向後，X 向右。',21,True)
im.save(P/'04_Ordinates.png')
can=Canvas(str(P/'ENVY-D02-review.pdf'),pagesize=(1003.2,660))
for file in ['01_Exterior.png','02_Underside.png','03_Joints.png','04_Ordinates.png']:
    can.drawImage(ImageReader(str(P/file)),0,0,1003.2,660);can.showPage()
can.save()
assert len(PdfReader(P/'ENVY-D02-review.pdf').pages)==4
for file in ('Upper','Lower','ENVY-D02'):
    obj=cq.importers.importStep(str(P/'CAD'/(file+'.step'))).val()
    assert obj.isValid()
    print(file,len(obj.Solids()),tuple(round(getattr(obj.BoundingBox(),a+'len'),2) for a in 'xyz'))
