# 鐵三角 鳴神｜HPA-KG NARU 機箱 R01

**用途：** 等比例外觀核對、機架空間比對、拆件討論。不是原廠圖紙，也不是可通電的施工設計。座標與所有 STEP、DXF 均為 mm。

| 想看什麼 | 檔案 |
|---|---|
| 整機左前方 | 01_Exterior.png（由本模型投影） |
| 機箱與外觀佔位件 | CAD/NARUKAMI-R01.step |
| 上層人字長孔罩 | CAD/Upper_guard.step（G01，正面板） |
| 下層弧面密柵 | CAD/Lower_guard.step（G02，24 格、獨立筋條組成的 compound） |
| 前木面與左右上、下木飾 | CAD/Woodwork.step |
| 正面木板孔位核對 | CAD/Front-reference.dxf（1:1，非鑽孔樣板） |
| 實際 STEP 回讀包絡、實體數 | CAD/verification.json |

所有分件保留總成座標，可載入同一原點逐層比對。G03 是後部散熱柵，M05 是六孔頂板；兩者都在總成內。F/J 是控制件、端子外觀，V/TX 是管件和變壓器替代包絡，不代表內構。請勿從 STEP 中的實體數推算 BOM；下罩的筋條分別計數。

**查核順序：** 先以手冊正視圖核對面板與網罩分界，再用產品斜視核對弧罩、兩側木件與頂孔。深度、板厚、藏在木件下的固定方式均待實測。詳見 reference/sources.md、research/evidence_register.md、design/dimensions.md、design/open_questions.md。

**重建：** FreeCAD 1.1 Python、Part、NumPy、Pillow；在本目錄執行：
```sh
R=/Applications/FreeCAD.app/Contents/Resources
PYTHONPATH="$R/lib" "$R/bin/python" build.py
```
程式檢查每個建模物件的形體有效性與正體積，並回讀總成 STEP 斷言最大包絡。此檢查不等於干涉分析、防燙驗證或負載試驗。

**成熟度 L1／生產 HOLD。** 下次最有價值的資料是側面帶尺正投影及弧罩拆下後的內外半徑、孔距、安裝點。未確認前不得放行加工。
