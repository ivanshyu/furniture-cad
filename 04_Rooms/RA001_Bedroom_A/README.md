# 房A 主臥室 · BASE01

[NORDKISA靠牆三視角擬真圖集](models/BASE01/gallery/index.html) · [走道評估](design/placement_review.md)。CAD鏡位加內建imagegen材質細化，非現場實拍；櫃背靠床尾牆，床尾名目通道70 cm。

本地可修改的初步空間模型。以使用者尺寸為基準，加入頂天系統櫃、床佔位、右側窗及冷氣側包管。家具細節待補。

本次依IMG_6858櫃圖更新門片、兩抽屜面、櫃內分隔與掛衣桿，並加入弧形固定板與床頭天花包弧。瀏覽器以房間包弧視角開啟，不提供開櫃功能。床尾／入口牆預設顯示。

包弧採813×470包絡的二次曲線近似，非已知半徑；房間截面及圖右側朝床頭為待核推定。板厚、五金截面暫定，抽屜內盒與鉸鏈未建，仍為L1。原照片與櫃圖保留reference/，依既有規則不提交Git。

- `models/BASE01/index.html`：互動檢視，含俯視與尺寸提示；3D元件首次載入需網路。
- `models/BASE01/room_a.glb`：可匯入3D軟體的模型（m）。
- `models/BASE01/preview.svg`：平面尺寸預覽。
- `models/BASE01/parameters.json`：可編輯的尺寸基準（mm）。
- `models/BASE01/geometry_mm.json`：具名量體與來源狀態。

重建：在專案根目錄執行 `python3 scripts/room_a_base.py`。

已知尺寸見 `research/evidence_register.md`；推導見 `design/dimensions.md`；暫定值見 `design/open_questions.md`。目前L1，主要尺寸依使用者與圖面，門窗／床細節可信度低；未作施工驗證。原始住宅照片僅保存在本地，未加入公開docs。

材質指定：EGGER U705、Finfloor哥拉摩爾橡木；目前採近似純色色調，未使用精確木紋貼圖。

## NORDKISA 床尾試擺
使用者已確認AH 6尺床；床底183×191×27 cm、床頭183×12×110 cm，暫按總深203 cm。IKEA NORDKISA外形120×47×186 cm，靠床尾牆、對齊床中央，床尾通道約70 cm，未扣現場安裝間隙。預設試擺全景，提供從床上看、俯視與取消放入比較。家具細節為近似模型，非原廠CAD。
