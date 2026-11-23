#!/usr/bin/env python3
"""Room A concept model: mm source geometry, metre/Y-up GLB, plan and viewer."""
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_Rooms/RA001_Bedroom_A/models/BASE01'
P = json.loads((OUT / 'parameters.json').read_text())
PARTS = []
COLORS = {'wall':'#e5e1d9','floor':'#c7b49a','cabinet':'#d5c7ae','wood':'#906a46','linen':'#e6e3d9','glass':'#9fbdc1','trim':'#b8b4a9'}
COLORS.update({k:v['preview_hex'] for k,v in P.get('materials',{}).items()})
FACES = [[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]

def box(name, group, material, x,y,z,w,d,h,status='ASSUMED'):
    assert min(w,d,h)>0, name
    PARTS.append(dict(name=name,group=group,material=material,origin_mm=[x,y,z],size_mm=[w,d,h],status=status,
        vertices_mm=[[x,y,z],[x+w,y,z],[x+w,y+d,z],[x,y+d,z],[x,y,z+h],[x+w,y,z+h],[x+w,y+d,z+h],[x,y+d,z+h]]))

def prism(name, group, material, x, depth, profile, status='ASSUMED'):
    """Extrude a convex Y/Z profile; outward winding and fan triangulation."""
    area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(profile,profile[1:]+profile[:1]))
    if area < 0: profile=list(reversed(profile))
    n=len(profile)
    vertices=[[xx,y,z] for xx in (x,x+depth) for y,z in profile]
    faces=[]
    for i in range(1,n-1): faces.extend([[0,i+1,i],[n,n+i,n+i+1]])
    for i in range(n):
        j=(i+1)%n
        faces.extend([[i,j,n+j],[i,n+j,n+i]])
    lo=[min(v[k] for v in vertices) for k in range(3)]
    hi=[max(v[k] for v in vertices) for k in range(3)]
    PARTS.append(dict(name=name,group=group,material=material,origin_mm=lo,size_mm=[hi[k]-lo[k] for k in range(3)],status=status,vertices_mm=vertices,faces=faces))


def wardrobe(X):
    c=P['wardrobe']; q=P['cove']; L=c['length']; H=c['height']; t=c['panel_thickness']; dep=c['depth']; gap=c['door_gap']
    widths=c['door_widths']; split=c['bottom_gap']+c['lower_height']; start=c['side']+sum(widths[:3])
    def yy(u): return L-u if c['front_at_head'] else u
    def panel(name,u,z,w,h,x=0,d=None,group='Wardrobe',status='ASSUMED'):
        box(name,group,'cabinet',X+x,min(yy(u),yy(u+w)),z,d if d is not None else dep-t,w,h,status)
    def front(name,u,z,w,h):
        panel(name,u+gap/2,z+gap/2,w-gap,h-gap,dep-t,t,'WardrobeDoors','DERIVED')
    panel('櫃底踢腳80',0,0,L-c['right_filler'],c['plinth'],dep-80,t)
    panel('左封板18',0,0,c['side'],H)
    panel('右側板',L-c['right_filler']-t,0,t,split)
    panel('櫃底板',c['side'],c['plinth'],L-c['side']-c['right_filler']-t,t)
    panel('上下櫃分隔板',c['side'],split-t,L-c['side']-c['right_filler']-t,t)
    panel('上櫃頂板',c['side'],H-60-t,sum(widths[:3])-t,t)
    panel('上櫃頂收邊60',c['side'],H-60,sum(widths[:3]),60,dep-t,t)
    panel('下櫃背板',c['side'],80,L-c['side']-c['right_filler']-t,split-80,0,c['back_thickness'])
    panel('上櫃背板',c['side'],split,sum(widths[:3]),H-split-60,0,c['back_thickness'])
    off=c['side']
    for i,w in enumerate(widths):
        if i<3: front(f'上櫃門{i+1} · {w}×460',off,split,w,c['upper_door_height'])
        if i<2: front(f'左長衣門{i+1} · {w}×1465',off,550,w,1465)
        else: front(f'下櫃門{i+1} · {w}×2005',off,10,w,2005)
        off+=w
    for i,h in enumerate(c['drawer_heights']): front(f'抽屜面{i+1} · 856×270',c['side'],10+i*270,sum(widths[:2]),h)
    # Internal board positions are inferred from elevation partitions.
    for u in (c['side']+sum(widths[:2]),start): panel('掛衣區直隔板',u-t/2,80,t,split-80)
    for u in (c['side']+sum(widths[:2]),start): panel('上櫃直隔板',u-t/2,split,t,H-60-split)
    panel('左抽屜上隔板',c['side'],550-t,sum(widths[:2])-t,t)
    panel('左抽屜中隔板',c['side'],280-t,sum(widths[:2])-t,t)
    panel('右雙層掛衣中隔板',c['side']+sum(widths[:2]),1029,L-c['right_filler']-(c['side']+sum(widths[:2]))-t,t)
    for i,(u,w) in enumerate([(c['side']+t,sum(widths[:2])-2*t),(c['side']+sum(widths[:2])+t,widths[2]-2*t),(start+t,sum(widths[3:])-2*t)]):
        for z in ([1935] if i==0 else [1935,985]):
            box('掛衣桿（截面暫定）','Wardrobe','trim',X+dep/2,min(yy(u),yy(u+w)),z,20,w,20)
    curve=lambda u:H-q['drop']*((u-start)/q['span'])**2
    end=L-c['right_filler']
    points=[(yy(start),split),(yy(end),split)]+[(yy(end-(end-start)*i/q['segments']),curve(end-(end-start)*i/q['segments'])) for i in range(q['segments']+1)]
    prism('弧形現場裁切固定板 · 輪廓近似','Wardrobe','cabinet',X+dep-t,t,points)
    prism('右側50收邊 · 頂端隨弧','Wardrobe','cabinet',X+dep-t,t,[(yy(end),0),(yy(L),0),(yy(L),curve(L)),(yy(end),curve(end))])
def room_cove(X):
    # Architectural ceiling geometry is independent from cabinetry.
    q=P['cove']
    span=q['span']; drop=q['drop']; roomH=P['room']['height']
    pts=[(0,roomH),(0,roomH-drop)]+[(span*i/q['segments'],roomH-drop*(1-i/q['segments'])**2) for i in range(1,q['segments']+1)]
    prism('房間床頭天花包弧 · 截面暫定','Cove','wall',X,P['room']['head_wall'],pts)


def nordkisa():
    p=P['nordkisa']; x=p['x']; y=P['room']['depth']-p['depth']-p['wall_gap']; w=p['width']; d=p['depth']; h=p['height']
    def part(name,xx,yy,zz,ww,dd,hh):
        box('NORDKISA · '+name,'Nordkisa','bamboo',x+w-xx-ww,y+yy,zz,ww,dd,hh)
    # Product envelope is known; slat and frame dimensions are visual approximations.
    for xx in [0,w-28]:
        for yy in [0,d-28]: part('立柱',xx,yy,0,28,28,h)
    part('底板',0,0,150,w,d,22)
    part('頂框',0,0,h-22,w,d,22)
    for z in [540,950,1360]: part('左側層板',28,24,z,w/2-42,d-48,18)
    part('右側置物層板',w/2,24,540,w/2-28,d-48,20)
    part('掛衣桿',w/2,d/2,1740,w/2-28,22,22)
    # Right lower enclosure and left sliding screen retain the recognizable open silhouette.
    for xx in [w/2-14,w-28]:
        for i in range(9): part('下側格柵',xx,28+i*(d-70)/8,172,18,15,368)
    for i in range(23): part('下背格柵',28+i*(w-70)/22,d-24,172,15,18,368)
    for z in [172,590,1008,1426,h-35]:part('滑門橫框',18,0,z,w/2,22,24)
    for i in range(14):part('滑門直格柵',18+i*(w/2-18)/13,0,172,14,22,h-184)
    for z in [950,1360]:part('右側橫框',w-28,0,z,28,d,22)


def build():
    r=P['room']; c=P['wardrobe']; b=P['bed']; n=P['window']; q=P['boxing']
    W,D,H,T=r['foot_wall'],r['depth'],r['height'],r['wall_thickness']; X=W-r['head_wall']; Y=r['notch_depth']
    box('睡眠區地板','Floor','floor',X,0,-60,W-X,D,60,'DERIVED')
    box('入口延伸地板','Floor','floor',0,Y,-60,X,D-Y,60)
    box('床頭牆 315 cm','Walls','wall',X,-T,0,W-X,T,H,'DERIVED')
    box('衛浴右隔間','Walls','wall',X-T,0,0,T,Y,H)
    box('衛浴下隔間／門洞待補','Walls','wall',0,Y-T,0,X-T,T,H)
    box('床尾牆 550 cm','Cutaway','wall',0,D,0,W,T,H,'DERIVED')
    door=P['entrance']['width']; opening=D-door
    box('入口側牆','Cutaway','wall',-T,Y,0,T,opening-Y,H)
    box('入口門楣（暫定）','Cutaway','wall',-T,opening,2100,T,door,H-2100)
    wy,ww,ws,wh=n['offset_from_head'],n['width'],n['sill'],n['height']
    box('窗側前牆','Walls','wall',W,0,0,T,wy,H)
    box('窗側後牆','Walls','wall',W,wy+ww,0,T,D-wy-ww,H)
    box('窗台下牆','Walls','wall',W,wy,0,T,ww,ws)
    box('窗上牆','Walls','wall',W,wy,ws+wh,T,ww,H-ws-wh)
    box('窗開口佔位（尺寸待量）','Window','glass',W+T/2,wy,ws,12,ww,wh)
    for i in range(30):
        box('百葉示意','Window','trim',W-8,wy,ws+i*wh/30,10,ww,10)
    box('冷氣側包管 · 下垂40／突出11 cm','Boxing','wall',q['start_x'],D-q['projection'],H-q['drop'],q['end_x']-q['start_x'],q['projection'],q['drop'],'DERIVED')
    wardrobe(X)
    room_cove(X)
    nordkisa()
    bx=W-b['right_gap']-b['width']; total=b['total_depth']; hd=b['headboard_depth']
    box('AH 好放放床頭背板','Bed','wood',bx,0,0,b['width'],22,b['headboard_height'])
    for xx in [bx,bx+b['width']-24]:
        box('AH 床頭側板','Bed','wood',xx,22,0,24,hd-22,b['headboard_height'])
    box('AH 床頭下方面板','Bed','wood',bx,hd-22,0,b['width'],22,b['headboard_shelf_bottom'])
    box('AH 床頭上方面板','Bed','wood',bx,hd-22,b['headboard_shelf_top'],b['width'],22,b['headboard_height']-b['headboard_shelf_top'])
    box('AH 床頭置物層板','Bed','wood',bx,22,b['headboard_shelf_bottom'],b['width'],hd-22,22)
    inset=b['recess'];th=b['platform_thickness']
    box('AH 懸浮床底內縮底座（近似）','Bed','wood',bx+inset,hd+inset,0,b['width']-2*inset,total-hd-2*inset,b['base_height']-th)
    box('AH 懸浮床底183×191×27','Bed','wood',bx,hd,b['base_height']-th,b['width'],total-hd,th,'DERIVED')
    box('床墊佔位','Bed','linen',bx+20,hd+10,b['base_height'],b['width']-40,total-hd-30,b['mattress_height'])
    for dx in [100,b['width']/2+50]:
        box('枕頭佔位','Bed','linen',bx+dx,hd+50,b['base_height']+b['mattress_height'],b['width']/2-170,400,80)
    box('睡眠區天花板','Ceiling','wall',X,0,H,W-X,D,60,'DERIVED')
    box('入口天花板','Ceiling','wall',0,Y,H,X,D-Y,60)

def export_glb():
    binary=bytearray(); views=[]; accessors=[]; meshes=[]; nodes=[]
    for part in PARTS:
        vv=[[x/1000,z/1000,-y/1000] for x,y,z in part['vertices_mm']]; pos=[]; norm=[]
        for f in part.get('faces',FACES):
            a=[vv[f[1]][k]-vv[f[0]][k] for k in range(3)];b=[vv[f[2]][k]-vv[f[0]][k] for k in range(3)]
            n=[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]; length=math.sqrt(sum(v*v for v in n)); n=[v/length for v in n]
            for i in (f if len(f)==3 else [f[0],f[1],f[2],f[0],f[2],f[3]]): pos.extend(vv[i]);norm.extend(n)
        attrs={}
        for kind,values in [('POSITION',pos),('NORMAL',norm)]:
            start=len(binary);binary.extend(struct.pack('<'+'f'*len(values),*values));views.append(dict(buffer=0,byteOffset=start,byteLength=len(values)*4,target=34962))
            acc=dict(bufferView=len(views)-1,componentType=5126,count=len(values)//3,type='VEC3')
            if kind=='POSITION':acc.update(min=[min(values[k::3]) for k in range(3)],max=[max(values[k::3]) for k in range(3)])
            accessors.append(acc);attrs[kind]=len(accessors)-1
        meshes.append(dict(name=part['name'],primitives=[dict(attributes=attrs,material=list(COLORS).index(part['material']))]))
        nodes.append(dict(name=part['name'],mesh=len(meshes)-1,extras=dict(group=part['group'],evidence=part['status'])))
    mats=[dict(name=k,pbrMetallicRoughness=dict(baseColorFactor=[int(c[i:i+2],16)/255 for i in (1,3,5)]+[1],metallicFactor=0,roughnessFactor=.85)) for k,c in COLORS.items()]
    # Show all walls by default, with the roof removed for interior inspection.
    visible=[i for i,p in enumerate(PARTS) if p['group'] != 'Ceiling']
    cutaway=[i for i,p in enumerate(PARTS) if p['group'] not in ('Cutaway','Ceiling')]
    data=dict(asset=dict(version='2.0',generator='Room A BASE01'),scene=0,scenes=[dict(name='All walls, open ceiling',nodes=visible),dict(name='Full enclosure',nodes=list(range(len(nodes)))),dict(name='Cutaway',nodes=cutaway)],nodes=nodes,meshes=meshes,materials=mats,buffers=[dict(byteLength=len(binary))],bufferViews=views,accessors=accessors)
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode();raw+=b' '*((-len(raw))%4)
    blob=struct.pack('<III',0x46546c67,2,28+len(raw)+len(binary))+struct.pack('<II',len(raw),0x4e4f534a)+raw+struct.pack('<II',len(binary),0x004e4942)+binary
    (OUT/'room_a.glb').write_bytes(blob)
    check=(OUT/'room_a.glb').read_bytes();assert struct.unpack_from('<I',check,8)[0]==len(check)
    size=struct.unpack_from('<I',check,12)[0];decoded=json.loads(check[20:20+size]);assert len(decoded['nodes'])==len(PARTS)
    assert all(v['byteOffset']+v['byteLength']<=len(binary) for v in decoded['bufferViews'])

def plan():
    r=P['room'];b=P['bed'];c=P['wardrobe']; W=r['foot_wall'];D=r['depth'];X=W-r['head_wall'];Y=r['notch_depth'];bx=W-b['right_gap']-b['width']
    s=.135;ox=95;oy=150
    def xy(x,y):return f'{ox+x*s:.2f},{oy+y*s:.2f}'
    def rect(x,y,w,h,color):return f'<rect x="{ox+x*s}" y="{oy+y*s}" width="{w*s}" height="{h*s}" fill="{color}" stroke="#807b70"/>'
    def label(x,y,text,size=14):return f'<text x="{ox+x*s}" y="{oy+y*s}" font-size="{size}" text-anchor="middle">{text}</text>'
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="760" viewBox="0 0 960 760"><rect width="960" height="760" fill="#f5f2eb"/><g font-family="Arial,PingFang TC,sans-serif" fill="#373c36">',
        '<text x="50" y="48" font-size="15" letter-spacing="3">ROOM A / BASE01</text><text x="50" y="88" font-size="28">房A · 現況空間基準</text>',
        f'<polygon points="{xy(X,0)} {xy(W,0)} {xy(W,D)} {xy(0,D)} {xy(0,Y)} {xy(X,Y)}" fill="#e6dccb" stroke="#585e55" stroke-width="6"/>',
        rect(X,0,c['depth'],c['length'],'#c8b796'),rect(bx,0,b['width'],b['total_depth'],'#a68765'),rect(bx+20,110,b['width']-40,b['total_depth']-130,'#f5f4ed'),
        rect(P['boxing']['start_x'],D-110,P['boxing']['end_x']-P['boxing']['start_x'],110,'#9bad9d'),
        rect(P['nordkisa']['x'],D-P['nordkisa']['depth']-P['nordkisa']['wall_gap'],P['nordkisa']['width'],P['nordkisa']['depth'],COLORS['bamboo']),
        label(P['nordkisa']['x']+600,D-200,'NORDKISA 120×47',12),
        label(X+(W-X)/2,-150,'床頭側 315 cm（含櫃深）'),label(W/2,D+270,'床尾整面 550 cm'),label(bx+b['width']/2,950,'床 · 佔位模型'),label(bx+b['width']/2,1190,f'外形暫採 {b["width"]/10:g} × {b["total_depth"]/10:g} cm',12),
        label(X+300,1050,'系統櫃',13),label(X+300,1230,'深60',12),label(X+300,1400,'長211.4',12),label(1100,2700,'入口延伸區'),label(bx+b['width']/2,2400,f'床尾通道 {(D-b["total_depth"]-P["nordkisa"]["depth"]-P["nordkisa"]["wall_gap"])/10:g} cm'),
        f'<text x="{ox+W*s+25}" y="{oy+D*s/2}" font-size="14">320 cm</text>',
        '<text x="50" y="665" font-size="15">頂天櫃圖高 248.5 cm → 天花板暫採同高；包管下緣 208.5 cm</text>',
        '<text x="50" y="699" font-size="13">AH 6尺床183×191＋床頭12 cm；床側72 cm。NORDKISA靠床尾牆試擺。</text>',
        '<text x="50" y="728" font-size="13">按輸入尺寸建立的L1配置模型 · 非現場測繪／施工圖</text></g></svg>']
    (OUT/'preview.svg').write_text('\n'.join(svg))

def main():
    build();r=P['room'];b=P['bed'];c=P['wardrobe']
    checks=dict(part_count=len(PARTS),foot_clearance_mm=r['depth']-b['total_depth'],boxing_bottom_mm=r['height']-P['boxing']['drop'],wardrobe_to_bed_mm=r['head_wall']-c['depth']-b['width']-b['right_gap'],bed_to_window_wall_mm=b['right_gap'],maturity='L1',dimension_definition_pending=False,bed_dimensions_pending=True)
    checks['nordkisa_to_bed_mm']=checks['foot_clearance_mm']-P['nordkisa']['depth']-P['nordkisa']['wall_gap']
    checks['nordkisa_to_boxing_mm']=checks['boxing_bottom_mm']-P['nordkisa']['height']
    assert checks['nordkisa_to_bed_mm']>0
    assert 0<=P['nordkisa']['x']<=r['foot_wall']-P['nordkisa']['width']
    assert checks['boxing_bottom_mm']==2085
    assert checks['wardrobe_to_bed_mm']>=0
    checks['wardrobe_width_chain_mm']=c['side']+sum(c['door_widths'])+c['right_filler']
    assert checks['wardrobe_width_chain_mm']==c['length']
    assert c['bottom_gap']+c['lower_height']+c['upper_zone']==c['height']
    checks['door_and_drawer_front_count']=sum(p['group']=='WardrobeDoors' for p in PARTS)
    assert checks['door_and_drawer_front_count']==10
    checks['curved_profile_pending']=True
    checks['wardrobe_orientation_pending']=True
    export_glb();plan()
    data=dict(parameters=P,parts=PARTS,colors=COLORS,checks=checks)
    (OUT/'geometry_mm.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
    template=(ROOT/'scripts/room_a_viewer.html').read_text()
    (OUT/'index.html').write_text(template.replace('__DATA__',json.dumps(data,ensure_ascii=False)))
    (OUT/'model_checks.json').write_text(json.dumps(checks,indent=2))
    print(json.dumps(checks,indent=2))

if __name__=='__main__':main()
