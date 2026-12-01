"""Regenerate the offline D04 parts atlas from the geometry embedded in the viewer."""
from pathlib import Path
import base64
import json
import re
import numpy as np
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
viewer = root.parent / 'index.html'
out = root / 'atlas'
out.mkdir(exist_ok=True)
html = viewer.read_text()
data = json.loads(re.search(r'id="geometry"[^>]*>(.*?)</script>', html, re.S)[1])
parts = {p['name'][4:]: p for p in data if p['name'].startswith('D04/')}
# pattern | display name | fabrication note | exploded XYZ translation in mm
spec = '''
木框與外殼
W01_UPPER|上木框|木框中央三個 22 × 34 mm 分窗；保留 8 與 6 mm 橫肋，不得連銑。插片由上方裝入。|0 0 115
W02_LOWER|下木框|同上木料；底側六個 M5 承重沉座須按浮動方向加工。|0 0 -95
F_face|前面板|保留旋鈕開口與四處前端介面；選件後核對孔樣。|0 -100 0
R_panel|後面板|後端介面開孔依實際選件核對。|0 90 0
R_recess_trim_.*|後凹槽飾片|上下各一片，可拆，以木螺絲固定。|0 155 0
M_service_cover|可拆維修底蓋|加工通風槽與腳墊讓位孔；底蓋不承受木框載重。|0 0 -175
承重骨架
M_side_0|左側梁|6082-T6；承牙凸緣、接觸面與 M5 牙需精加工。|-80 0 0
M_side_1|右側梁|與左側分開核對，勿將同一側重做兩件。|80 0 0
M_deck|金屬頂板|照片 1 可見管座周圍短槽、固定點與線束窗口；現模型僅示意孔系，不可直接照圖開孔。|0 0 50
M_front_crossmember|前承重橫梁|6082-T6；上框前排螺絲由頂面鎖入。|0 -35 0
M_rear_crossmember|後承重橫梁|6082-T6；上框後排螺絲由背面鎖入。|0 40 0
M_beam_219|中後段橫梁|依組立位置核對跨距；勿與前、後承重梁互換。|0 0 0
L_ear_.*|底蓋固定耳片|左右各兩片，只支承維修底蓋。|0 0 -140
REAR_pressure_plate_.*|後承重壓片|鋼壓片 30 × 12 × 4；沉頭需與片面齊平。|0 110 115
頂部與前面操作件
T_hood|後方上罩|R1 在右罩壁切出三組通風狹縫；白色圓件的用途未定，未納入實體。|0 28 234
T_centre_spine|後裝中央插片|R1 覆蓋木框三個分窗，四側搭在木面，保留分組開槽；不是整條槽道。|0 0 163
T_front_bridge|中央前端橫件|R1 獨立橫跨前端木槽，兩腳穿既有木件避位落在頂板；是試配結構，不代表原廠按鍵機構。|0 -12 192
T_ring_.*|管孔飾環|四個對應上框管孔；不是管座本體。|0 0 175
T_pin_.*|頂面銀色小柱|D04 以銀色小柱示意；照片 2 木面可見黑色環狀件，是否對應相同位置與功能未定。|0 0 168
F_dial_bezel|旋鈕前飾面與背圈|R1 在背圈上方加入兩肩、中央低緣與兩個固定點孔；合為一件是本案分件假設。|0 -135 0
F_dial|中央旋鈕|依所選控制器另定軸孔與固定方式。|0 -184 0
F_index_.*|旋鈕刻度|模型以獨立物件顯示；按一組表面標記處理，不是散件採購數。|0 -140 0
F_control_51|左外側操作介面|外觀佔位；實際元件、孔樣與規格待選。|0 -135 0
F_control_91|左內側操作介面|外觀佔位；實際元件、孔樣與規格待選。|0 -135 0
F_control_2.*|右側操作介面|兩處外觀佔位；實際元件與孔樣待選。|0 -135 0
五金與腳墊
UP_M5x30_.*|上框前排螺絲|M5 × 30 內六角圓柱頭。|0 0 212
UP_washer_.*|上框前排墊片|硬鋼，外徑 16、內徑 5.3、厚 1.6 mm。|0 0 186
REAR_M5x25_.*|上框後排螺絲|M5 × 25，90° 沉頭；自背面穿過壓片。|0 140 115
LOW_M5x45_.*|下框承重螺絲|M5 × 45 圓柱頭；從底側鎖入側梁。|0 0 -236
LOW_washer_.*|下框承重墊片|硬鋼，外徑 16、內徑 5.3、厚 1.6 mm。|0 0 -204
L_ear_screw_.*|耳片木螺絲|Ø3.5 × 13；木件試片確認導孔。|0 0 -160
cover_screw_.*|底蓋螺絲|四個位置；採購前確認牙規與有效長度。|0 0 -208
TRIM_screw_.*|後飾片木螺絲|Ø2.5 × 8；由背面固定上下飾片。|0 177 0
foot_.*|腳墊|模型外徑 28 mm；底蓋有獨立讓位孔。|0 0 -225
'''.replace('L_ear_.*|','L_ear_[01]_.*|')
groups = {}; shifts = {}; combined = []
def decode(p):
    v = np.frombuffer(base64.b64decode(p['xyz']), '<f4').reshape(-1,3)
    idx = np.frombuffer(base64.b64decode(p['idx']), '<u4').reshape(-1,3)
    return v[idx]
def render(items, name, w, h):
    eye=np.array([.53,-.92,.76]);eye/=np.linalg.norm(eye)
    right=np.cross([0,0,1],eye);right/=np.linalg.norm(right);up=np.cross(eye,right)
    pixels=[];colors=[]
    for t,rgb in items:
        normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-12)
        mask=normal@eye>1e-7
        n=normal[mask]
        shade=.87+.35*(n@np.array([-.4,-.53,.74]))
        colors.extend(np.clip((np.array(rgb)*190+31)*shade[:,None],0,255).astype('uint8').tolist())
        pixels.append(t[mask]@np.array([right,-up,eye]).T)
    p=np.concatenate(pixels);xy=p[:,:,:2];lo=xy.min(axis=(0,1));hi=xy.max(axis=(0,1))
    pts=(xy-(hi+lo)/2)*min(w*1.82/(hi-lo)[0],h*1.82/(hi-lo)[1])+[w,h]
    im=Image.new('RGB',(2*w,2*h),'#eaf0ec');d=ImageDraw.Draw(im)
    for j in np.argsort(p[:,:,2].mean(axis=1)):d.polygon(pts[j].ravel().tolist(),fill=tuple(colors[j]))
    im.resize((w,h),Image.Resampling.LANCZOS).save(out/(name+'.png'))
for line in spec.strip().splitlines():
    if '|' not in line:
        group=groups.setdefault(line,[])
        continue
    pattern,title,note,delta=line.split('|')
    names=[n for n in parts if re.fullmatch(pattern,n)]
    assert names and not shifts.keys() & set(names),pattern
    for n in names:
        shifts[n]=[int(x) for x in delta.split()]
        combined.append((decode(parts[n])+shifts[n],parts[n]['rgb']))
    n=names[0]; t=decode(parts[n]);dims=np.ptp(t.reshape(-1,3),axis=0)
    items=[(t,parts[n]['rgb'])] if n!='F_index_0' else [(decode(parts[k]),parts[k]['rgb']) for k in names]
    render(items,n,520,244)
    group.append((n,title,note,names,dims))
assert shifts.keys()==parts.keys()
render(combined,'exploded',840,900)
# Primary route for the current geometry, not approval to manufacture.
routes = {}
def route(keys, kind, label, reason):
    for key in keys.split():
        assert key not in routes
        routes[key] = kind, label, reason

route('W01_UPPER W02_LOWER','cnc','木工 CNC','保留夾板與木皮，用翻面定位加工深槽、沉座；不改印鋁。')
route('M_side_0 M_side_1 M_front_crossmember M_rear_crossmember M_beam_219','cnc','金屬 CNC','保留 D04 承重鋁骨架與接合基準，不以列印鋁直接替代。')
route('M_deck','cnc','鋁板 CNC','從平板加工輪廓與孔位，保留與梁及木框的貼合面。')
route('F_face','cnc','面板 CNC','前面外觀與控制孔需對位；依實際元件完成孔位與表面處理。')
route('R_panel M_service_cover R_recess_trim_0','sheet','板材切割','薄平件用板料切外形與開孔，去毛邊；不必整片列印或從厚料銑薄。')
route('T_centre_spine','sheet','後裝插片｜板件打樣，尺寸待核','影片確認中央長插片後裝；可單獨詢板件試樣。側緣與橫件不併入同一片，厚度及固定方式尚未放行。')
route('T_hood','sheet','鈑金打樣','大面積罩件先確認材料、展開、折彎與接縫；不直接把外觀模型送印。')
route('L_ear_0_94','sheet','板材切割＋孔加工','小片可排版下料，固定孔依實際底蓋螺絲加工。')
route('REAR_pressure_plate_62','cnc','鋼板＋CNC 沉頭','保留鋼材與沉頭深度，確保螺頭齊平；不要換成列印鋁。')
route('F_dial','print','嘉立創鋁 3D 列印｜試樣','適合試握感或不同表面紋理；確認控制軸後留量精加工軸孔。照現有圓形做成品，優先 CNC 車削。')
route('F_dial_bezel','cnc','面銑＋孔加工','上部已不是旋轉對稱件，不能只靠車削完成。可與板件切割＋精修比較。')
route('T_front_bridge','cnc','單件 CNC／外形試印','小型跨件與插片分開報價；腳座與固定方式先以試件確認。')
route('T_ring_0','sheet','薄板切環','四片均為 2 mm 薄平環，板料下料再修邊，比為圓環做列印支撐直接。')
route('T_pin_105','cnc','圓棒車削／切斷','小直徑圓柱以棒材加工；先核對插入端與實際固定方式。')
route('F_index_0','mark','雷射標刻／印刷','在外圈表面完成整組刻度，不做成 49 個散件。')
route('F_control_51 F_control_91 F_control_240','buy','選型採購','此模型只表示安裝位置；依所選元件的圖紙加工面板。')
route('UP_M5x30_63 UP_washer_63 REAR_M5x25_62 LOW_M5x45_13_59 LOW_washer_13_59 L_ear_screw_0_94 cover_screw_0_94 TRIM_screw_28_19','buy','採購標準五金','依規格採購；未標明的牙規、長度與配合件先確認，不列印。')
route('foot_39_40','buy','採購腳墊','選符合直徑、安裝高度及整機載重的彈性腳墊，不用鋁製作。')
assert set(routes) == {c[0] for cards in groups.values() for c in cards}
styles="""<style>
#d04-atlas {max-width:1280px;margin:0 auto 4rem}
.at-hero{display:grid;grid-template-columns:1fr 1fr;align-items:center;gap:4%;background:#e4ebe5;padding:clamp(18px,4vw,54px);border-radius:14px}
.at-hero img{width:100%;border-radius:9px}.at-hero h1{line-height:1.15}.at-hero small,#d04-atlas article small{font:700 12px/1.6 monospace;color:#526b60;overflow-wrap:anywhere}
#d04-atlas h2{margin-top:2.5rem;border-top:1px solid #afbeb4;padding-top:1rem}
.at-nav{display:flex;gap:8px 18px;flex-wrap:wrap;margin:16px 0}.at-nav a{color:#215f50;text-underline-offset:3px}
.at-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,245px),1fr));gap:14px}
#d04-atlas article{border:1px solid #c7d2c9;border-radius:10px;overflow:hidden;background:#fffefa}
#d04-atlas article img{width:100%;display:block}#d04-atlas article div{padding:12px 15px}#d04-atlas article h3{font-size:18px;margin:4px 0}#d04-atlas article p{font-size:14px;margin:6px 0}
.at-route{display:inline-block;padding:3px 9px;border-radius:5px;font-size:13px;font-weight:700;background:#e9e6dd;color:#493e30}.at-route.cnc{background:#dfebfa;color:#1c4874}.at-route.print{background:#d3ecd9;color:#204b32}.at-route.sheet{background:#f7e5cb;color:#65411a}
@media(max-width:680px){.at-hero{grid-template-columns:1fr}.at-hero img{max-height:430px;object-fit:contain}}
</style>"""
a=styles+f'''<section id="d04-atlas"><div class="at-hero"><div><small>ENVY　/　拆件圖冊　·　D04-R1</small><h1>從完整機箱，到每個零件</h1><p>從本頁「完整組立 · D04-R1」直接拆出，保留模型形狀與顏色。分解圖只移動位置，不改變各件比例。</p><p><b>{len(parts)} 個模型物件</b>，包括 49 道旋鈕刻度；不是 {len(parts)} 件都要下單。</p><div class="at-nav"><a href="#video-check">原廠縮時逐幀核對 ↓</a><a href="#photo-check">兩張實照核對 ↓</a><a href="#at-0">看分件 ↓</a><a href="#d04-viewer">旋轉完整模型</a><a href="D04/ENVY-D04.step">組立 STEP</a><a href="D04/verification.html">D04 加工與驗證</a></div></div><a href="D04/atlas/exploded.png"><img src="D04/atlas/exploded.png" alt="D04 等比例爆炸圖：上罩與上木框、中央機架、下木框與底蓋分層展示"></a></div><div class="at-nav">'''
a+=''.join(f'<a href="#at-{i}">{g}</a>' for i,g in enumerate(groups))+'</div><p>尺寸是模型在組裝方向的外包絡（寬 × 深 × 高，mm），不含公差；各縮圖獨立縮放。請以工程資料核對加工尺寸，未選定的電子件不要依外觀模型下單。</p>'
a+='<p><b>卡片上的製程是 D04 打樣建議，不是工廠放行。</b>嘉立創的「鋁列印」指 <a href="https://jlc3dp.com/help/article/aluminium6061">SLM 6061</a>，不是 D04 承重骨架指定的 6082-T6。旋鈕適合先試印；精密配合仍須另外加工。</p>'
a+='''<section id="photo-check"><h2>實照核對｜兩處需要修正</h2><p>分解圖已改用 D04-R1 實體。通風槽、木框三窗、後裝插片與前端飾件是依現有估值重建的試配設計；未量測的孔樣不是原廠加工圖。</p><div class="at-grid"><article><a href="D04/reference/01-bare-chassis.jpg"><img style="height:230px;object-fit:contain" src="D04/reference/01-bare-chassis.jpg" alt="裸機頂面及後罩"></a><div><h3>01　裸機頂板與後罩</h3><p>後罩不是光面封盒：可見分組狹縫與底部白色圓件。頂板有管座周邊短槽與線束窗口。槽位、白件功能都不能由此視角定案。</p><a href="#d04-viewer" data-study="photoDeck">旋轉看這處差異 →</a></div></article><article><a href="D04/reference/02-front-channel.jpg"><img style="height:230px;object-fit:contain" src="D04/reference/02-front-channel.jpg" alt="中央凹槽、電源標示橫件與旋鈕前臉"></a><div><h3>02　中央槽道與旋鈕前臉</h3><p>凹槽有側緣、槽底開口和帶電源符號的橫件。旋鈕上方黑面可見兩個固定點；不能把整組當成平飾條加圓形外圈，也不能斷定為一體加工。</p><a href="#d04-viewer" data-study="photoChannel">旋轉看這處差異 →</a></div></article></div></section>'''
a+='<p><b>R1 中央件試裝：</b> <a href="#d04-viewer" data-study="insertOpen">① 三窗與木肋外露</a>　→　<a href="#d04-viewer" data-study="insertOnly">② 放入插片</a>　→　<a href="#d04-viewer" data-study="photoChannel">③ 橫件就位</a>。這是零件狀態對照，不是鎖付或電路裝配指示。</p>'
a+=(root/'reference/timelapse/section.html').read_text()
a+='<script defer src="D04/reference/timelapse/player.js"></script>'
film_notes={'M_deck': (1, '頂板不是四個管孔加一列方窗'), 'M_beam_219': (2, '內裝先於木殼；跨機寬的總成另行放入'), 'W01_UPPER': (3, '上木框背面有加工層次'), 'M_side_0': (4, '側件與木框分階段裝配'), 'M_side_1': (4, '側件與木框分階段裝配'), 'W02_LOWER': (4, '側件與木框分階段裝配'), 'T_centre_spine': (5, '中央長插片是後裝件'), 'T_front_bridge': (6, '獨立前端橫件'), 'F_face': (6, '前端橫件及控制件在後段處理'), 'F_dial': (6, '前端橫件及控制件在後段處理'), 'F_dial_bezel': (6, '前端橫件及控制件在後段處理'), 'T_ring_0': (7, '管孔外環可與木框分件')}
for i,(group,cards) in enumerate(groups.items()):
    a+=f'<h2 id="at-{i}">{i+1:02}　{group}</h2><div class="at-grid">'
    for n,title,note,names,dims in cards:
        kind,label,reason=routes[n]
        count=f'× {len(names)}' if n!='F_index_0' else '1 組 · 49 道'
        sz=' × '.join(f'{v:.1f}'.removesuffix('.0') for v in dims)+' mm'
        if n=='F_index_0':sz='整組刻度示意'
        a+=f'<article><a href="D04/atlas/{n}.png"><img loading="lazy" src="D04/atlas/{n}.png" alt="{title}立體圖"></a><div><small>D04 / {n}</small><h3>{title}　{count}</h3><span class="at-route {kind}">{label}</span><p>{sz}</p><p>{reason}</p><p>{note}</p>'
        if n in film_notes:
            ix,heading=film_notes[n];a+=f'<p><a href="#film-{ix}">縮時證據 V{ix:02}：{heading}</a></p>'
        if n=='W01_UPPER':
            a+='<p id="vr-rebate"><b>VR 前口短止口</b>：僅上框。內銑止於 Y5.5，背後留木，不銑通。<a href="D04/reference/vr-front-marked.jpg">紅圈原位</a> · <a href="D04/reference/vr-section.svg">看 STEP 中心剖面</a></p>'
            a+='<p><a href="https://www.youtube.com/watch?v=dxZDeJ8MKjk&amp;t=323s">工廠 CNC 5:23｜翻看上木框分窗</a></p>'
        if n in ['T_front_bridge','T_centre_spine','M_deck','T_hood','F_dial_bezel']:
            a+=f'<a href="D04/{n}.step">R1 單件 STEP</a>'
        if n in ['W01_UPPER','W02_LOWER']:a+=f'<a href="D04/{n}.step">木框 STEP</a>　<a href="D04/{n}-sections.dxf">剖面 DXF</a>'
        a+='</div></article>'
    a+='</div>'
a+='</section>'
start='<!-- D04 atlas -->';end='<!-- end D04 atlas -->'
if start in html:
    first,rest=html.split(start,1);_,last=rest.split(end,1)
    html=first+start+a+end+last
else:
    html=html.replace('<main><header>', '<main>'+start+a+end+'<header id="d04-viewer">',1)
viewer.write_text(html)
print(len(parts), 'D04 objects,',sum(map(len,groups.values())),'cards')
