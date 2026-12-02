from pathlib import Path
import FreeCAD as A,Part,Import,csv
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent;old=p.parent/'NARUKAMI_P03'
src=(old/'illustrate.py').read_text()
s=src[src.index('def render('):src.index("render('01_case'")].replace("V(-.45,-.83,.63 if mode!='base' else .86)","V(-.07,-1,.14)").replace("W,H=960,620","W,H=1300,330")
V=A.Vector
import numpy as np
doc=A.newDocument();Import.insert(str(p/'CAD/Front_trim.step'),doc.Name)
models={o.Label:o.Shape for o in doc.Objects if o.TypeId=='Part::Feature' and not o.Shape.isNull()}
assert any('Paddle' in k for k in models),list(models)
for k in ('W01','C01'):models[k]=Part.read(str(old/'CAD/parts'/(k+'.step')))
def color(k):
 if k.startswith('W01'):return (127,82,49)
 if 'Wood' in k:return (160,107,62)
 if any(t in k for t in ('Index','Dot','Female','Sleeve')):return (42,44,45)
 if k.startswith('C01'):return (108,112,115)
 return (216,176,103)
exec(s);render('front-detail',lambda k:True,'p04')
im=Image.new('RGB',(1300,710),'#f4f3ee');im.paste(Image.open(p/'front-detail.png'),(0,36))
d=ImageDraw.Draw(im)
def ft(pt):return ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',pt)
d.text((28,10),'NARUKAMI   /   FRONT INTERFACE     •     P04',fill='#303d40',font=ft(22))
d.text((28,374),'LL2765   /   FOUR MOUNTING PATTERNS',font=ft(20),fill='#303d40')
def xy(x,y):return (650+x*2.53,650-(y-50)*2.3)
for i,x in enumerate((-151.5,-50.5,50.5,151.5)):
 a,b=xy(x-48.5,128.5);c,e=xy(x+48.5,63.5);d.rectangle((a,b,c,e),fill='#e0e7e4',outline='#718987',width=2)
 d.text((a+6,b+4),'TX 0'+str(i+1),font=ft(14),fill='#45605e')
for r in csv.DictReader((p/'hole_map.csv').open()):
 x,y=xy(float(r['X']),float(r['Y']))
 if r['group']=='P03_J04':
  if float(r['Y'])!=55:continue
  d.ellipse((x-6,y-6,x+6,y+6),outline='#536474',width=2)
 else:
  d.ellipse((x-10,y-10,x+10,y+10),outline='#ae783c',width=2);d.ellipse((x-4,y-4,x+4,y+4),fill='#263a3a')
d.text((30,666),'Front zone only  /  gold rings: underside countersinks  /  blue: front J04 chassis fasteners  /  not a drilling template',font=ft(17),fill='#536469')
im.save(p/'interface-review.png')
