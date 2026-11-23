"""Linear rigid fastener-group screening. N, mm. Exhaustive gravity directions via SVD."""
from pathlib import Path
import numpy as np, itertools, csv,json,math
P=Path(__file__).resolve().parent
F=20*9.80665*2
cg=list(itertools.product((125,205),(96,236),(50,120)))
def skew(r):
    x,y,z=r
    return np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
def directions():
    for n in itertools.product((-1,0,1),repeat=3):
        if any(n):yield np.array(n)/np.linalg.norm(n)
def evaluate(name,pts,axes,roles):
    pts=np.array(pts);origin=pts.mean(0);r=pts-origin
    # Reference length scales rotation columns for numerical conditioning.
    A=np.vstack([np.c_[np.eye(3),-skew(x)/150] for x in r])
    cases=list(directions());by_pose=np.zeros((len(cases),2));peaks={}
    for ratio in (.25,1.,4.):
      for rel in itertools.product((.5,2.),repeat=len(pts)):
        k=np.zeros((3*len(pts),)*2)
        for i,axis in enumerate(axes):k[3*i:3*i+3,3*i:3*i+3]=rel[i]*(np.eye(3)+(ratio-1)*np.outer(axis,axis))
        G=k@A@np.linalg.inv(A.T@k@A)
        for c in cg:
          B=(G@np.vstack((np.eye(3),skew(c-origin)/150))*F).reshape(-1,3,3)
          assert np.allclose(B.sum(axis=0),F*np.eye(3),rtol=1e-9,atol=1e-7)
          assert np.allclose(sum(skew(rj)@bj for rj,bj in zip(r,B)),F*skew(c-origin),atol=1e-6)
          for i,(b,a) in enumerate(zip(B,axes)):
            ax=a@b;sh=b-np.outer(a,ax)
            for mode,mat in [('axial',ax[None,:]),('shear',sh),('total',b)]:
                _,sv,V=np.linalg.svd(mat,full_matrices=False);key=roles[i]+'_'+mode
                if key not in peaks or sv[0]>peaks[key]['N']:
                    peaks[key]=dict(N=round(float(sv[0]),4),xyz=pts[i].tolist(),gravity=V[0].round(4).tolist(),CG=c,k=list(rel),ratio=ratio)
            dirs=np.array(cases).T
            by_pose[:,0]=np.maximum(by_pose[:,0],abs(ax@dirs));by_pose[:,1]=np.maximum(by_pose[:,1],np.linalg.norm(sh@dirs,axis=0))
    with (P/(name+'-26方向.csv')).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['gx','gy','gz','max_abs_axial_N','max_shear_N'])
        for v,row in zip(cases,by_pose):w.writerow([*np.round(v,5),*np.round(row,2)])
    return peaks
U=[(63,35,88),(267,35,88),(62,317,82.5),(268,317,82.5)]
L=[(x,y,39) for x,y in itertools.product((13,317),(59,173,289))]
u=evaluate('上框',U,[np.array(a) for a in [(0,0,1)]*2+[(0,1,0)]*2],['front']*2+['rear']*2)
l=evaluate('下框',L,[np.array([0,0,1])]*6,['lower']*6)
results={**u,**l}
(P/'方向包絡.json').write_text(json.dumps(results,indent=2),encoding='utf8')
print([(k,v['N']) for k,v in results.items()])
