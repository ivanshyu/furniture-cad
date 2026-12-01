"""Transparent hand-model screens. Units N, mm, MPa; NOT a load rating or FEA."""
import json,math
from pathlib import Path
p=Path(__file__).resolve().parent
v=json.loads((p/'verification.json').read_text())
g=9.81; total=50; W=total*g; E=70000
def beam(span,b,h,knockdown,force):
    I=knockdown*b*h**3/12
    return dict(L=span,b=b,h=h,effective_I=I,P=force,stress=force*span*h/(8*I),deflection=force*span**3/(48*E*I),limit=span/400)
model={
'cross':beam(404,30,30,.65,2*W),
'runner':beam(310,28,30,.55,2*W),
'plate_strip':beam(160,60,10,.75,2*12.5*g)}
for k,a in model.items():assert a['stress']<80 and a['deflection']<a['limit'],(k,a)
bare=v['est_bare_kg'];cg=v['est_cg'];margin=min(216-45,150-55,365-260)
def stable(m,margin):
    return dict(m=m,min_lever=margin,tip_ratio=m*g*margin/(50*352.5),slide_mu_necessary=50/(m*g),push_limit_with_1_5_margin=m*g*margin/(352.5*1.5))
data=dict(beam=model,bare=stable(bare,min(216-abs(cg[0]),cg[1]-55,365-cg[1])),full=stable(50,margin),gross_budget_less_bare=50-bare,one_foot_proof_N=2*W,foot_pad_pressure_MPa=2*W/(math.pi*(21**2-6**2)),single_M6_thread_shear_MPa=2*W/20.1,rail_bearing_MPa=2*W/(6*14),load_case='2g global screen; static indoor only')
(p/'mechanics.json').write_text(json.dumps(data,indent=2))
print(json.dumps(data,indent=2))
