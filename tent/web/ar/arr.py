import bpy,bmesh,math,random,json,ast,numpy as np
from mathutils import Vector as V,Matrix as M
src=open('/home/claude/tent/level.py').read();exec(src[:src.index("TR={};wipe()")].replace("bpy.ops.export_scene.gltf(filepath=OUT+name","0 and bpy.ops.export_scene.gltf(filepath=OUT+name"));TR={};random.seed(27);TILE.update(pave=5,plank=2.4,stripe=3,mud=3.5);bpy.ops.wm.read_factory_settings(use_empty=True);pi=math.pi
FONT=bpy.data.fonts.load('/home/claude/tent/ui/rye.ttf')
FARM={'bulb','rbulb','sign','tree','eyes','cwhite','screen','exitg'}
class BD(B):
    def add(s,bm2,n,*a,**k):return B.add(F if n in FARM or n.startswith('glow_') else s,bm2,n,*a,**k)
F=B();S,D,X=BD(),BD(),B();T=lambda x,y,yaw=0,z=0:M.Translation((x,y,z))@M.Rotation(math.radians(yaw),4,'Z');rng=lambda a,b:random.uniform(a,b)
L=dict(start=[1.75,-31.6],lamps=[],hides=[],nodes=[],cars=[],notes=[],roofs=[],gate=[0,-17,1.75],gate2=[0,17.6,1.6],balloons=[])
def take(f,names):
    t=open(f).read();a=ast.parse(t);ls=t.split('\n')
    for n in a.body:
        if isinstance(n,ast.FunctionDef) and n.name in names:exec('\n'.join(ls[n.lineno-1:n.end_lineno]),globals())
take('../pk/park.py',['text','bulbs','fence','stall','bench','bin_','crate','cart','lamp','string']);take('../lb/lab.py',['locker','barrel','gen','shelf','desk'])
# ---------------- ground ----------------
D.sheet(lambda u,v:V((-36+72*u,-46+86*v,0)),36,43,'mud',lambda u,v:(u*72/3.5,v*86/3.5))
def patch(x0,y0,x1,y1,n,z=.012):D.box(((x0+x1)/2,(y0+y1)/2,z-.05),(x1-x0,y1-y0,.1),n,0)
patch(-3.2,-46,3.2,-17,'pave');patch(-7,-17,7,17.4,'pave',.014);patch(-12,-23.5,12,-17,'pave',.010);patch(7,-1,12,5,'pave',.011);patch(-13,-1,-7,4.6,'pave',.011)
# ---------------- edges ----------------
fence(12.5,16,10.2,21);fence(-10.2,21,-12.5,16);fence(-26,-17,-2.2,-17);fence(2.2,-17,26,-17);fence(26,-17,26,16);fence(-26,16,-26,-17);fence(-26,16,-12.5,16);fence(12.5,16,26,16)
for x0,y0,x1,y1 in((-24,-38,-3.6,-38),(3.6,-38,24,-38),(24,-38,24,-17),(-24,-17,-24,-38)):
    n=round(math.hypot(x1-x0,y1-y0)/2.6);yaw=math.degrees(math.atan2(y1-y0,x1-x0))
    for i in range(n):
        k=(i+.5)/n;l=math.hypot(x1-x0,y1-y0)/n;q=T(x0+(x1-x0)*k,y0+(y1-y0)*k,yaw);D.cyl((-l/2,0,.6),.05,1.25,'wood',6,m=q);[D.tube([q@V((-l/2,0,z)),q@V((0,0,z-.05)),q@V((l/2,0,z))],.01,'dark',3) for z in(.4,.75,1.1)]
    X.box((0,0,1),(math.hypot(x1-x0,y1-y0),.3,2),'dark',0,T((x0+x1)/2,(y0+y1)/2,yaw))
X.box((0,-38,1),(8,.3,2),'dark',0);[D.box((x,-38,.55),(1.9,.08,.22),'yellow' if x else 'red',.01,T(0,0,0)) for x in(-2,0,2)];[S.box((x,-38,.4),(.1,.5,.8),'wood',.01) for x in(-2.7,-1,1,2.7)]
# ---------------- parking ground ----------------
L['cars']=[[0,-32,90,1],[-9,-30,82,0],[-14.5,-25.5,104,0],[9,-28.5,64,0],[16,-31,95,0],[17.4,-21.4,8,0],[-19.5,-20.2,172,0]]
for x,y,a,_ in L['cars']:X.box((0,0,.7),(4.2,1.7,1.4),'dark',0,T(x,y,a))
m=T(-20.5,-31.5,84);S.box((0,0,1.75),(8.4,2.4,2.5),'blue',.18,m);S.box((0,0,.55),(8.2,2.3,.4),'dark',.05,m);D.box((0,0,2.95),(8.0,2.2,.2),'cream',.09,m)
for i in range(6):
    for s in(-1,1):D.box((-3.2+1.25*i,s*1.21,2.15),(1.05,.03,.8),'glassd',.02,m)
D.box((4.21,0,2.1),(.03,2.0,1.0),'glassd',.02,m);[S.cyl((e*2.7,s*1.05,.45),.45,.3,'rubber',16,ax='y',m=m) for e in(-1,1) for s in(-1,1)];[text(D,'SHANTI TRAVELS',.42,m@T(0,s*1.23,0 if s<0 else 180,1.35),'cream') for s in(-1,1)]
for p in((-6,-19.4),(5.6,-19.0),(-10.5,-35),(11.5,-35.5)):bin_(*p)
S.box((-6.6,-18.2,1.55),(2.6,.12,2.0),'wood',.02);[S.box((-6.6+s*1.25,-18.2,1.3),(.12,.16,2.6),'wood',.01) for s in(-1,1)];D.box((-6.6,-18.27,1.6),(2.2,.02,1.75),'cream',0)
for t_,z,s,c in(('THE GREAT 27TH',2.28,.24,'red'),('LAST PERFORMANCE',2.0,.17,'dark'),('19 AUGUST 1999',1.66,.25,'red'),('8:27 PM',1.38,.17,'dark'),('NOBODY LEAVES EARLY',1.02,.14,'dark')):text(D,t_,s,T(-6.6,-18.29,0,z),c)
def lamp2(x,y,c,yaw=0,z=4.6):lamp(x,y,c,yaw,z)
lamp2(12.5,-20.2,'warm',180);lamp2(-3.6,-22.5,'warm',0);lamp2(-15,-30,'dead',20)
# ---------------- the gate ----------------
for s in(-1,1):S.box((s*2.35,-17,2.5),(1.0,1.0,5.0),'red',.04);D.box((s*2.35,-17,5.1),(1.25,1.25,.25),'cream',.03);D.sph((s*2.35,-17,5.5),.34,'brass',seg=14);bulbs(D,[(s*2.35+q,-17.53,.6+.5*i) for i in range(9) for q in(-.32,.32)],'rbulb')
D.box((0,-17,6.1),(7.4,.3,1.5),'dark',.05);[text(D,'THE 27TH CIRCUS',.78,T(0,-17+s*.18,0 if s<0 else 180,6.12),'sign') for s in(-1,1)];bulbs(D,[(-3.5+.5*i,-17.2,z) for i in range(15) for z in(5.42,6.78)],'rbulb')
def booth(x,y,s):
    m=T(x,y,0);S.box((0,0,1.15),(1.8,1.6,2.3),'board',.02,m);S.box((0,0,2.45),(2.2,2.0,.14),'red',.03,m);D.cyl((0,0,2.95),1.4,.9,'stripe',4,.05,m@M.Rotation(pi/4,4,'Z'));D.box((-s*.91,0,1.45),(.03,1.0,.7),'dark',0,m);D.box((-s*1.0,0,1.0),(.32,1.2,.05),'wood',.01,m);text(D,'TICKETS',.34,m@T(-s*.93,0,-90*s,2.05),'cream')
booth(4.6,-14.6,1);booth(-4.6,-14.6,-1)
# ---------------- midway ----------------
for i,y in enumerate((-9.6,-5.7,-1.8)):stall(-7.8,y,-90,i);stall(7.8,y,90,i+1)
cart(-3.6,-8.0,75,'POPCORN');cart(3.4,1.8,-100,'CANDY');bench(-5.4,3.6,90);bench(5.6,7.8,-90);bin_(-5.2,.6);bin_(4.9,-12.6);bin_(5.4,5.2)
for a in((-4.6,-11.8,'warm',0),(4.4,-3.6,'dead',180),(-4.2,5.0,'green',0),(5.6,11.6,'red',180),(-12.4,-6,'dead',90),(-14.4,7.6,'teal',-60),(14.8,-9.4,'green',150),(-20.6,-10.8,'warm',30)):lamp(*a)
for a in(((-4.6,-11.8,3.7),(4.4,-3.6,3.7)),((4.4,-3.6,3.7),(-4.2,5,3.7)),((-4.2,5,3.7),(5.6,11.6,3.7)),((-2.3,-17,4.9),(-4.6,-11.8,3.7)),((2.3,-17,4.9),(4.4,-3.6,3.7)),((-4.2,5,3.7),(-14.4,7.6,3.7))):string(*a)
# strength test machine and a broken ride
S.box((-10.5,9.4,.3),(1.4,1.2,.6),'red',.04);S.box((-10.5,9.9,2.6),(.5,.12,4.4),'cream',.02);D.sph((-10.5,9.86,4.95),.24,'brass',seg=14);text(D,'STRONG',.2,T(-10.5,9.82,0,4.3),'red')
S.cyl((11.6,10.6,.25),2.2,.5,'dark',24);S.cyl((11.6,10.6,1.3),.35,2.2,'yellow',14)
for i in range(5):
    a=2*pi*i/5+.3;p=(11.6+1.5*math.cos(a),10.6+1.5*math.sin(a));S.cyl((*p,.85),.55,.62,('teal','red','blue','yellow','pink')[i],16,.66);D.cyl((*p,1.18),.70,.06,'cream',16)
# ---------------- caravans ----------------
def caravan(x,y,yaw,c,op=False):
    m=T(x,y,yaw);w,d,h=6.6,3.0,2.6
    if not op:S.box((0,0,1.75),(w,2.4,2.3),c,.16,m);D.box((0,0,2.95),(w+.2,2.6,.16),'cream',.06,m);[D.box((e,s*1.21,1.95),(.9,.03,.7),'glassd',.02,m) for e in(-1.9,1.9) for s in(-1,1)];D.box((0,-1.215,1.6),(.8,.03,1.7),'wood',.02,m);[S.cyl((e*1.9,s*1.0,.38),.38,.2,'rubber',14,ax='y',m=m) for e in(-1,1) for s in(-1,1)];return m
    S.box((0,d/2,h/2),(w,.1,h),c,.01,m);S.box((-w/2,0,h/2),(.1,d,h),c,.01,m);S.box((w/2,0,h/2),(.1,d,h),c,.01,m)
    S.box((-w/2+1.5,-d/2,h/2),(3.0,.1,h),c,.01,m);S.box((w/2-1.1,-d/2,h/2),(2.2,.1,h),c,.01,m);S.box((.4,-d/2,2.4),(1.5,.1,.42),c,.01,m);D.box((0,0,h+.06),(w+.3,d+.3,.14),'cream',.05,m);D.box((0,0,.03),(w,d,.05),'plank',0,m)
    D.box((0,d/2-.06,1.3),(w-.1,.02,2.5),'plank',0,m);D.box((-w/2+.06,0,1.3),(.02,d-.1,2.5),'plank',0,m);D.box((w/2-.06,0,1.3),(.02,d-.1,2.5),'plank',0,m)
    S.box((2.4,1.0,.38),(1.7,.85,.4),'wood',.02,m);D.box((2.4,1.0,.64),(1.65,.8,.16),'stripe',.05,m);D.box((3.0,1.0,.76),(.4,.6,.14),'cream',.05,m)
    S.box((-1.4,1.1,.76),(1.7,.55,.05),'wood',.01,m);[S.box((-1.4+e*.78,1.1,.37),(.06,.5,.74),'wood',0,m) for e in(-1,1)];D.box((-1.4,1.40,1.55),(1.3,.04,.95),'mirror',.01,m);bulbs(D,[(-1.4+s*.72,1.36,1.15+.2*i) for s in(-1,1) for i in range(5)],'bulb',.04,m);[D.cyl((-1.9+.18*i,1.05,.84),.035,.12,('red','cream','blue','pink')[i%4],8,m=m) for i in range(5)]
    for i in range(6):D.box((-.1+.23*i,1.36,1.35),(.18,.16,1.0),('red','yellow','teal','cream','blue','stripe')[i],.03,m)
    D.tube([m@V((-.3,1.34,1.9)),m@V((1.3,1.34,1.9))],.015,'metal',5);D.box((-.4,-.1,.06),(2.4,1.4,.01),'rug',0,m);return m
m=caravan(-18,1.6,0,'red',True);L['roofs'].append([-21.4,.0,-14.6,3.2]);L['lamps'].append([-18.6,1.8,'warm',2.3,.42]);locker(-20.7,.65,0)
caravan(-19.5,10.2,-20,'teal');caravan(-20.2,-7.2,82,'yellow')
# ---------------- cages ----------------
def cage(x,y,yaw,op=False):
    m=T(x,y,yaw);w,d,h=2.8,2.1,2.3;S.box((0,0,.1),(w,d,.2) if not op else(w,d,.05),'plank',.01,m);D.box((0,0,h),(w+.1,d+.1,.12),'red',.02,m);
    for i in range(14):
        for s in(-1,1):S.cyl((-w/2+w*i/13,s*d/2,h/2),.02,h,'metal',6,m=m)
    for i in range(10):
        S.cyl((-w/2,-d/2+d*i/9,h/2),.02,h,'metal',6,m=m)
        if not op or not 2<=i<=6:S.cyl((w/2,-d/2+d*i/9,h/2),.02,h,'metal',6,m=m)
    [S.box((a*w/2,b*d/2,h/2),(.09,.09,h),'red',.01,m) for a in(-1,1) for b in(-1,1)];return m
cage(-23.6,12.6,-20);cage(-9.4,13.4,-90,True);cage(-13.6,13.6,-80);L['fuel']=[-9.4,13.9,.02]
# ---------------- generator shed ----------------
x0,y0,x1,y1=13,-3,24,8;H=3.8
def pw(x,y,w,yaw,z0=0,h=H):S.box((0,0,z0+h/2),(w,.12,h),'plank',0,T(x,y,yaw),rot=True)
pw((x0+x1)/2,y0,x1-x0,0);pw((x0+x1)/2,y1,x1-x0,0);pw(x1,(y0+y1)/2,y1-y0,90);pw(x0,-.9,4.2,90);pw(x0,5.4,5.2,90);pw(x0,2.0,1.6,90,2.3,H-2.3)
[S.box((x0,2+s*.86,1.15),(.24,.14,2.3),'wood',.01) for s in(-1,1)];D.box((x0-.1,2,2.75),(.06,2.6,.5),'dark',.02);text(D,'POWER HOUSE',.27,T(x0-.14,2,-90,2.75),'cream');D.box(((x0+x1)/2,(y0+y1)/2,.015),(x1-x0,y1-y0,.03),'conc',0)
for i in range(5):
    x=x0+1.1+2.2*i;D.box((x,(y0+y1)/2,H-.35),(.16,y1-y0,.2),'wood',.01);D.box((0,0,0),(.1,5.6,.12),'wood',0,T(x,(y0+y1)/2+2.75,0,H+.35)@M.Rotation(-.28,4,'X'));D.box((0,0,0),(.1,5.6,.12),'wood',0,T(x,(y0+y1)/2-2.75,0,H+.35)@M.Rotation(.28,4,'X'))
for s in(-1,1):
    for i in range(6):
        if s==1 and i==3:continue   # she comes and goes through this hole
        D.box((0,0,0),(1.86,5.8,.05),'metal',0,T(x0+.92+1.83*i,(y0+y1)/2+s*2.78,0,H+.42)@M.Rotation(-s*.28,4,'X'))
gen(22,4.6,180);L['gen']=[20.4,4.4];L['roofs'].append([x0,y0,x1,y1]);m=desk(23.3,-1.2,180,1.8,'wood');shelf(17.6,-2.6,90,2.2,0);shelf(20.2,-2.6,90,2.0,0);shelf(16,7.6,-90,2.2,0);shelf(18.6,7.6,-90,2.2,0)
for a in((16.4,.4,12,.95),(17.3,.9,40,.8),(16.5,.5,30,.75,.95),(18.6,4.2,5,.95),(18.5,5.1,-12,.85),(18.6,4.3,20,.7,.95),(20.6,.2,8,.9),(14.2,6.9,15,.9),(14.1,-2.2,50,.8)):crate(*a)
barrel(23.4,7.3,'red');barrel(22.7,7.4);barrel(13.8,4.3);locker(13.6,7.3-.9,0) if 0 else locker(23.4,1.2,180);L['lamps'].append([20.6,3.2,'red',2.6,.35])
for i in range(16):
    a=(rng(13.6,23.4),rng(-2.4,7.4));z=H-.3;D.tube([(a[0],a[1],z),(a[0]+rng(-.1,.1),a[1],z-rng(.3,1.2))],.006,'web',3)
for p in((15.2,3.4,2.9),(19.8,-1.4,2.8),(21.6,6.4,2.9)):D.sph(p,.34,'web',(.8,.8,1.9),seg=10);D.tube([p,(p[0],p[1],H)],.02,'web',4)
def web(cx,cy,cz,r,ax_):
    pts=[[(cx+(rr*math.cos(a) if ax_ else 0),cy+(0 if ax_ else rr*math.cos(a)),cz+rr*math.sin(a)) for a in[2*pi*i/9 for i in range(10)]] for rr in(r,r*.68,r*.38)]
    for p in pts:D.tube(p,.005,'web',3)
    for i in range(9):D.tube([(cx,cy,cz),pts[0][i]],.005,'web',3)
web(19.2,7.8,2.9,.9,1);web(13.15,.2,3.0,.8,0);web(23.8,-.6,2.6,1.0,0)
locker(-10.9,-11.6,0);locker(10.9,-6.2,180);locker(-6.6,11.4,-90)
for a in((-22.5,-14.6,10,.9),(-21.4,-15.0,40,.8),(23.5,-14,0,.95),(22.5,-14.6,30,.8),(23.4,-14.1,20,.7,.95),(11.8,-13.6,10,.9),(-12.6,-13.8,20,.9),(-23.4,5.4,20,.9),(22.6,12.6,0,.9),(21.6,13.2,35,.8),(16.6,12.4,10,.8)):crate(*a)
for i in range(70):   # torn tickets in the mud
    x,y,a=rng(-6.5,6.5),rng(-22,16),rng(0,6);k=bmesh.new();k.faces.new([k.verts.new((x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a),.022+i*.0002)) for u,v in((-.06,-.03),(.06,-.03),(.06,.03),(-.06,.03))]);D.add(k,random.choice(('cream','pink','yellow')))
# ---------------- the big top ----------------
cx,cy,R=0,34,16.5
def side(u,v):
    a=-pi/2+.11+u*(2*pi-.22);sc_=.12*math.sin(u*2*pi*24);r=R+sc_*(1-v);return V((cx+r*math.cos(a),cy+r*math.sin(a),4.6*v))
D.sheet(side,132,3,'stripe',lambda u,v:(u*36,v*1.6));D.sheet(lambda u,v:V((cx+(R+.6-(R-.4)*v)*math.cos(u*2*pi),cy+(R+.6-(R-.4)*v)*math.sin(u*2*pi),4.45+12.5*v**1.5+.0*math.sin(u*48*pi)*(1-v))),96,10,'stripe',lambda u,v:(u*36,v*6))
for i in range(40):
    a=-pi/2+.14+i*(2*pi-.28)/39;S.cyl((cx+R*math.cos(a),cy+R*math.sin(a),2.3),.10,4.6,'wood',6)
    if i<39:b_=a+(2*pi-.28)/39;p,q=V((cx+R*math.cos(a),cy+R*math.sin(a),0)),V((cx+R*math.cos(b_),cy+R*math.sin(b_),0));c_=(p+q)/2;X.box((0,0,1.2),((q-p).length+.1,.25,2.4),'dark',0,T(c_.x,c_.y,math.degrees(math.atan2(q.y-p.y,q.x-p.x))))
for s in(-1,1):S.box((s*1.95,17.5,2.0),(.7,.6,4.0),'red',.04);bulbs(D,[(s*1.95,17.16,.4+.42*i) for i in range(9)],'rbulb')
D.box((0,17.45,4.6),(5.6,.3,1.3),'dark',.05);text(D,'THE BIG TOP',.72,T(0,17.27,0,4.6),'sign');bulbs(D,[(-2.6+.4*i,17.26,z) for i in range(14) for z in(4.05,5.14)],'rbulb')
for i in range(26):   # ring
    a=2*pi*i/26;S.box((0,0,.2),(1.38,.32,.4),'red' if i%2 else 'cream',.05,T(cx+5.6*math.cos(a),cy-1+5.6*math.sin(a),math.degrees(a)+90)) if abs(math.degrees(a)-270)>16 else 0
D.cyl((cx,cy-1,.02),5.5,.03,'dust',40);X.cyl((cx,cy-1+1.0,1),0.01,.1,'dark',6)
L['crowd']=[];
for k in range(3):
    r=8.0+1.7*k;z=.42*(k+1)
    D.sheet(lambda u,v:V((cx+(r-.75+1.6*v)*math.cos(-pi/2+.42+u*(2*pi-.84)),cy-1+(r-.75+1.6*v)*math.sin(-pi/2+.42+u*(2*pi-.84)),z)),60,1,'plank',lambda u,v:(u*20,v));D.sheet(lambda u,v:V((cx+(r-.75)*math.cos(-pi/2+.42+u*(2*pi-.84)),cy-1+(r-.75)*math.sin(-pi/2+.42+u*(2*pi-.84)),z*v-(.42*0))),60,1,'red',lambda u,v:(u*20,v))
    n=14+4*k
    for i in range(n):
        a=-pi/2+.6+(i+.5+rng(-.18,.18))/n*(2*pi-1.2);L['crowd'].append([round(cx+r*math.cos(a),2),round(cy-1+r*math.sin(a),2),z,round(math.degrees(a)+180,0)])
for i in range(48):
    a=-pi/2+.42+(i+.5)/48*(2*pi-.84);X.box((0,0,.6),(1.0,.2,1.2),'dark',0,T(cx+7.2*math.cos(a),cy-1+7.2*math.sin(a),math.degrees(a)+90))
for s in(-1,1):X.box((s*2.6,22.5,1),(.2,10,2),'dark',0);[S.cyl((s*2.6,18.4+1.5*i,.55),.05,1.1,'brass',8) for i in range(6)];D.tube([(s*2.6,18.4+7.5*k/24,1.0-.16*abs(math.sin(pi*k*5/24))) for k in range(25)],.035,'red',6)
[S.cyl((cx+s*6.4,cy-1+e*2.6,7),.14,14,'red',12,.10) for s in(-1,1) for e in(-1,1)]
L['ring']=[cx,cy-1];L['nodes']=[[0,-13.5],[-1.6,-6],[1.6,-2],[0,3.5],[-2,8.4],[3,13],[-11.6,-9],[-12.6,1],[-13.6,-13],[-16,6],[-11.8,6.4],[-17,-3.4],[11.6,-10.6],[11.2,1.8],[18,-8],[23.5,-9],[8.4,14.4],[17,10],[-5,14.6]]
L['bh']=[0,13];L['balloons']=[[-2.4,-10.4],[2.2,-5.2],[-11.8,-4],[10.8,-1.4],[-10.6,6.6],[2.6,8.6],[18.2,-6.6]]
L['shed']=[x0,y0,x1,y1,H-.45]
N=lambda x,y,z,k:L['notes'].append([x,y,z,k])
N(-7.6,-28.2,.95,'paper');N(-6.6,-18.9,1.4,'poster');N(3.45,-14.6,1.05,'ticket');N(-19.6,2.65,.80,'diary');N(-18.5,2.65,.80,'tape');N(-10.4,12.4,.05,'photo');N(22.9,-1.2,.80,'log')
L['key']=[-20.0,2.65,.80];L['lock']=[0,-17.6]
# far things
for i in range(34):
    a=rng(0,2*pi);r=rng(40,56);x,y=r*math.cos(a),r*math.sin(a)-4
    if abs(x)<22 and y>18:continue
    h=rng(6,11);D.tube([(x,y,0),(x+rng(-.4,.4),y,h*.5),(x+rng(-1,1),y+rng(-1,1),h)],lambda t:.25*(1-.85*t),'tree',5)
    for k in range(6):z=h*rng(.35,.9);q=rng(0,2*pi);D.tube([(x,y,z),(x+1.3*math.cos(q),y+1.3*math.sin(q),z+.9),(x+2.4*math.cos(q+.3),y+2.4*math.sin(q+.3),z+2.2)],lambda t:.08*(1-.8*t),'tree',3)
fx,fy,fz,fr=-34,24,11.5,10
for rr_ in(fr,fr*.62):D.tube([(fx+rr_*math.cos(2*pi*i/40)*.8,fy+rr_*math.cos(2*pi*i/40)*.6,fz+rr_*math.sin(2*pi*i/40)) for i in range(41)],.10,'cwhite',4)
for i in range(12):a=2*pi*i/12;p=(fx+fr*math.cos(a)*.8,fy+fr*math.cos(a)*.6,fz+fr*math.sin(a));D.tube([(fx,fy,fz),p],.06,'cwhite',3);D.sph((p[0],p[1],p[2]-.8),.8,'cwhite',(1,1,.8),seg=7)
[D.tube([(fx+s*3.4,fy+s*2.4,0),(fx,fy,fz)],.2,'cwhite',5) for s in(-1,1)]
# parts that move
G1=B()   # one leaf of the front gate, hinge at x=0
for i in range(10):G1.cyl((.12+.17*i,0,1.45),.02,2.7,'metal',6);G1.cyl((.12+.17*i,0,2.88),.035,.14,'metal',6,.0)
[G1.box((.88,0,z),(1.74,.05,.07),'metal',.008) for z in(.25,1.35,2.55)]
G2=B();G2.sheet(lambda u,v:V(((u-.5)*3.4,.06*math.sin(u*40),3.9*v)),40,2,'stripe',lambda u,v:(u*2.4,v*1.4))
Fc=B();Fc.box((0,0,.2),(.34,.2,.4),'red',.03);Fc.cyl((.1,0,.44),.03,.1,'metal',8);Fc.tube([(-.12,0,.4),(-.12,0,.5),(.04,0,.5),(.04,0,.4)],.018,'red',5);Fc.box((0,-.105,.2),(.2,.01,.12),'yellow',0)
Ky=B();Ky.tube([(.045*math.cos(a),0,.12+.045*math.sin(a)) for a in[2*pi*i/12 for i in range(13)]],.009,'brass',5);Ky.box((0,0,.04),(.014,.014,.11),'brass',0);[Ky.box((.018,0,z),(.03,.01,.014),'brass',0) for z in(0,.03)]
Nt=B();Nt.box((0,0,.004),(.22,.30,.006),'cream',0);Tp=B();Tp.box((0,0,.04),(.20,.13,.08),'dark',.015);[Tp.cyl((s*.045,0,.083),.025,.012,'cream',10) for s in(-1,1)];Tp.box((0,-.05,.083),(.14,.012,.012),'red',0)
Sd=B();Sd.box((0,.78,1.12),(.07,1.56,2.24),'wood',.01);[Sd.box((-.04,.78,z),(.03,1.5,.16),'metal',.006) for z in(.4,1.9)]
for b,n in((S,'solid'),(D,'deco'),(X,'xnav'),(F,'far'),(G1,'gleaf'),(G2,'flap'),(Fc,'fuelcan'),(Ky,'key'),(Nt,'note'),(Tp,'tape'),(Sd,'sdoor')):b.save(n)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/tent/web/ar/parts.blend');json.dump(L,open('L.json','w'));print(TR,sum(TR.values()),len(L['crowd']),'crowd',L['hides'])
