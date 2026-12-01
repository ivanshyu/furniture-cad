"""R02 exterior surfaces. Coordinates in mm, assembly X/Y/Z. Executed by build.py."""
def silhouette(x,segments):
    edges=[];pt=segments[0];start=pt
    def vec(p):return V(x,*p)
    for item in segments[1:]:
        if len(item)==2:
            edges.append(P.makeLine(vec(pt),vec(item)));pt=item
        else:
            a,b,c=item;curve=P.BezierCurve();curve.setPoles([vec(v) for v in (pt,a,b,c)])
            edges.append(curve.toShape());pt=c
    if pt!=start:edges.append(P.makeLine(vec(pt),vec(start)))
    return P.Face(P.Wire(edges))
# Align outer contours and side window independently to manual side elevation.
outer=[(9,20),(409,20),(409,255),((409,282),(386,300),(352,329)),((330,348),(323,352.5),(306,352.5)),(116,352.5),((110,352.5),(107,350),(107,344)),(107,188),(48,175),((20,169),(9,149),(9,116)),(9,20)]
window=[(114,190),(114,311),((114,317),(119,319),(126,316)),(233,286),((249,282),(262,263),(268,244)),((271,232),(266,228),(255,225)),(114,190)]
lower=[(69,20),(405.5,20),(405.5,206),(116,139),((100,136),(90,128),(87,111)),(69,20)]
crown=[(139,350.8),(307,350.8),((325,350.8),(335,342),(350,330)),(382,303),((396,291),(404,278),(405,265)),(326,246),((307,241),(297,248),(290,264)),((280,289),(264,303),(240,311)),(151,335),((142,338),(139,342),(139,350.8))]
def sampled(start,commands):
    pts=[start]
    for a,b,c in commands:
        p=pts[-1]
        for j in range(1,13):
            t=j/12;u=1-t
            pts.append(tuple(u**3*p[h]+3*u*u*t*a[h]+3*u*t*t*b[h]+t**3*c[h] for h in (0,1)))
    return pts
def side_ribbon(x,a,t):
    # A thin strip normal to its centreline, milled in the YZ face.
    offsets=[]
    for i,(y,z) in enumerate(a):
        p=a[max(i-1,0)];q=a[min(i+1,len(a)-1)];dy=q[0]-p[0];dz=q[1]-p[1];l=hypot(dy,dz)
        offsets.append((-dz*t/l,dy*t/l))
    return side(x,2,[(p[0]+n[0],p[1]+n[1]) for p,n in zip(a,offsets)]+[(p[0]-n[0],p[1]-n[1]) for p,n in reversed(list(zip(a,offsets)))])
for tag,sg in [('L',-1),('R',1)]:
    def side_solid(contour,x1,x2):return silhouette(sg*x1,contour).extrude(V(sg*(x2-x1),0,0))
    frame=side_solid(outer,230,243.75).cut(side_solid(window,229,245))
    # Side detail is cut into exposed metal, not drawn on wood.
    outside=242.75 if sg==1 else -244.75
    for k in range(5):
        d=6*k
        lane=sampled((22+d,19),[((26+d,57),(31+d,97),(34+d,116)),((37+d,139),(47+d,153-d*.40),(65+d,158-d*.45)),((162,181-d*.50),(298,211-d*.75),(411,239-d*.85))])
        frame=frame.cut(side_ribbon(outside,lane,.86))
    for k in range(4):
        d=6*k
        lane=sampled((112+d,353),[((112+d,329+d*.4),(120+d,319+d*.60),(137+d,315+d*.65)),((167,307+d*.65),(211,296+d*.65),(236,289+d*.65)),((261,282+d*.65),(273,263+d*.65),(282,244+d*.65)),((294,224+d*.8),(308,221+d*.8),(327,226+d*.85)),((357,233+d*.85),(379,239+d*.85),(410,246+d*.85))])
        frame=frame.cut(side_ribbon(outside,lane,.9))
    add('S01_'+tag+'_FlowFrame',frame,edge)
    for name,shape in [('Lower',lower),('Crown',crown)]:
        add('W02_'+tag+'_'+name,side_solid(shape,243.75,246.75),wood)
    # Side screen: herringbone blank trimmed by the actual rounded window.
    sc=slots(0,108,278,182,323,5,27,3,1.4)
    sc.rotate(V(),V(0,0,1),90);sc.translate(V(sg*230 if sg>0 else sg*230+2,0,0))
    sc=sc.common(side_solid(window,226,231))
    add('G05_'+tag+'_SideScreen',sc)
