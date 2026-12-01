# 鐵三角 鳴神 HPA-KG NARU｜機箱 R02

先看 **02_Waterscape.png**（頂板），再看 **03_TopSection.svg**（STEP 實際剖線）。01_Exterior.png 為組裝左前視。所有水紋、網罩與通風孔在 CAD 中均有實體邊界，並非只改渲染貼圖。預覽為幾何核對，不是原機實拍。

| 檔案 | 用法 |
|---|---|
| CAD/NARUKAMI-R02.step | 具名總成；座標 X 向右、Y 向後、Z 向上 |
| CAD/Waterscape_top.step | 單實體頂板：六個圓滑孔口、相連雙渦與橫向流紋 |
| CAD/Flow_frames.step、CAD/Woodwork.step | 兩側金屬曲框，與前木板及四塊側木分離 |
| CAD/Upper_guard.step、CAD/Lower_guard.step | 上層長孔人字罩、下層弧形細柵；下罩以多個筋條實體組成 |
| CAD/Rear_shelf.step | 下沉後平台及四區通風槽；上層後柵在總成內 |
| CAD/Top-section-Z352.dxf | 回讀頂板 Z=352.00 剖切；折線近似 0.09 mm，只作 1:1 核對 |
| CAD/Front-reference.dxf | 面板佈局；孔位、尺寸不是五金資料表 |
| CAD/verification.json | 總成外廓、分件回讀、六孔及九處槽底／鄰接面的測試 |

**與 R01 的差別**：頂面由六個獨立圓環改為真正切入一塊板的水紋；重排六孔並增設孔下柵。以側視圖改了罩的前後位置、曲面木飾與兩側開窗；後部拆成上部後柵與較低的散熱平台。左右肩端銜接紋路，木件背後的接續路線為建模假設。側木厚度是外觀飾面佔位，不是可開料厚度。

**尺寸界線**：機身名義 493.5 × 409 × 352.5 mm；R02 最前端旋鈕突出 15 mm，總成回讀含旋鈕深度約 424 mm。突出量由圖估計，不是原廠公布尺寸。有效性測試不能替代裝配、散熱、電氣或承載驗證。成熟度 L1／製造 HOLD。

**重建**（FreeCAD 1.1、Pillow、NumPy）：
```sh
R=/Applications/FreeCAD.app/Contents/Resources
PYTHONPATH="$R/lib" "$R/bin/python" build.py
PYTHONPATH="$R/lib" "$R/bin/python" review.py
```
build.py 在執行時載入同目錄的 forms.py（側框）與 roof.py（頂板／後台）。證據與推定分列 reference/sources.md、research/evidence_register.md、design/dimensions.md、design/open_questions.md。保留前版，不替換其圖面。
