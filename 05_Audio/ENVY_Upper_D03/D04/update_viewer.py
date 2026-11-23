from pathlib import Path
import base64,json,re,numpy as np
import cadquery as cq
p=Path(__file__).resolve().parent
viewer=p.parent/'index.html'
html=viewer.read_text(encoding='utf-8-sig')
a=cq.Assembly.load(str(p/'ENVY-D04.step'))
tag='<script type="application/json" id="geometry">'
i=html.index(tag)+len(tag);j=html.index('</script>',i)
old=[m for m in json.loads(html[i:j]) if not m['name'].startswith('D04/')]
def encode(arr):return base64.b64encode(arr.tobytes()).decode()
for s,n,loc,c in a:
    v,t=s.moved(loc).tessellate(.13,.18)
    old.append(dict(name='D04/'+n.split('/')[-1],rgb=c.toTuple()[:3] if c else [.2,.21,.23], xyz=encode(np.array([a.toTuple() for a in v],dtype='<f4')),idx=encode(np.array(t,dtype='<u4'))))
html=html[:i]+json.dumps(old,separators=(',',':'))+html[j:]
if '<option value="d4">' not in html:
    html=html.replace('<select id="model">','<select id="model"><option value="d4">完整組立 · D04</option><option value="joints">承重接點 · D04</option><option value="d4u">上木框 · D04</option><option value="d4l">下木框 · D04</option>')
    html=html.replace('<span></span><button id="labels"', '<span></span><a href="D04/verification.html">受力與 CNC 核算</a><button id="labels"')
    html=html.replace("['D03','W02_LOWER'].includes(p.name)","['D03','W02_LOWER','D04/W01_UPPER','D04/W02_LOWER'].includes(p.name)")
    a1=html.index('function choose(){');b1=html.index('function scaleBy',a1)
    html=html[:a1]+'''function choose(){
 current=selector.value;
 const isNew=['d4','joints','d4u','d4l'].includes(current);
 for(const m of meshes){
  const isD4=m.name.startsWith('D04/'),name=m.name.slice(4);
  if(isNew){m.visible=isD4&&(current==='d4'||(current==='joints'&&/^(M_side|M_front_crossmember|M_rear_crossmember|UP_|LOW_|REAR_)/.test(name))||(current==='d4u'&&name==='W01_UPPER')||(current==='d4l'&&name==='W02_LOWER'));}
  else m.visible=!isD4&&(current==='upper'?m.name==='D03':current==='lower'?m.name==='W02_LOWER':m.name!=='D03');
  if(isD4&&/^(UP_|LOW_|REAR_)/.test(name))m.material.color.set(current==='joints'?0xd76a2a:0xa3aab0);
 }
 parts.position.set(-165,-166,['upper','d4u'].includes(current)?-80:['lower','d4l'].includes(current)?-19.5:-85);
 get('labels').disabled=current!=='upper';
 info.textContent={d4:'D04 首件裝配｜上框四個、下框六個 M5 承重點。',joints:'D04 金屬背襯與十個 M5 接點｜橙色為承重螺絲、壓片及墊片。',d4u:'D04 上木框｜前排從頂面鎖入，後排從背面鎖入。',d4l:'D04 下木框｜底面六個沉座配擴大墊片。',upper:'D03 影像研究｜點選 H1–H4 查看候選孔位。',lower:'D02 下木框｜舊版輪廓。',all:'D02 歷史組立｜修正後的承重接點請看 D04。'}[current];
 zoom=1;setView(['all','d4','joints'].includes(current)?'iso':'under');resize();}
'''+html[b1:]
    html=html.replace("current==='all'?475:416","['all','d4','joints'].includes(current)?475:416")
viewer.write_text(html,encoding='utf8')
