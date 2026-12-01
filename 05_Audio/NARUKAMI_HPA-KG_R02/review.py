"""Generate section drawing from the re-imported top plate, not a design overlay."""
from pathlib import Path
import json
import FreeCAD as A,Part
from PIL import Image
p=Path(__file__).resolve().parent
s=Part.read(str(p/'CAD/Waterscape_top.step'))
wires=s.slice(A.Vector(0,0,1),352.0)
loops=[]
for w in wires:
    vs=w.discretize(Deflection=.09)
    pts=[(v.x,v.y) for v in vs]
    assert w.isClosed()
    if abs(pts[-1][0]-pts[0][0])+abs(pts[-1][1]-pts[0][1])<.001:pts.pop()
    loops.append(pts)
svgpath=' '.join('M '+' L '.join('%.3f %.3f'%(x,-y) for x,y in a)+' Z' for a in loops)
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 640">
<rect width="1060" height="640" fill="#f6f4ee"/>
<g font-family="Helvetica,Arial,sans-serif" fill="#242c30">
<text x="52" y="57" font-size="29" letter-spacing="2">NARUKAMI  /  WATERSCAPE</text>
<text x="54" y="90" font-size="16">R02   ·   1:1 CAD section at Z = 352.00 mm   ·   rear at top</text>
<g transform="translate(530 775) scale(2)"><path fill="#39414a" fill-rule="evenodd" d="{svgpath}"/></g>
<text x="65" y="595" font-size="17">Dark = metal at this plane. Light = recessed watercourse or aperture.</text>
<text x="65" y="619" font-size="14">Decorative recess 1.15 mm in this reconstruction only; not an OEM machining specification.</text>
</g></svg>'''
(p/'03_TopSection.svg').write_text(svg)
data=[]
def emit(*a):data.extend(map(str,a))
emit(0,'SECTION',2,'HEADER',9,'$ACADVER',1,'AC1015',9,'$INSUNITS',70,4,0,'ENDSEC',0,'SECTION',2,'ENTITIES')
for a in loops:
    emit(0,'LWPOLYLINE',100,'AcDbEntity',8,'Z352_STUDY',100,'AcDbPolyline',90,len(a),70,1)
    for x,y in a:emit(10,'%.5f'%x,20,'%.5f'%y)
emit(0,'ENDSEC',0,'EOF')
(p/'CAD/Top-section-Z352.dxf').write_text('\n'.join(data)+'\n')
print('STEP section:',len(loops),'closed loops')
