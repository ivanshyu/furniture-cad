# CB002 CAD 接手說明（2026-10-16）

## 先讀

1. 專案根目錄 `PROJECT_INSTRUCTIONS.md`、`WORKFLOW.md`：證據標記與成熟度門檻。
2. 本目錄 `README.md`、`ITEM.md`、`design/dimensions.md`、`design/open_questions.md`、`design/decision_log.md`。
3. 最新需求：`design/D05_stepped_opening.md`；頂板固定：`design/D04_hidden_top.md`。
4. 四張原始參考：`reference/1-照片-1.jpg` 至 `reference/4-照片-4.jpg`，來源限制見 `reference/sources.md`、`research/evidence_register.md`。

## 當前狀態（2026-11-06 已完成 S05–S10 參考圖校準、D05/D06 物理合理性強化與驗證）

- **最新完整生成與驗證版為 D05/D06（132 件實體）**：位於 `output/D05/`（並同步至 `models/D05/` 與 `docs/cb002/`），已完整產出 `CB002_D05.FCStd`、`CB002_D05_assembly.step`、34 個分件 STEP、`BOM.csv`、`validation.txt`、組裝渲染 `01_assembled.png`、爆炸視圖 `02_exploded.png`、工程剖面與物理驗算圖 `03_dimensions_and_fixings.svg/.png`、底部固定檢視 `04_underside_fixings.png` 與裸木框檢視 `05_stepped_wood_frame.png`。
- **2026-11-06 針對新增高解析度參考圖（S05–S10，`IMG_1121`–`IMG_1126`）與 3D 物理合理性之關鍵升級**：
  1. **消除原 D05 腳墊「空中漂浮」物理缺陷 ＋ 建立 $>41\text{ kg}$ 四角連續受壓傳力柱**：新增內嵌於四面木框下止口（$Z=0..4\text{ mm}$）之 **`A04_Bottom_Plate`（$488 \times 348 \times 4\text{ mm}$ 承重金屬底板，含 12 道散熱槽與 10 個 $\varnothing 11\text{ mm}$ 起子通道）**，並將四角內部緬甸柚木柱（`CB01..CB04`）增高至 **$20 \times 32 \times 82\text{ mm}$（$Z=4..86\text{ mm}$）**，頂端直接承托頂板 `A03` 下凸台（$Z=86\text{ mm}$），底端透過 `A04` 底板與 4 支 **`M6×30` 貫穿螺栓（`FBolt01..04`）** 鎖緊正下方的 `F01..04` 車削金屬腳墊（中心 $(30, 38)$），使 $>41\text{ kg}$ 重載具備 100% 剛性連續傳力路徑。
  2. **導入 `S10`（`IMG_1126`）微距幾何細節**：頂板 `A03` 改為具 **$1.5\text{ mm}$ 底部退縮懸浮陰影溝（Shadow Reveal，$Z=90..91.5\text{ mm}$）與 $2.5 \times 2.0\text{ mm}$ 頂緣寬幅斜切**之厚實金屬板；前後木框上緣（$Z=75.2..90\text{ mm}$）增設微距可見之**雙斜邊立體浮雕木飾條（Top Raised Chamfered Bead）**；前後 $6\text{ mm}$ 面板嵌入 $4.5\text{ mm}$、向外浮凸 $1.5\text{ mm}$。
  3. **緬甸柚木框 ＋ 北美黑胡桃 45° 斜角雙羽鍵榫（優化為 $6\text{ mm}$ 厚，$Z=16..22, 68..74\text{ mm}$）＋ 四面 10 點上止口預埋雙孔方螺母條**。
- **所有尺寸仍為 `[ASSUMED]` / `[TO VERIFY]` 概念草案**，成熟度維持 **L0 / L1 HOLD**，不得當作原廠尺寸或加工定稿。

## 接手任務

1. 對照 D05 腳本與剖面確認兩級木槽、木肩與六個前後板固定點的幾何；特別檢查腳本能否通過內窗口和承壓木肩的驗證。
2. 執行 D05 FreeCAD 腳本，輸出 FCStd、STEP、分件 STEP、BOM、validation；再重新渲染組裝、爆炸、底部固定與裸木框視圖。未成功執行時不要發佈 D05 模型。
3. STEP 回讀與形狀合法性、非螺紋零件干涉、面板螺絲及頂板工具通道再次確認；檢查圖面標註與模型一致。
4. 將所有草案尺寸繼續標記 `[ASSUMED]` / `[TO VERIFY]`；未有元件後部包絡、載重、散熱與電氣資訊前，不可出加工定稿或宣稱安全。

## 本機執行提示

FreeCAD 位於 `/Applications/FreeCAD.app`，Blender 位於專案 `.tools/Blender.app`。過去用 `PYTHONPATH=/Applications/FreeCAD.app/Contents/Resources/lib /Applications/FreeCAD.app/Contents/Resources/bin/python cad/build_chassis_d05.py`（請自專案根目錄使用完整相對路徑）。在沙箱中 FreeCAD/Blender 可能因 Qt/CPU 特性無法啟動；若執行需系統審核且被拒，尊重限制、記錄未完成狀態，不繞過審核。

## 權利與成熟度

商業產品照片僅供本機研究，權利狀態未查證，不擅自公開。此專案仍為 L0/L1 HOLD；所有固定、材料、螺紋、承重與公差須實物或樣件驗證。
