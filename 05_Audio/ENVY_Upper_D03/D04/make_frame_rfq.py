"""One-unit supplier RFQ, NOT production release. Requires CadQuery 2.8."""
from pathlib import Path
import cadquery as cq
import csv, tempfile, zipfile, hashlib
P=Path(__file__).resolve().parent
src=P/'ENVY-D04.step'
assy=cq.Assembly.load(str(src))
parts={n.split('/')[-1]:s.moved(loc) for s,n,loc,c in assy}
batches={
'A_frame': 'M_side_0 M_side_1 M_front_crossmember M_rear_crossmember M_beam_219 M_deck',
'B_panels':'F_face R_panel M_service_cover L_ear_0_94 L_ear_0_254 L_ear_1_94 L_ear_1_254',
'C_options':'T_hood T_centre_spine T_front_bridge F_dial_bezel F_dial R_recess_trim_0 R_recess_trim_1 T_ring_0'}
with tempfile.TemporaryDirectory() as tmp:
 out=Path(tmp)
 with (out/'RFQ-BOM.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['scope','part','qty_per_set','bounding_box_XxYxZ_mm','material_request','process_request','unit_price','line_total'])
  for group,names in batches.items():
   for n in names.split():
    sh=parts[n]; dest=out/group/(n+'.step');dest.parent.mkdir(exist_ok=True)
    cq.exporters.export(sh,str(dest));s=cq.importers.importStep(str(dest)).val()
    assert s.isValid() and len(s.Solids())==1 and abs(s.Volume()-sh.Volume())<.05,n
    b=s.BoundingBox()
    process='CNC'
    if n.startswith(('R_recess','T_ring','T_centre','L_ear','M_service_cover','R_panel')):process='plate cutting + feature machining'
    if n=='T_hood':process='sheet-metal alternative incl. bend/join DFM; no approved flat pattern'
    if n=='F_dial':process='turning; shaft interface TBD'
    qty=4 if n=='T_ring_0' else 1
    w.writerow([group,n,qty,' x '.join(f'{a:.2f}' for a in [b.xlen,b.ylen,b.zlen]),'6082-T6; no substitution' if group=='A_frame' else 'quote only: propose alloy/temper, flag any substitution',process,'',''])
 # Confirm VR interface is not a functional through-hole.
 for n,y in [('F_face',4),('F_dial_bezel',-2),('F_dial',-10)]:
  assert parts[n].isInside(cq.Vector(165,y,49.5),1e-6),n
 (out/'READ-ME.txt').write_text("""ENVY D04-R1 — 整台 1 套／RFQ ONLY／不可投產
A = 內部鋁骨架六件，每件 1；B = 前後面板、維修蓋與四個耳片。分列 A 小計與 A+B 小計。
C = 外罩、操作件與飾件選配；不是裸機架成本。四片管環同料號報 ×4。木件、電子件、腳墊、標準五金、後鋼壓片均排除；此包不是完整機電產品。
一檔一實體，mm。請回覆每行原幣含量單價、行總價，另列 CAM/治具、去毛邊、表處、焊接及焊後精修、檢驗、稅運、交期及報價有效期。先報無表處，霧黑表處為另項；不要在未核准時代料、付款或開工。
A 組指定 6082-T6。若不可供，請列無法供應；6061-T6 可另列比較，不視為等效放行。其餘項目的材料和表處請列出報價假設。
左右側梁、前後梁有功能螺紋，STEP 的光孔是底孔，不是成品通孔。M5×0.8–6H；側梁每側三個下框接點、前梁兩個上框接點完整牙至少 11 mm，後梁兩個後方接點至少 9.8 mm。請區分裸件加工與治具焊接、焊後整平攻牙；勿僅對底孔報價。公差與檢驗依最終簽核二維圖，本包只供預算與 DFM。
凍結前必查：VR 軸在前板、背圈和旋鈕目前為實料，請勿照此交貨；控制器、端子、木框與板件、變壓器安裝腳及固定、槽片與橫件留置、罩件接合/接地、焊接變形及公差均須覆核。沒有焊後尺寸報告或首件實測。
""",encoding='utf-8')
 (out/'source.sha256').write_text(hashlib.sha256(src.read_bytes()).hexdigest()+'  ENVY-D04.step\n')
 target=P/'ENVY-D04-R1-metal-RFQ-qty1.zip'
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
  for file in sorted(out.rglob('*')):
   if file.is_file():z.write(file,file.relative_to(out))
 with zipfile.ZipFile(target) as z:assert z.testzip() is None
 print(target.name, len(list(out.rglob('*.step'))),'valid single-solid STEP files')
