from pathlib import Path
import json,csv,collections,html
D=Path(__file__).resolve().parent
v=json.loads((D/'verification.json').read_text()); calc=json.loads((D/'mechanics.json').read_text())
def rows(f):
 with (D/f).open(encoding='utf-8-sig') as a:return list(csv.DictReader(a))
js=rows('joints.csv');fs=rows('fasteners.csv')
def tbl(header,rows):
 return '<table><thead><tr>'+''.join('<th>'+s+'</th>' for s in header)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table>'
def step(n,title,body):return f'<div class="step"><b>{n}</b><div><strong>{title}</strong><p>{body}</p></div></div>'
def note(t):return '<aside>'+t+'</aside>'
def fig(f,cap):return '<figure><img src="'+f+'"><figcaption>'+cap+'</figcaption></figure>'
pages=[]
def page(cat,title,body):
 n=len(pages)+1
 pages.append(f'<section><header>NARUKAMI　/　MECHANICAL STUDY <em>P03　·　冷機試作</em></header><small>{cat}</small><h1>{title}</h1>{body}<footer>FURNITURE CAD　／　HPA-KG NARU 外形衍生設計<span>{n:02d}　/　08</span></footer></section>')
page('01　範圍與開工條件','鳴神機箱｜安裝手冊',fig('01_case.png','工程總成，不含旋鈕、管座、端子或電子元件。圖中孔位不是這些零件的供貨規格。')+
'<h2>先組一台不通電的空殼</h2><p>目標是可拆、可修、能承托重件的桌上型機箱；不是原廠內構複製，也不是 50 kg 承重認證。木飾、人字網罩與雕紋頂板不承受變壓器重量。只可從底架承托，禁止抓網罩、旋鈕、側木或頂蓋搬運。</p>'+
tbl(['檢查點','本版'],[['機身／含五金','機身 493.5 × 409 × 352.5 mm；含機構螺釘深 414 mm，未計旋鈕、插頭、線材。'],['拆件／連接',f'{v["solids"]} 件單實體；{len(js)} 處機構螺接。每一件有獨立 STEP；每一孔軸有代號。'],['施工交底','先讀第 6 頁孔表規則；備扭力起子、深度規、塞尺、直尺、平臺、四角秤與搬運托架。']])+note('停止線：未確定所選變壓器、真空管座、端子、絕緣距離與散熱需求前，只加工冷機版。不要為了遷就開孔而削薄橫梁。'))
page('02　分件與製程','加工先後與配合',tbl(['分件／用途','製程與驗收'],[
['A1L/R、A21–23｜縱、橫梁','6082-T6 實心料；端面方正。先銑接合面、成對定位通孔／盲牙，再做表面處理。'],
['A30、A40｜基板、托盤','10 / 6 mm 鋁板。托盤底面 16 個 Ø5.5，90° 沉頭大端 Ø11.2；用實際沉頭螺釘驗證不高出底面。'],
['SL/R、T01｜側框、頂板','雙面 CNC；保留水紋與後側木片厚度。用軟爪與犧牲底板支承薄區，不以裝飾面當夾持基準。'],
['G01/G02/G03/G4L/R、T02','1.2 mm 304 雷切；只對應各自 flat/ 檔，兩面去毛刺、清屑，不將有毛刺面朝人手。'],
['K1–K6、H01/02｜支座','端面銑直、攻牙；依左右字尾分盒。托面及接合肩不施厚漆。'],
['W01、WL/WR｜飾板','可用穩定基材雙面平衡貼皮，合計厚 3 mm。分段黏貼到可拆金屬載體；膠膜厚度從背材扣除，留木邊伸縮縫。'],
['F、P｜四腳','金屬肩受壓，中央螺釘定位；橡膠為 2 mm 環墊。材質、摩擦及膠必須用實件熱老化測試。']])+
'<h2>工廠共同基準</h2><p>X=中央，Y=前木面，Z=腳底，單位 mm。parts.csv 給成品外接尺寸與檔名，不含鋸縫、刀補、刨削量。以 CAD 成品輪廓為準。一般線性 ±0.2；孔群位置 ±0.10；橫梁端與腳座共面 ≤0.20；孔群同一基準加工，勿串接累積公差。</p>'+
note('配合：裸料試裝，橫梁／罩座條依實測內距配作；端部總空隙 0.10–0.30，以整面不鏽鋼薄墊補實再鎖，不靠螺絲拉彎。可拆蓋每側留 0.15–0.30；確認塗層厚度後修非定位邊。可觸邊倒鈍約 0.3 mm，不磨薄格柵橋位。'))
page('03　底架｜工位 A','將重件載荷直接送到腳座',fig('02_base.png','爆炸方向只供辨認：最上 A40 托盤 → A30 基板 → 三支橫梁（橙）→ 兩支縱梁（藍）→ 四腳。')+
step('1','先組「梯形底架」','A21/22/23 依 Y=55/205/365 排列。由兩外側鎖 J01；頭部必須低於外側面，否則側框貼不緊。先指緊，量兩對角差 ≤0.5 mm，以對稱順序分兩輪鎖緊。')+
step('2','裝腳；確認不搖晃','從腳底鎖 J03，再裝帶工具孔環墊。用托架翻正，平臺測四腳；單腳縫 >0.20 mm 就停。調整用覆滿腳座支承面的剛性環墊，禁塞紙片。')+
step('3','暫不放基板；先固定側框','左右 SL/R 放在縱梁外側，用 J05 從內側向外鎖入側框盲牙。此時內六角直達；基板落位後就不容易操作。木片先不黏，確認兩框平行。')+
step('4','底板與配重托盤分兩次落位','A30 自上落在五支共面梁上，J02 固定；A40 放上後，J04 穿兩層直接鎖入三支橫梁。有重件時先在臺外固定於托盤，再用托架垂直吊入。必須在安裝 H02 等跨機身零件之前完成；不要把重件懸在手上對孔。'))
page('04　殼體｜工位 B','由內向外裝，不封死工具路徑',fig('03_frame.png','移除外皮觀察：淡金色為可拆壓條／支座，頂板抬高表示自上方拆卸。')+
step('5','先鎖側窗，再鎖座條','G4L/R 用 J13 從內側鎖到側框。K1/2 前後壓條鎖 J09，K3/4/5 頂／平台／後架座鎖 J11，K6 背板座鎖 J16。H01/02 兩橫條由側框外端鎖 J06。此階段保持頂、後、前開放。')+
step('6','固定配重，再落中層','複核托盤四區固定與 J04 見證線後再裝 D01、R01，以 J12 各鎖四點。D01 只承管座與輕小件。')+
step('7','裝格柵與木面','G01、G03 以 J10 鎖至前、後壓條；下弧罩見下頁。前板 W01 與 C01 預貼組成一件，用 J14 經木面工具孔鎖入兩縱梁端。後板 B01 用 J15、J17；內面 B02 用 J19 從機背鎖。')+
step('8','頂蓋最後裝','在軟墊工作臺將 T02 用 J18 鎖於 T01 底面；整組垂直落到 K3，不沿木面滑入。四支 J12 沉入頂板。鎖後檢查頂板不翹、柵孔無螺尖。冷機通過後才黏側木；勿遮住 J06 維修孔。'))
page('05　下網罩｜單件成形','從平板到弧罩',tbl(['工序','尺寸／作法'],[
['① 開料','只使用 flat/G02-developed.dxf，mm、不縮放。外寬 456，前端 s=0；長度約 %.2f。孔槽與固定孔均在展開檔。'%v['flat_developed_length']],
['② 成形樣條','304 t=1.20；內 R52.8、外 R54.0，冷機版取中性 R53.4。沿 X 捲成 90°，中性弧長 83.88 mm；兩端保留直段 14 與 47 mm。展開假設 K=0.5，雷切穿孔會改變回彈。'],
['③ 先試後捲','用同料、同槽向試片先成形；護膜／軟墊防壓痕，端部不足滾輪夾持時加可切除引料。比弧型規，記錄機台設定；不可逐條折成多邊形。'],
['④ 零應力試裝','四個下端孔以 J07 固至 H01；四個上端孔以 J08 向下鎖 H02。先全數手轉 ≥2 圈，再交替鎖。與相鄰板最小裝配間隙 ≥0.5 mm（接合面除外）。'],
['⑤ 拒收條件','任何橋位撕裂、起皺、割手；未鎖時兩端翹起 >0.5 mm，或需靠螺絲拉正。重做試片校正，不任意把固定孔銼長。']])+
'<h2>重件介面：只允許已確認的足跡</h2><p>A40 有四區，中心 X=±100、Y=113/285；每區 56 × 50 孔距，四個 M5 沉頭通孔。螺釘由托盤底向上，裝重件後不得突出托盤底；頂側用墊片及有資料的防鬆螺帽。此組五金依實際腳厚選，不含於螺絲領料表。機件孔距不合就作轉接板，不任意挖梁。優先對稱、低置重件；留可拆工具空間。</p>'+
note('控制件中心提高至 Z 約 80–83，以避開 Z50–66 的基板／托盤。孔只作冷機面板介面，實裝須核對本體深度、螺帽／防轉鍵及線材彎曲空間。B02 預設封閉，供依端子資料另加工。'))
desc=['橫梁端','基板→縱梁','腳底→縱梁','托盤＋基板→橫梁','縱梁→側框','側框→罩座','弧罩下端','弧罩上端','格柵壓條→側框','前後格柵','台條→側框','頂／中／後平台','側窗','前面板','背板底部','背板座→側框','背板上部','頂蓋底網','背板→可換 I/O 板']
page('06　五金｜領料與鑽攻','孔軸、咬合與鎖固',tbl(['接合／部位','螺釘（頭下長）','數量','有效咬合 mm'],[[r['joint']+' '+desc[int(r['joint'][1:])-1],r['spec'].replace('ISO 4762 8.8 ',''),r['installed'],','.join(sorted(set(j['usable_engagement'] for j in js if j['joint']==r['joint'] and ('M'+j['M']+'×'+j['screw_L']) in r['spec'])))] for r in fs])+
'<p>表中均為 ISO 4762、8.8 級、粗牙，不含另配重件五金。joints.csv 每列一軸：(x,y,z) 為刀具進入面；u 為鎖入單位向量。列出通過件、母件、夾持厚度、平底沉孔直徑／深度、有效牙長及底孔圓柱深度。模型不畫螺旋牙；M3/4/5/6 底孔 Ø2.5/3.3/4.2/5.0，通孔 Ø3.4/4.5/5.5/6.6。銳角鑽尖另計，不可穿出裝飾面。盲牙用底攻，通止規核有效牙長；螺釘頭須壓到金屬肩而非木皮。</p>'+
note('扭矩不套用通用鋼對鋼表：先用同批母材、牙深、塗層、螺絲做接合試片，由承製者核定扭矩並記錄。核定前僅指緊試配，不做載重試驗；分兩輪對角鎖，做見證線。防鬆膠若改變摩擦須重新定值。'))
b=calc['beam']
page('07　工程核算｜非額定','承載、撓度與翻倒邊界',tbl(['簡支篩檢','集中力 / 跨距','彎應力','撓度 / 限值'],[[name,'%.0f N / %.0f mm'%(b[key]['P'],b[key]['L']),'%.1f MPa'%b[key]['stress'],'%.3f / %.3f mm'%(b[key]['deflection'],b[key]['limit'])] for key,name in [('cross','單支橫梁'),('runner','單支縱梁'),('plate_strip','60 寬基板條')]])+
'<p>假設靜置滿機 50 kg，以 2g 垂向集中力篩檢梁；基板以單區 12.5 kg、2g 計，須有 ≥60 mm 實際分布寬度。E=70 GPa；I=ηbh³/12，η=0.65/0.55/0.75 是開孔折減假設。σ=PLh/(8I)，δ=PL³/(48EI)。內規比較值 80 MPa、L/400，不等於材證或疲勞驗證。支腳偏載以 981 N／腳篩檢，橡膠接觸壓約 %.2f MPa；設計放行前向供應商索壓縮永久變形數據。</p>'%calc['foot_pad_pressure_MPa']+
'<h2>重量預算與可用擺位</h2><p>按 STEP 體積和材料密度，裸機構約 %.1f kg，不含螺絲、膠、線與元件。50 kg 是整機總重，上述未計項與全部元件／配重合用的上限約 %.1f kg，不是可再裝 50 kg。按實秤重新扣除。實裝 CG 目標 |X|≤45、Y=150–260、Z≤175 mm。四腳中心而非腳墊外緣作保守支承多邊形。</p>'%(v['est_bare_kg'],calc['gross_budget_less_bare'])+
'<p>50 kg、最不利支承邊距 95 mm、外力作用高 352.5 mm，50 N 水平力的抗傾覆比約 %.2f；避免滑移需 μ≥%.2f（尚無安全餘量）。較輕或拆蓋狀態不可沿用，須按實重、重心和實測摩擦重算。四角秤只可反算 X/Y；Z 用元件質量與已量高度保守估，不在未固定的整機上做傾斜測試。</p>'%(calc['full']['tip_ratio'],calc['full']['slide_mu_necessary'])+
note('手算不驗證螺牙拉脫、局部板屈曲、衝擊、疲勞或木膠老化。每端 J01 兩螺絲；保守把 981 N 全給一支 M6，按 20.1 mm² 名目剪應力約 49 MPa，仍須用同材接頭試驗確認。禁止以 2g 算例作運輸或起吊額定。'))
page('08　驗收與維修｜簽核','冷機放行清單',tbl(['階段','驗法／合格門檻','紀錄'],[
['空殼','平臺量腳差 ≤0.20 mm；兩對角差 ≤0.5 mm；每顆有核定扭矩與見證線。','□ ____'],
['取放／可維修','實際拆裝 T01、G02、A40，各重複 3 次。牙無咬死；工具不卡；裝回後不晃、無響片。','□ ____'],
['實秤／支點','記錄四腳重量；每腳≥總重 10%，且不超腳墊供應商額定。用各腳反力加權其座標，核對 CG 投影。','□ ____'],
['固定配重・分級','堅固低位試臺、防墜擋止、四腳等高，配重逐區螺固；依剩餘重量預算分 25/50/75/100%，每級靜置10分鐘，禁止人於下方。','□ ____'],
['撓度／卸載','由同一支承基準量橫梁跨中；50 kg 靜載目標 ≤0.5 mm，卸載後殘留 ≤0.10 mm。異音、滑移、裂紋、翹腳即停並卸載。','□ ____'],
['桌面止滑','先以腳墊樣件、實際桌面與代表法向力拉測 μ；50 N 使用情境取 1.5 倍餘量。達不到就改腳材／設擋塊。不得直接推未約束的重機。','□ ____'],
['熱／電｜另案','冷機驗收不代表可通電。另由合格人員驗各可觸金屬保護接地、絕緣、間距、線材固定、防觸及、風道、表面溫升及木膠／膠墊耐熱。','HOLD']])+
'<h2>逆向拆卸</h2><p>先移除外接線、確認冷卻；若曾通電，由合格人員隔離電源並驗證無危險儲能。先卸 T01/T02、G01/G03、R01、D01。鬆 J07/J08 拆 G02，再卸左右 J06 抽出橫跨托盤上方的 H02；確認沒有其他橫件擋路。用托架承托重件再鬆 J04，整盤垂直提出。禁止帶重件翻機調腳。重組後重做四角、間隙、見證線檢查；不得以拆卸前的數據代替。</p>'+
note('記錄編號 ______　台架／配重 ______　實秤總重 ______　承製 ______　複核 ______　日期 ______。超載 proof、振動運輸及帶電測試須另立經核准方案。'))
# Shop diagrams: details are keyed to real coordinates and the joint table.
diagram_style='<style>text{font:13px sans-serif;fill:#28474a}.s{stroke:#3c5359;stroke-width:2}.a{fill:#72939b}.b{fill:#d9a570}.m{fill:#c7d4ce}</style>'
def diagram(v,h):return '<svg viewBox="0 0 680 '+str(h)+'" xmlns="http://www.w3.org/2000/svg" style="display:block;width:100%;max-height:160px;margin:8px 0">'+diagram_style+v+'</svg>'
def appendfig(num,content):pages[num-1]=pages[num-1].replace('<footer>',content+'<footer>')
appendfig(3,diagram("""<rect x="16" y="16" width="435" height="115" rx="4" fill="#eff2ee"/>
<path fill="#7b9da2" d="M42 23H425V38H42ZM42 109H425V124H42Z"/>
<path fill="#c38d59" d="M80 38H107V109H80ZM224 38H251V109H224ZM367 38H394V109H367Z"/>
<g fill="#263a40"><circle cx="94" cy="30" r="5"/><circle cx="380" cy="30" r="5"/><circle cx="94" cy="116" r="5"/><circle cx="380" cy="116" r="5"/></g>
<text x="469" y="38">俯視示意・左為前方</text><text x="469" y="62">藍：A1 L/R 雙縱梁</text><text x="469" y="85">橙：A21/22/23 三橫梁</text><text x="469" y="108">●：四腳中心</text>""",146))
appendfig(5,diagram("""<rect width="680" height="150" fill="#f3f3ec"/><path d="M86 125 V102 A66 66 0 0 1 152 36 H295" fill="none" stroke="#335e64" stroke-width="6"/><circle cx="86" cy="116" r="4" fill="#bc7543"/><circle cx="272" cy="36" r="4" fill="#bc7543"/><path d="M155 101L112 59" stroke="#ad7449" stroke-width="2"/><text x="159" y="101">外 R54.0</text><text x="97" y="132">J07 →　前直段</text><text x="213" y="24">J08 ↓　上直段</text><text x="380" y="45">成形方向：沿 X 全寬滾彎</text><text x="380" y="73">s=0 從下方短直邊起算</text><text x="380" y="101">孔心：s=7、s=L−8</text><text x="380" y="129">示意不依比例；用展開 DXF 加工</text>""",150))
appendfig(6,diagram("""<rect width="680" height="135" fill="#f2f2ec"/><path class="a s" d="M35 30H245V103H35Z"/><path class="b s" d="M245 30H420V103H245Z"/><path fill="#eef1eb" d="M35 46H88V55H245V77H88V86H35Z"/><path fill="#46565a" d="M42 49H88V59H348V73H88V83H42Z"/><text x="52" y="122">A1 縱梁・Ø11.5 深7</text><text x="263" y="122">A2 端面・M6 粗牙</text><text x="439" y="41">J01　M6 × 35</text><text x="439" y="65">28 − 7 = 21 mm 夾持</text><text x="439" y="89">35 − 21 = 14 mm 咬合</text><text x="439" y="113">ISO 4762 頭沉入縱梁</text>""",135))
appendfig(7,'<h2>熱變形與四點落地</h2><p>6082 取 23.1 μm/(m·K)，若 460 mm 鋁件均勻升溫 50 K，自由伸長約 0.53 mm；這不是預測工作溫度。304 格柵／木飾與鋁座不能視為同材。用同料熱循環樣件量孔餘隙、板翹和黏結；若格柵被夾死或翹曲，停用，另設浮動固定並重驗。不能僅靠空殼通風面積核准真空管運轉。</p>')
css="""@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;color:#243235;font:15px/1.49 'PingFang TC','Heiti TC',sans-serif}section{position:relative;width:210mm;height:297mm;padding:11mm 14mm 16mm;break-after:page;overflow:hidden}section:last-child{break-after:auto}header,footer{display:flex;justify-content:space-between;align-items:center;letter-spacing:.8px;font:11px/1.5 Arial,'PingFang TC',sans-serif;color:#476266}header{padding-bottom:8px;border-bottom:2px solid #416767}em{font-style:normal}small{display:block;color:#93613d;font-weight:650;margin-top:16px;font-size:13px}h1{font-size:28px;line-height:1.25;margin:5px 0 14px}h2{font-size:18px;margin:15px 0 6px}p{margin:5px 0 9px}figure{margin:0 0 10px}figure img{display:block;width:100%;height:275px;object-fit:contain;background:#f4f3ee}figcaption{font-size:11.5px;color:#526466;margin-top:4px}table{border-collapse:collapse;width:100%;margin:8px 0 12px;font-size:14px}th,td{text-align:left;padding:6px 7px;border-bottom:1px solid #ccdad7}th{background:#dce9e4;color:#244d4a}td:first-child{font-weight:600;min-width:89px}aside{border-left:4px solid #b98050;background:#f6efe6;padding:9px 13px;margin:12px 0;font-size:13px}.step{display:flex;gap:12px;margin:10px 0}.step>b{background:#346465;color:white;width:26px;height:26px;border-radius:50%;text-align:center;line-height:26px;flex:none}.step p{margin:2px 0}.step strong{font-size:16px}footer{position:absolute;bottom:8mm;left:14mm;right:14mm;border-top:1px solid #acb8b4;padding-top:5px}section:nth-child(6) td,section:nth-child(6) th{padding:2px 7px;font-size:12px}"""
(D/'安裝手冊.html').write_text('<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>鳴神 P03 機構打樣｜安裝手冊</title><style>'+css+'</style>'+''.join(pages)+'</html>')
