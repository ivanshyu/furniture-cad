# 鳴神 P03｜冷機機構打樣包

以 R02 的水紋頂板、左右側框與木飾為外形基準；內構為獨立工程設計，不是原廠零件，也不保證原機電子零件可移植。P03：桌上型、固定安裝、總重 50 kg 的設計篩檢情境，不是額定荷重。外部資料、假設、風險請見 reference/、research/、design/。

## 建議開啟順序
1. **鳴神-P03-安裝手冊.pdf**：8 頁 A4；分件、加工、接合、裝拆、力學、試作門檻與空白簽核。HTML 是同內容可列印版本，與三張 PNG 放同目錄。
2. **CAD/Narukami-P03-installed.step**：48 個製造分件及 110 支簡化螺釘的命名總成。**CAD/Narukami-P03.step** 是無五金版。螺釘不畫螺旋牙，母件用攻牙底孔表示；自由件含孔不表示已安裝管座、變壓器或帶電端子。
3. **CAD/parts/**：一件一 STEP（全域裝配坐標）；parts.csv 對應材料、尺寸、製程、重量估計。左右件不可視為同料號。fasteners.csv 為機構螺釘含備品，其他耗材見 consumables.csv。
4. **joints.csv**：每支機構螺釘一列；向量由入口指向母件。先辨明沉孔、攻牙和工作面再出工序。對合孔共用同一坐標；攻牙底孔深度不含尖端。flat/ 為六份 304 薄板 1:1 DXF，允許 0.025 mm 輪廓折線近似；切縫補償由承製廠給定。
5. **verification.json、access.json、mechanics.json**：實體回讀、干涉／工具空間與簡支假設。qc_record.csv 與手冊第 8 頁供實物記錄；目前沒有實物數據。

## 模型檢查邊界
- 48 件均回讀成單實體。零件互穿、螺釘頭／桿對非目標件、螺釘對螺釘的幾何檢查：排除接觸面後，搜尋大於 0.03 mm³ 的相交，本版未發現。受牙件與螺釘桿的預期咬合不列干涉。
- 裝配階段按順序查每支螺絲頭外 40 mm 的直起子空間；不代表完整把手、手掌、吊具或選定電子零件的空間。A40 裸托盤的垂直通道是在 H02 等跨件尚未安裝時驗證；拆托盤應先卸除這些部件。裝重件後須另以實際最大包絡復查。
- 機身深409、具名機構螺釘裝上後深414；兩者都**不含**旋鈕、插拔及散熱空間。空殼材料推算約28.1 kg，不應單人翻動。
- 負重篩檢為手算，不是 FEA 或安規認證。材料、扭矩及膠黏試片未合格前不得進行載重測試。L2 數位工程樣機／生產與帶電 HOLD。

## 重建
Python：FreeCAD 1.1 的 Part/Import；另需 NumPy、Pillow，手冊輸出用 Chrome 列印 HTML。reference/R02_geometry/ 已含必要幾何輸入。
~~~sh
R=/Applications/FreeCAD.app/Contents/Resources
PYTHONPATH="$R/lib" "$R/bin/python" build.py
PYTHONPATH="$R/lib" "$R/bin/python" access.py
python3 mechanics.py
PYTHONPATH="$R/lib" "$R/bin/python" illustrate.py
python3 manual.py
~~~
從 HTML 以 A4、100%、無瀏覽器頁首頁尾列印。倘若實秤超過 50 kg、組件足跡較小、需運送／壁掛、或選定變壓器增加高度，請重做載荷及穩定性評估。
