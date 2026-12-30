import bpy,bmesh,math,random,json,numpy as np,time,sys
from mathutils import Vector as V,Matrix as M
src=open('/home/claude/tent/level.py').read();exec(src[:src.index("TR={};wipe()")].replace("bpy.ops.export_scene.gltf(filepath=OUT+name","0 and bpy.ops.export_scene.gltf(filepath=OUT+name"));TR={};random.seed(11);TILE.update(pave=5,plank=2.4,stripe=3);bpy.ops.wm.read_factory_settings(use_empty=True);pi=math.pi
FONT=bpy.data.fonts.load('/home/claude/tent/ui/rye.ttf')
FARM={'bulb','rbulb','rbulb2','bulbt','sign','sign2','tree','eyes','cwhite'}
class BD(B):
    def add(s,bm2,n,*a,**k):
        if n in FARM or n.startswith('glow_'):return B.add(F,bm2,n,*a,**k)
        return B.add(s,bm2,n,*a,**k)
S,D,X,H,F=B(),BD(),B(),B(),B()      # solid / decoration / collision only / sight blocker only
T=lambda x,y,yaw=0,z=0:M.Translation((x,y,z))@M.Rotation(math.radians(yaw),4,'Z')
def text(b,s,size,m,n):      # flat letters standing up, readable from +Y local side looking to -Y  (front = -Y)
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=FONT;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=0 if n in FARM else .025;c.resolution_u=1;o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));k=bmesh.new();k.from_mesh(me);bpy.data.objects.remove(o)
    b.add(k,n,m@M.Rotation(pi/2,4,'X'))
def bulbs(b,pts,n='bulb',r=.055,m=M()):
    for p in pts:
        k=bmesh.new();bmesh.ops.create_uvsphere(k,u_segments=6,v_segments=4,radius=r);b.add(k,n,m@M.Translation(p),smooth=True)
def rng(a,b):return random.uniform(a,b)
L=dict(start=[0,-27.2],lamps=[],brk=[],man=[],signs=[],nodes=[],hides=[],track=[8.4],gate=[0,21.2,1.7],jest=[-19.6,-17,0],exit=22.9)
# ---------------- ground ----------------
D.sheet(lambda u,v:V((-34+68*u,-34+68*v,.0)),34,34,'pave',lambda u,v:(u*68/5,v*68/5))
def patch(x0,y0,x1,y1,n,z=.012):D.box(((x0+x1)/2,(y0+y1)/2,z-.05),(x1-x0,y1-y0,.1),n,0)
patch(-28.8,10,-9.5,28.8,'mud');patch(-28,-24.5,-9,-11,'mud',.014);patch(11.5,17.5,28.8,28.8,'mud',.013)
# ---------------- fence ----------------
def fence(x0,y0,x1,y1):
    n=round(math.hypot(x1-x0,y1-y0)/2.9);yaw=math.degrees(math.atan2(y1-y0,x1-x0));l=math.hypot(x1-x0,y1-y0)/n
    for i in range(n):
        k=(i+.5)/n;m=T(x0+(x1-x0)*k,y0+(y1-y0)*k,yaw);h=2.55+rng(-.08,.08);S.box((0,0,h/2),(l-.04,.05,h),'plank',.004,m@M.Rotation(rng(-.02,.02),4,'X'),rot=True)
        for z in(.5,2.0):D.box((0,.06,z),(l,.05,.12),'wood',0,m);D.box((0,-.06,z),(l,.05,.12),'wood',0,m)
        S.box((-l/2,0,1.4),(.13,.16,2.8),'wood',.01,m)
fence(-29,-29,-2.4,-29);fence(2.4,-29,29,-29);fence(29,-29,29,29);fence(29,29,-29,29);fence(-29,29,-29,-29)
# ---------------- way in (locked behind you) ----------------
for s in(-1,1):
    S.box((s*2.2,-29,2.2),(.75,.75,4.4),'red',.03);D.box((s*2.2,-29,4.5),(.95,.95,.2),'cream',.03);D.sph((s*2.2,-29,4.85),.3,'brass',seg=14);bulbs(D,[(s*2.2,-28.58,.6+.45*i) for i in range(9)],'bulb')
    m=T(s*5,-25.2,0);S.box((0,0,1.15),(1.7,1.5,2.3),'board',.02,m);S.box((0,0,2.45),(2.1,1.9,.14),'red',.03,m);D.cyl((0,0,2.95),1.35,.9,'stripe',4,.05,m@M.Rotation(pi/4,4,'Z'));D.box((-s*.86,0,1.45),(.03,.9,.7),'dark',0,m);D.box((-s*.95,0,1.0),(.3,1.1,.05),'wood',.01,m);text(D,'TICKETS',.34,m@T(-s*.88,0,-90*s,2.05),'cream')
S.box((0,-29.05,1.25),(3.7,.08,2.5),'dark',.01);[S.box((-1.6+.4*i,-28.98,1.35),(.05,.05,2.7),'metal',0) for i in range(9)]
D.box((0,-29,5.0),(5.4,.22,1.05),'dark',.03);text(D,'MOONLIGHT PARK',.56,T(0,-28.86,180,5.0),'bulb');text(D,'MOONLIGHT PARK',.56,T(0,-29.14,0,5.0),'bulb')
# ---------------- carousel : turning part is its own object ----------------
C=B();R0=4.5
C.cyl((0,0,.17),R0,.22,'plank',40);C.cyl((0,0,.20),R0+.06,.10,'red',40);C.cyl((0,0,2.6),.85,4.7,'cream',14)
for i in range(14):
    a=2*pi*i/14;m=M.Rotation(a,4,'Z');C.box((.86,0,2.2),(.05,.26,2.3),'mirror',.004,m);C.box((.88,0,3.5),(.05,.34,.14),'brass',.01,m);C.box((.88,0,1.0),(.05,.34,.14),'brass',.01,m)
def cone(u,v):
    a=u*2*pi;r=.12+(R0+.35-.12)*v;return V((r*math.cos(a),r*math.sin(a),5.75-1.35*v-.18*math.sin(pi*v)))
C.sheet(cone,48,5,'stripe',lambda u,v:(u*8,v*1.4));C.sheet(lambda u,v:V(((R0+.3)*math.cos(u*2*pi),(R0+.3)*math.sin(u*2*pi),4.38-.62*v+.10*abs(math.sin(u*2*pi*12))*v)),96,1,'red',lambda u,v:(u,v))
C.sph((0,0,5.95),.22,'brass',seg=12);bulbs(C,[((R0+.34)*math.cos(2*pi*i/36),(R0+.34)*math.sin(2*pi*i/36),4.3) for i in range(36)],'rbulb',.06)
for i in range(18):a=2*pi*i/18;C.box((0,0,0),(R0-.8,.05,.06),'wood',0,M.Rotation(a,4,'Z')@M.Translation(((R0+.9)/2,0,4.42)))
HR=[]
for i in range(12):
    a=2*pi*i/12;r=3.65 if i%2==0 else 2.35;HR.append([r,a,i]);C.cyl((r*math.cos(a),r*math.sin(a),2.35),.028,4.2,'brass',8)
NF=20
for i in range(NF):
    a=2*pi*i/NF;b_=2*pi*(i+1)/NF;p=lambda t,z:(5*math.cos(t),5*math.sin(t),z);S.box((0,0,.52),(.08,.08,1.04),'red',.01,T(5*math.cos(a),5*math.sin(a),math.degrees(a)))
    if i%NF not in(4,5):
        for z in(.5,.98):D.tube([p(a+(b_-a)*k/3,z) for k in range(4)],.028,'cream',6)
        for k in range(1,6):q=a+(b_-a)*k/6;D.tube([p(q,.08),p(q,.98)],.012,'cream',4)
X.cyl((0,0,1),5.05,2,'dark',48);H.cyl((0,0,1.5),1.0,1,'dark',20)
D.box((0,0,0),(3.4,.16,.7),'dark',.03,T(0,-5.0,0,2.75));text(D,'CAROUSEL',.5,T(0,-5.1,0,2.75),'sign');text(D,'CAROUSEL',.5,T(0,-4.9,180,2.75),'sign');[D.cyl((s*1.6,-5,1.6),.045,3.1,'red',8) for s in(-1,1)]
# the rail he runs on
for r in(7.95,8.85):D.tube([(r*math.cos(2*pi*i/96),r*math.sin(2*pi*i/96),.035) for i in range(97)],.03,'rail',5)
for i in range(64):a=2*pi*i/64;D.box((8.4,0,.012),(1.35,.16,.04),'wood',0,M.Rotation(a+rng(-.01,.01),4,'Z'))
# ---------------- switch boxes ----------------
def brk(x,y,yaw):
    m=T(x,y,yaw);S.box((0,0,.55),(.1,.1,1.1),'metal',.01,m);S.box((0,0,1.3),(.24,.52,.72),'gen',.02,m);D.box((.125,0,1.3),(.02,.42,.6),'dark',.004,m);D.box((.15,0,1.28),(.05,.1,.34),'metal',.01,m);D.tube([m@V((-.05,.1,1.6)),m@V((-.1,.12,2.2)),m@V((-.4,.3,2.8))],.02,'dark',5);a=math.radians(yaw);L['brk'].append([x,y,yaw,round(x+.75*math.cos(a),2),round(y+.75*math.sin(a),2)])
brk(0,5.28,90)
# ---------------- house of mirrors ----------------
mx0,my0,cw,NXm,NYm=14,1,2.1,6,7;MX1,MY1=mx0+cw*NXm,my0+cw*NYm;rr=random.Random(5)
vis={(0,1)};st=[(0,1)];op=set()
while st:
    c=st[-1];N=[(c[0]+a,c[1]+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if 0<=c[0]+a<NXm and 0<=c[1]+b<NYm and (c[0]+a,c[1]+b) not in vis]
    if not N:st.pop();continue
    q=rr.choice(N);vis.add(q);op.add(frozenset((c,q)));st.append(q)
nb=lambda c:[q for q in((c[0]+1,c[1]),(c[0]-1,c[1]),(c[0],c[1]+1),(c[0],c[1]-1)) if 0<=q[0]<NXm and 0<=q[1]<NYm]
for i in range(NXm):
    for j in range(NYm):
        c=(i,j);d=[q for q in nb(c) if frozenset((c,q)) in op]
        if len(d)==1:
            e=[q for q in nb(c) if q not in d];q=rr.choice(e);op.add(frozenset((c,q)))
def mwall(x0,y0,x1,y1,out=False):
    l=math.hypot(x1-x0,y1-y0);m=T((x0+x1)/2,(y0+y1)/2,math.degrees(math.atan2(y1-y0,x1-x0)));S.box((0,0,1.35),(l+.08,.10,2.7),'board' if out else 'dark',0,m)
    for s in((-1,) if out==1 else (1,) if out==2 else(-1,1)):
        D.box((0,s*.056,1.32),(l-.22,.014,2.2),'mirror',0,m)
        for z in(.17,2.47):D.box((0,s*.062,z),(l-.06,.04,.1),'brass',0,m)
        for e in(-1,1):D.box((e*(l/2-.07),s*.062,1.35),(.08,.04,2.4),'brass',0,m)
cc=lambda i,j:(mx0+cw*i,my0+cw*j)
for i in range(NXm):
    for j in range(NYm):
        x,y=cc(i,j)
        if i<NXm-1 and frozenset(((i,j),(i+1,j))) not in op:mwall(x+cw,y,x+cw,y+cw)
        if j<NYm-1 and frozenset(((i,j),(i,j+1))) not in op:mwall(x,y+cw,x+cw,y+cw)
        if i==0 and j!=1:mwall(x,y,x,y+cw,1)
        if i==NXm-1:mwall(x+cw,y,x+cw,y+cw,2)
        if j==0:mwall(x,y,x+cw,y,2)
        if j==NYm-1 and i!=2:mwall(x,y+cw,x+cw,y+cw,1)
D.box(((mx0+MX1)/2,(my0+MY1)/2,.0),(MX1-mx0,MY1-my0,.06),'plank',0);S.box(((mx0+MX1)/2,(my0+MY1)/2,2.76),(MX1-mx0+.3,MY1-my0+.3,.1),'dark',.01)
D.box((mx0-.12,(my0+MY1)/2,3.7),(.14,MY1-my0+.3,1.9),'stripe',.02);D.box((mx0-.2,my0+cw*1.5,3.75),(.1,5.2,.95),'dark',.02);text(D,'HOUSE OF',.42,T(mx0-.27,my0+cw*1.5,-90,4.02),'sign');text(D,'MIRRORS',.52,T(mx0-.27,my0+cw*1.5,-90,3.52),'sign');bulbs(D,[(mx0-.22,my0+.3+i*.7,2.82) for i in range(21)],'rbulb')
for s in(0,1):D.cyl((mx0-.12,my0+cw*(1+s),1.4),.09,2.8,'red',10)
# breaker in the deepest cell from both doors
def bfs(s):
    d={s:0};q=[s]
    for c in q:
        for n in nb(c):
            if n not in d and frozenset((c,n)) in op:d[n]=d[c]+1;q.append(n)
    return d
d1,d2=bfs((0,1)),bfs((2,NYm-1));best=max(((i,j) for i in range(3,NXm) for j in range(NYm)),key=lambda c:min(d1[c],d2[c])+.2*(d1[c]+d2[c]));print('maze',best,d1[best],d2[best])
w=[(q,a) for q,a in(((best[0]+1,best[1]),180),((best[0],best[1]+1),270),((best[0]-1,best[1]),0),((best[0],best[1]-1),90)) if frozenset((best,q)) not in op][0];cxy=(mx0+cw*(best[0]+.5),my0+cw*(best[1]+.5));a=math.radians(w[1]);brk(cxy[0]-math.cos(a)*.82,cxy[1]-math.sin(a)*.82,w[1])
mc=lambda i,j:[round(mx0+cw*(i+.5),2),round(my0+cw*(j+.5),2)]
used=[best,(0,1),(2,NYm-1),(0,0),(0,2)];far=[c for c in d1 if c not in used and d1[c]>2];rr.shuffle(far)
for c in far[:4]:L['man'].append(mc(*c)+[rr.choice((0,90,180,270))])
for c in((1,1),(4,1),(1,4),(4,5),(3,3)):x,y=mc(*c);D.sph((x,y,2.62),.1,'glow_purple',seg=10);L['lamps'].append([x,y,'purple',2.45,.45])
# ---------------- bumper cars ----------------
bx0,by0,bx1,by1=-27,-5,-14,8
D.box(((bx0+bx1)/2,(by0+by1)/2,.02),(bx1-bx0,by1-by0,.06),'metal',0);S.box(((bx0+bx1)/2,(by0+by1)/2,3.65),(bx1-bx0+1.4,by1-by0+1.4,.12),'dark',.02)
for i in range(9):D.box((bx0+(bx1-bx0)*i/8,(by0+by1)/2,3.5),(.04,by1-by0,.04),'metal',0)
for x in(bx0,(bx0+bx1)/2,bx1):
    for y in(by0,(by0+by1)/2-0,by1):
        if (x!=(bx0+bx1)/2 or y in(by0,by1)) and not (x==bx1 and y not in(by0,by1)):S.cyl((x,y,1.8),.1,3.6,'red',12);D.cyl((x,y,.3),.17,.5,'brass',12)
def rail(x0,y0,x1,y1):
    l=math.hypot(x1-x0,y1-y0);m=T((x0+x1)/2,(y0+y1)/2,math.degrees(math.atan2(y1-y0,x1-x0)));S.box((0,0,.32),(l,.16,.5),'rubber',.03,m);D.box((0,0,.62),(l,.2,.08),'yellow',.02,m)
rail(bx0,by0,bx0,by1);rail(bx1,by0,bx1,0);rail(bx1,3,bx1,by1);rail(bx0,by0,-22,by0);rail(-19,by0,bx1,by0);rail(bx0,by1,-22,by1);rail(-19,by1,bx1,by1)
D.box((bx1+.75,1.5,4.35),(.14,6.4,1.1),'dark',.02);text(D,'BUMPER CARS',.72,T(bx1+.84,1.5,90,4.35),'sign');bulbs(D,[(bx1+.75,by0-.4+i*.6,3.62) for i in range(23)],'rbulb');bulbs(D,[(bx0+i*.65,by0-.75,3.62) for i in range(21)],'rbulb')
def car(x,y,yaw,c):
    m=T(x,y,yaw,.05);S.box((0,0,.2),(1.65,1.12,.26),'rubber',.10,m)
    prof=[(.78,.0,.30),(.66,.36,.52),(.30,.46,.60)]
    S.box((.38,0,.45),(.72,.86,.34),c,.12,m);S.box((-.62,0,.62),(.22,.88,.72),c,.09,m);[S.box((-.18,s*.42,.45),(.9,.14,.36),c,.06,m) for s in(-1,1)];D.box((-.42,0,.42),(.22,.6,.4),'dark',.05,m);D.tube([m@V((.12,.0,.6)),m@V((-.05,0,.86))],.02,'metal',5);k=[m@V((-.06-.03*math.cos(q),.16*math.sin(q),.86+.12*math.cos(q))) for q in [2*pi*i/10 for i in range(11)]];D.tube(k,.018,'dark',5);D.tube([m@V((-.7,0,.8)),m@V((-.78,0,3.45))],.018,'metal',5);[D.sph((.74,s*.24,.48),.08,'cream',seg=10,m=m) for s in(-1,1)]
for p in((-24.8,-2.6,30,'red'),(-21.5,-1.2,200,'blue'),(-17.3,-2.8,80,'yellow'),(-24.2,5.9,-20,'teal'),(-20.4,4.6,120,'red'),(-16.4,5.6,260,'blue'),(-18.2,1.3,10,'teal'),(-22.9,2.4,150,'yellow')):car(*p)
brk(-26.55,.2,0);L['man']+=[[-23.2,-3.8,60],[-19.0,-3.6,120],[-22.6,6.6,-60],[-17.0,3.4,0]]
# ---------------- shooting gallery alley ----------------
def stall(x,y,yaw,k):
    m=T(x,y,yaw);w,d=3.5,2.2;S.box((0,-d/2+.03,1.35),(w,.06,2.7),'board',0,m)
    for s in(-1,1):S.box((s*(w/2-.03),-.1,1.35),(.06,d-.2,2.7),'plank',0,m);S.box((s*(w/2-.05),d/2-.05,1.4),(.1,.1,2.8),'wood',.01,m)
    S.box((0,d/2-.18,.5),(w-.1,.12,1.0),'plank',0,m);D.box((0,d/2-.15,1.03),(w,.5,.06),'wood',.015,m);D.box((0,0,2.72),(w+.1,d,.05),'dark',0,m)
    D.sheet(lambda u,v:m@V(((u-.5)*(w+.2),d/2-.1+1.0*v,2.95-.62*v+.05*math.sin(u*pi*9)*v)),18,3,'stripe',lambda u,v:(u*2,v*.6));D.sheet(lambda u,v:m@V(((u-.5)*(w+.2),d/2+.9,2.33-(.26+.08*abs(math.sin(u*pi*6)))*v)),36,1,'red',lambda u,v:(u,v))
    for z in(1.35,1.85):D.box((0,-d/2+.25,z),(w-.3,.35,.04),'wood',.005,m)
    if k%3==0:
        for i in range(5):
            for z in(1.37,1.87):
                if rng(0,1)<.75:q=m@T(-1.3+.62*i+rng(-.05,.05),-d/2+.28,rng(-20,20),z);D.sph((0,0,.13),.12,'yellow',(1.25,.7,.8),seg=9,m=q);D.sph((.13,0,.26),.07,'yellow',seg=8,m=q);D.cyl((.22,0,.26),.03,.08,'red',6,.01,q,ax='x')
    elif k%3==1:
        for i in range(6):
            for z in(1.37,1.87):
                if rng(0,1)<.7:q=m@T(-1.35+.52*i,-d/2+.28,rng(-30,30),z);D.sph((0,0,.15),.13,'pink' if i%2 else 'cream',(1,.9,1.1),seg=9,m=q);D.sph((0,.02,.36),.10,'pink' if i%2 else 'cream',seg=9,m=q);[D.sph((s*.08,.0,.45),.04,'pink' if i%2 else 'cream',seg=6,m=q) for s in(-1,1)];[D.sph((s*.035,.09,.38),.016,'dark',seg=6,m=q) for s in(-1,1)]
    else:
        for i in range(4):
            q=m@T(-1.2+.8*i,-d/2+.12,0,1.6);D.cyl((0,0,0),.30,.03,'cream',20,ax='y',m=q);D.cyl((0,.02,0),.2,.03,'red',18,ax='y',m=q);D.cyl((0,.035,0),.09,.03,'cream',12,ax='y',m=q)
        for i in range(2):D.tube([m@V((-.7+1.4*i,d/2-.1,1.1)),m@V((-.75+1.4*i,d/2+.35,1.14))],.022,'dark',6);D.box((-.7+1.4*i,d/2-.2,1.08),(.05,.4,.10),'wood',.01,m)
    bulbs(D,[(-1.6+.4*i,d/2+.92,2.36) for i in range(9)],'rbulb',.05,m)
for i in range(4):stall(11.9+3.75*i,-10.6,180,i);stall(11.9+3.75*i+.4,-20.4,0,i+1)
D.box((0,0,0),(.14,5.6,.95),'dark',.02,T(9.6,-15.5,0,4.0));text(D,'SHOOTING',.5,T(9.5,-15.5,-90,4.18),'sign');text(D,'GALLERY',.42,T(9.5,-15.5,-90,3.78),'sign');[S.cyl((9.6,-15.5+s*2.7,2),.08,4.2,'red',10) for s in(-1,1)]
brk(27.4,-15.6,180);L['man']+=[[17.6,-13.4,200],[21.6,-17.6,100],[25.6,-13.4,220]]
for p in((13.6,-15.4),(20.0,-15.8),(24.0,-16.4)):S.cyl((*p,.38),.42,.76,'wood',14);D.cyl((*p,.78),.55,.05,'red',16)
# ---------------- jester's corner ----------------
m=T(-20,-17,0);r=2.3
for i in range(8):
    a=2*pi*(i+.5)/8;S.cyl((r*math.cos(a),r*math.sin(a),1.3),.06,2.6,'teal',8,m=m)
    if i not in(0,7):
        c=2*pi*i/8+pi/4;
D.sheet(lambda u,v:m@V(((.05+2.75*v)*math.cos(u*2*pi),(.05+2.75*v)*math.sin(u*2*pi),4.0-1.35*v-.25*math.sin(pi*v))),32,5,'teal',lambda u,v:(u*6,v));D.cyl((0,0,.06),2.5,.12,'plank',24,m=m);D.sph((0,0,4.1),.16,'brass',seg=10,m=m);bulbs(D,[(2.72*math.cos(2*pi*i/20),2.72*math.sin(2*pi*i/20),2.62) for i in range(20)],'bulbt',.05,m)
for i in(2,3,4,5):a=2*pi*(i+.5)/8;b_=a+2*pi/8;D.box((0,0,.55),(1.72,.05,.7),'plank',0,m@M.Translation((r*.924*math.cos((a+b_)/2),r*.924*math.sin((a+b_)/2),0))@M.Rotation((a+b_)/2+pi/2,4,'Z'))
X.cyl((-19.6,-17,1),.45,2,'dark',12)
def bench(x,y,yaw):
    m=T(x,y,yaw);[S.box((0,-.18+.13*i,.45),(1.7,.1,.04),'wood',.008,m) for i in range(4)];[S.box((0,.27,.62+.14*i),(1.7,.03,.1),'wood',.008,m) for i in range(3)];[S.box((s*.75,.05,.45),(.06,.5,.9),'dark',.01,m) for s in(-1,1)]
def bin_(x,y):S.cyl((x,y,.45),.28,.9,'gen',14,.31);D.cyl((x,y,.93),.33,.08,'metal',14)
def crate(x,y,yaw,s=.8,z=0):
    m=T(x,y,yaw,z);S.box((0,0,s/2),(s-.05,)*3,'plank',.004,m)
    for a in(-1,1):
        for b_ in(-1,1):S.box((a*(s/2-.04),b_*(s/2-.04),s/2),(.08,.08,s),'wood',.008,m);S.box((0,a*(s/2-.04),s/2+b_*(s/2-.04)),(s,.08,.08),'wood',.008,m);S.box((a*(s/2-.04),0,s/2+b_*(s/2-.04)),(.08,s,.08),'wood',.008,m)
for a in((-11.5,-11.2,0),(-14.6,-23.2,180),(6.8,-17,90),(-5.8,-19.4,-90),(11.0,17.2,180),(-10.8,11.4,45),(12.2,-3.6,-90)):bench(*a)
for a in((-13,-11),(5.8,-22.6),(-9,-22.4),(10.4,.2),(-12.2,11.8),(8,17.6)):bin_(*a)
for a in((-26.6,-21.6,10,.9),(-25.6,-22.3,40,.8),(-26.5,-21.7,25,.7,.9),(-27,-11.5,5,.8),(16,20,20,.9),(17.1,20.4,70,.8),(16.3,20.1,50,.7,.9),(26.4,26,10,.9),(25.4,26.6,60,.8),(-12.2,26.6,15,.9),(-13.3,26.9,50,.8),(12.4,-26,20,.9),(13.6,-26.3,50,.8),(24,-26.6,5,.9)):crate(*a)
def cart(x,y,yaw,s_):
    m=T(x,y,yaw);S.box((0,0,.72),(1.6,.95,.85),'red',.03,m);D.box((0,0,1.18),(1.75,1.1,.07),'cream',.02,m);[S.cyl((s*.5,e*.5,.32),.32,.06,'brass',18,ax='y',m=m) for s in(-1,1) for e in(-1,1)];[D.cyl((s*.8,e*.45,1.8),.025,1.25,'brass',6,m=m) for s in(-1,1) for e in(-1,1)];D.sheet(lambda u,v:m@V(((u-.5)*2.0,(v-.5)*1.5,2.4+.28*math.sin(pi*v))),12,6,'stripe',lambda u,v:(u,v*.8));D.box((0,-.5,.75),(1.2,.03,.4),'cream',0,m);text(D,s_,.26,m@T(0,-.53,0,.76),'red')
cart(-6.2,-15.6,-70,'POPCORN');cart(12.6,22.6,30,'CANDY');cart(-7.6,15.8,200,'ICES')
# ---------------- big wheel ----------------
fx,fy,fr=-19.5,19.2,8.2;fz=9.6
for s in(-1,1):
    for e in(-1,1):S.tube([(fx+e*3.6,fy+s*1.5,0),(fx+e*.2,fy+s*1.1,fz)],.14,'white',8)
    D.box((fx,fy+s*1.32,2.7),(5.4,.1,.12),'white',.01)
W=B();W.cyl((0,0,0),.28,2.5,'metal',14,ax='y')
for s in(-1,1):
    for rr_ in(fr,fr*.62):W.tube([(rr_*math.cos(2*pi*i/48),s*.8,rr_*math.sin(2*pi*i/48)) for i in range(49)],.06,'white',5)
    for i in range(12):a=2*pi*i/12;W.tube([(0,s*.8,0),(fr*math.cos(a),s*.8,fr*math.sin(a))],.045,'white',4)
bulbs(W,[(fr*math.cos(2*pi*i/48),s*.9,fr*math.sin(2*pi*i/48)) for i in range(48) for s in(-1,)],'rbulb',.09)
Cb=B();Cb.sph((0,0,-1.05),.95,'red',(1,.75,.62),seg=14,fn=lambda c:V((c.x,c.y,min(c.z,.12))));Cb.sph((0,0,-.35),1.0,'yellow',(1,.8,.35),seg=14,fn=lambda c:V((c.x,c.y,max(c.z,0))));[Cb.cyl((a*.7,b_*.45,-.6),.03,1.1,'metal',6) for a in(-1,1) for b_ in(-1,1)];Cb.cyl((0,0,0),.05,1.6,'metal',6,ax='y')
for x0,y0,x1,y1 in((-24.6,16.2,-14.4,16.2),(-14.4,16.2,-14.4,22.4),(-14.4,22.4,-24.6,22.4),(-24.6,22.4,-24.6,16.2)):
    n=round(math.hypot(x1-x0,y1-y0)/1.7);yw=math.degrees(math.atan2(y1-y0,x1-x0))
    for i in range(n):
        k=(i+.5)/n;l=math.hypot(x1-x0,y1-y0)/n;q=T(x0+(x1-x0)*k,y0+(y1-y0)*k,yw);D.box((0,0,1.0),(l,.04,.05),'metal',0,q);D.box((0,0,.2),(l,.04,.05),'metal',0,q);[D.box((-l/2+l*j/6,0,.55),(.025,.025,1.1),'metal',0,q) for j in range(6)]
    X.box(((x0+x1)/2,(y0+y1)/2,.6),(math.hypot(x1-x0,y1-y0),.1,1.2),'dark',0,M() if y0==y1 else M.Translation(((x0+x1)/2,(y0+y1)/2,0))@M.Rotation(pi/2,4,'Z')@M.Translation((-(x0+x1)/2,-(y0+y1)/2,0)))
# ---------------- ghost train ----------------
gy=21.2
for s in(-1,1):S.box((s*5.35,gy,2.3),(7.3,.3,4.6),'board',.02);D.box((s*5.35,gy-.17,.25),(7.3,.08,.5),'dark',.01);S.box((s*9.1,24.4 if s<0 else 22.1,2.3),(.3,6.4 if s<0 else 1.8,4.6),'plank',.02)
S.box((9.1,26.7,2.3),(.3,1.8,4.6),'plank',.02);S.box((0,27.6,2.3),(18.4,.3,4.6),'plank',.02);D.box((0,24.4,4.6),(18.4,6.5,.14),'dark',.02);D.box((9.1,24.4,3.7),(.3,2.9,1.9),'dark',.02)
S.box((14,22.95,1.6),(9.6,.2,3.2),'dark',0);S.box((14,25.85,1.6),(9.6,.2,3.2),'dark',0);D.box((14,24.4,3.2),(9.6,3,.1),'dark',0);S.box((18.7,24.4,1.6),(.2,3,3.2),'dark',0)
D.box((0,24.4,.03),(18,6.2,.07),'plank',0);[D.box((5,24.4+s*.42,.10),(27,.06,.07),'rail',0) for s in(-1,1)];[D.box((-8+.7*i,24.4,.07),(.16,1.3,.05),'wood',0) for i in range(38)]
def face():  # a great clown face; the way in is its mouth
    z0=5.4;q=T(0,gy-.1,0,z0)
    def f(c):return V((c.x*(1+.10*math.cos(c.z*1.3)),min(c.y,.25),max(c.z,-1.30-.10*math.cos(c.x*.8))))
    D.sph((0,0,0),2.75,'cream',(1.05,.42,1.0),fn=f,seg=36,m=q)
    for s in(-1,1):
        D.sph((s*1.02,-.96,.55),.58,'dark',(1,.45,1.15),seg=18,m=q);D.sph((s*1.02,-1.14,.5),.2,'eyes',seg=14,m=q);D.sph((s*1.85,-.62,-.55),.5,'red',(1,.4,1),seg=14,m=q);D.tube([q@V((s*(.45+.28*i),-1.02+.03*i*i*.3,1.42+.16*math.sin(i*.75))) for i in range(5)],lambda t:.07*(1-.6*abs(t-.5)),'dark',6)
        for i in range(9):a=i*2.4;D.sph((s*(2.75+.35*math.cos(a)),.0+.2*math.sin(a*1.7),.3+.95*math.sin(a)),.62,'hair',seg=10,m=q)
        D.box((s*1.02,-1.07,-.05),(.12,.1,1.0),'blue',.03,q)
    D.sph((0,-1.35,-.15),.46,'red',seg=20,m=q)
    lip=[(2.15*math.cos(a),-.55-.50*math.sin(a),-1.75+.52*math.sin(a)**.6) for a in [pi*i/16 for i in range(17)]];lip=[(-2.0,-.35,-5.3)]+[(-2.05,-.45,-3.2)]+lip[::-1]+[(2.05,-.45,-3.2),(2.0,-.35,-5.3)];D.tube([q@V(p) for p in lip],.22,'red',10)
    for i in range(9):x=-1.5+.375*i;D.cyl((x,-.86+.12*x*x,-1.62-.10*x*x),.20,.85-.15*abs(x),'tooth',7,m=q@M.Translation((x,-.86+.12*x*x,-1.62-.1*x*x))@M.Rotation(pi,4,'X')@M.Translation((-x,.86-.12*x*x,1.62+.1*x*x)),r2=.02)
    S.box((-1.98,-.25,-3.6),(.3,.5,3.6),'red',.05,q);S.box((1.98,-.25,-3.6),(.3,.5,3.6),'red',.05,q)
face();S.box((0,gy+.05,3.95),(3.9,.1,1.7),'dark',.01)
for s in(-1,1):D.box((s*6.1,gy-.25,3.6),(4.6,.12,.9),'dark',.02);text(D,'GHOST' if s<0 else 'TRAIN',.72,T(s*6.1,gy-.34,0,3.6),'sign2');bulbs(D,[(s*(3.9+.45*i),gy-.3,k_) for i in range(11) for k_ in(3.05,4.15)],'rbulb2')
for s in(-1,1):
    for i in range(4):S.cyl((s*2.6,gy-1.0-1.1*i,.5),.045,1.0,'brass',8);D.sph((s*2.6,gy-1.0-1.1*i,1.03),.07,'brass',seg=8)
    D.tube([(s*2.6,gy-1.0-3.3*k/12,.92-.16*abs(math.sin(pi*k/4))) for k in range(13)],.03,'red',6)
Sh=B()   # shutter
for i in range(12):Sh.box((0,0,.13+.255*i),(3.5,.07,.25),'metal',.03)
Tr=B()   # train car, front = +X
for k in(0,-2.15):
    m=T(k,0,0);Tr.box((0,0,.42),(1.9,1.25,.25),'dark',.05,m);[Tr.box((0,s*.58,.78),(1.7,.09,.62),'red',.04,m) for s in(-1,1)];Tr.box((-.82,0,.98),(.12,1.2,1.0),'red',.04,m);Tr.box((-.62,0,.72),(.35,1.05,.35),'dark',.06,m);Tr.box((.86,0,.72),(.1,1.2,.5),'red',.04,m);[Tr.cyl((e*.6,s*.42,.22),.17,.08,'metal',14,ax='y',m=m) for e in(-1,1) for s in(-1,1)];[Tr.tube([m@V((-.7,s*.63,.9)),m@V((-.2,s*.64,.72)),m@V((.3,s*.64,.9)),m@V((.75,s*.63,.72))],.025,'yellow',5) for s in(-1,1)];Tr.tube([m@V((.55,-.5,1.12)),m@V((.55,.5,1.12))],.03,'brass',6)
Tr.sph((1.0,0,.85),.42,'cream',(.6,1,1),seg=20);[Tr.sph((1.19,s*.16,.95),.075,'eyes',seg=10) for s in(-1,1)];Tr.sph((1.27,0,.82),.08,'red',seg=10)
X.box((0,24.4,.6),(4.6,1.3,1.2),'dark',0);X.box((9.2,24.4,1),(.2,3,2),'dark',0)
L['man']+=[[-5.8,17.4,-60],[6.4,16.8,240],[3.4,-19.6,120],[-9.8,-9.8,30]]
# ---------------- street lamps, strings, coaster ----------------
def lamp(x,y,c,yaw=0,z=3.5):
    m=T(x,y,yaw);S.cyl((0,0,z/2),.05,z,'dark',10,.035,m);D.cyl((0,0,.25),.11,.5,'dark',10,.07,m);D.tube([m@V((0,0,z-.05)),m@V((.12,0,z+.28)),m@V((.45,0,z+.38)),m@V((.66,0,z+.2))],.025,'dark',6);D.cyl((.66,0,z+.12),.2,.14,'dark',12,.07,m);k=m@V((.66,0,z-.02));D.sph(k,.13,'glow_'+c if c!='dead' else 'cream',seg=12)
    if c!='dead':L['lamps'].append([round(k.x,2),round(k.y,2),c,round(k.z,2),1])
for a in((3.6,-22,'warm',180),(-3.6,-13.6,'warm',0),(10.8,-7.0,'green',160),(-11.2,-6.9,'dead',30),(-11.6,9.6,'warm',-40),(10.6,11.6,'dead',200),(11.6,18.8,'green',-110),(-24.5,-12.6,'teal',-60),(-11,-20.4,'warm',120),(28.2,-15.4,'red',-140),(23.5,20.2,'warm',-20),(-27.6,12.5,'green',0),(-3.6,18.2,'red',-90),(3.6,18.2,'red',-90),(8.0,-26.4,'dead',120),(13.2,.2,'warm',180),(-13.0,-6.6,'warm',150)):lamp(*a)
L['lamps'].append([0,-28,'warm',4.6,.8]);L['lamps'].append([-20,-17,'teal',2.7,1.3]);L['lamps'].append([18.5,-15.5,'warm',2.6,.35]);L['lamps'].append([-20.5,1.5,'green',3.2,.55]);L['lamps'].append([0,24.4,'red',3.8,.7])
def string(a,b_,n=12,sag=.9):
    a,b_=V(a),V(b_);p=lambda k:a.lerp(b_,k)-V((0,0,sag*4*k*(1-k)));D.tube([p(i/10) for i in range(11)],.012,'dark',3);bulbs(D,[p((i+.5)/n)-V((0,0,.08)) for i in range(n) if rng(0,1)<.8],'bulb',.045)
for a in(((3.6,-22,3.7),(-3.6,-13.6,3.7)),((-3.6,-13.6,3.7),(-13.0,-6.6,3.7)),((3.6,-22,3.7),(9.6,-18.2,4)),((-3.6,-13.6,3.7),(10.8,-7,3.7)),((10.8,-7,3.7),(14,1,4.3)),((-11.6,9.6,3.7),(-3.6,18.2,3.7)),((10.6,11.6,3.7),(3.6,18.2,3.7)),((-2.2,-29,4.6),(-11,-20.4,3.7)),((2.2,-29,4.6),(3.6,-22,3.7))):string(*a)
cp=[(33+3*math.sin(i*.5),-34+i*1.7,5.5+3.6*math.sin(i*.42)+2.2*math.sin(i*.93+1)) for i in range(42)]+[(33-4*(i+1),37+1.5*math.sin(i*.6),6+4*math.sin(i*.55+.5)) for i in range(16)]
for s in(-.45,.45):D.tube([(p[0]+(s if i<42 else 0),p[1]+(0 if i<42 else s),p[2]) for i,p in enumerate(cp)],.09,'cwhite',5)
for i,p in enumerate(cp):
    if i%2==0:
        for s in(-1.1,1.1):D.box((p[0]+(s if i<42 else 0),p[1]+(0 if i<42 else s),p[2]/2),(.12,.12,p[2]),'cwhite',0)
        for z in range(2,int(p[2]),2):D.box((p[0],p[1],z),(2.3,.08,.08) if i<42 else(.08,2.3,.08),'cwhite',0)
    D.box((p[0],p[1],p[2]-.05),(1.2,.12,.06) if i<42 else(.12,1.2,.06),'cwhite',0)
for i in range(26):   # bare trees beyond the fence
    a=rng(0,2*pi);r=rng(43,52);x,y=max(-47,min(47,r*math.cos(a)*1.0)),max(-47,min(47,r*math.sin(a)));h=rng(6,11);D.tube([(x,y,0),(x+rng(-.4,.4),y+rng(-.4,.4),h*.5),(x+rng(-1,1),y+rng(-1,1),h)],lambda t:.25*(1-.85*t),'tree',5)
    for k in range(7):z=h*rng(.4,.9);q=rng(0,2*pi);D.tube([(x,y,z),(x+1.3*math.cos(q),y+1.3*math.sin(q),z+.9),(x+2.4*math.cos(q+.3),y+2.4*math.sin(q+.3),z+2.2)],lambda t:.08*(1-.8*t),'tree',3)
L['horses']=HR;L['ferris']=[fx,fy,fz,fr];L['train']=[.9,24.4]
L['nodes']=[[0,-23],[0,-11],[11,-3],[11,9],[0,11],[-11,11],[-12,-9],[-18,-13],[14,-15.6],[23,-15.2],[0,18],[14,18.4],[-12,2],[-27,24],[24,23],[6,-24]]
OUT='/home/claude/tent/web/pk/'
for b,n in((S,'solid'),(D,'deco'),(X,'xnav'),(H,'xsight'),(F,'far'),(C,'carousel'),(W,'ferris'),(Cb,'cabin'),(Sh,'shutter'),(Tr,'train')):b.save(n)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'parts.blend');json.dump(L,open('L.json','w'));print(TR,sum(TR.values()))
