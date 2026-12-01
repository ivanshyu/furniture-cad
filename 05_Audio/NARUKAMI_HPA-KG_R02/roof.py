"""Planar section booleans generate connected ripple contours, not six engraved circles."""
centres=[(-154,187.5),(-44.5,187.5),(44.5,187.5),(154,187.5),(-100,237.5),(100,237.5)]
Z=352.5
top=box(-230,110,343.5,460,203,9)
# Smooth flared entry. Revolved quarter-like Bezier with a vertical through bore.
def flare(x,y,r):
    def v(rad,z):return V(x+rad,y,z)
    c=P.BezierCurve();c.setPoles([v(r,344),v(r,349.5),v(r+3.2,Z),v(r+7,Z)])
    edges=[P.makeLine(v(0,341),v(r,341)),P.makeLine(v(r,341),v(r,344)),c.toShape(),P.makeLine(v(r+7,Z),v(r+7,354)),P.makeLine(v(r+7,354),v(0,354)),P.makeLine(v(0,354),v(0,341))]
    return P.Face(P.Wire(edges)).revolve(V(x,y,0),V(0,0,1),360)
for j,(x,y) in enumerate(centres):
    r=23 if j in (1,2) else 21.5
    top=top.cut(flare(x,y,r))
    # Below each opening: actual parallel bars, clipped to aperture, not a dark disk.
    bars=[box(x-r-1,y+i-.7,341,2*r+2,1.4,2.5) for i in range(-20,21,5)]
    bars.append(box(x-.85,y-r,341,1.7,2*r,2.5))
    grill=P.makeCompound(bars[:-1]).fuse(bars[-1]).common(cyl(x,y,341,r+1,2.5))
    add('T%02i_ThroatGrille'%j,grill,dark)
def region(k,shrink):
    # Union of a straight bank and round islands: overlapping outlines disappear.
    y=248+5.8*k+shrink
    bank=box(-260,y,351.35,520,110,2)
    disks=[]
    for i,(x,cy) in enumerate(centres):
        last=4 if i in (1,2) else 3
        if k<=last:
            rad=(31.5 if i in (1,2) else 29.4)+5.7*k-shrink
            disks.append(cyl(x,cy,351.35,rad,2))
    return bank.multiFuse(disks).removeSplitter() if disks else bank
for k in range(9):
    trench=region(k,0).cut(region(k,1.6))
    top=top.cut(trench)
add('M05_Top_Waterscape',top,edge)
# Narrow extensions carry exactly the same transverse bands to the side frame.
for tag,x in [('L',-243.75),('R',230)]:
    ob=next(o for o,_ in parts if o.Name=='S01_'+tag+'_FlowFrame')
    outside=242.75 if tag=='R' else -244.75
    # Exterior seam blend behind each separate wooden crown. Its hidden course
    # is a design choice; visible ends match the top and side relief.
    for k in range(9):
        y=248+5.8*k
        ob.Shape=ob.Shape.cut(box(x-.01,y,351.35,13.77,1.6,2))
        if k<4:
            finish=(327,226+6*k*.85)
        else:
            # Exactly on the lower cubic lane at parameter t=0.75.
            h=6*(k-4); t=.75; u=1-t
            pp=[(65+h,158-h*.45),(162,181-h*.5),(298,211-h*.75),(411,239-h*.85)]
            finish=tuple(sum(w*p[d] for w,p in zip([u**3,3*u*u*t,3*u*t*t,t**3],pp)) for d in (0,1))
        path=sampled((y+.8,354),[((y+.8,327),(finish[0]-15,finish[1]+17),finish)])
        ob.Shape=ob.Shape.cut(side_ribbon(outside,path,.8))
    assert ob.Shape.isValid()
# Lowered rear platform with four banks of real through-slots.
shelf=box(-230,315,250,460,94,3)
holes=[]
for mid,ncol,nrow in [(-181,4,5),(-77,5,13),(77,5,13),(181,4,5)]:
    for a in range(ncol):
        for b in range(nrow):
            holes.append(box(mid+(a-(ncol-1)/2)*19-7.3,347+(b-(nrow-1)/2)*4.4,249,14.6,2.3,6))
shelf=shelf.cut(P.makeCompound(holes))
add('M08_Rear_VentedShelf',shelf)
