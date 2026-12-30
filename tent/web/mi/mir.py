import bpy,bmesh,math,random,json,ast,numpy as np
from mathutils import Vector as V,Matrix as M
src=open('/home/claude/tent/level.py').read();exec(src[:src.index("TR={};wipe()")].replace("bpy.ops.export_scene.gltf(filepath=OUT+name","0 and bpy.ops.export_scene.gltf(filepath=OUT+name"));TR={};random.seed(5);TILE.update(plank=2.4,stripe=3,conc=3);bpy.ops.wm.read_factory_settings(use_empty=True);pi=math.pi
FONT=bpy.data.fonts.load('/home/claude/tent/ui/rye.ttf')
FARM={'bulb','rbulb','sign','eyes','screen','exitg'}
class BD(B):
    def add(s,bm2,n,*a,**k):return B.add(F if n in FARM or n.startswith('glow_') else s,bm2,n,*a,**k)
F=B();S,D,X=BD(),BD(),B();T=lambda x,y,yaw=0,z=0:M.Translation((x,y,z))@M.Rotation(math.radians(yaw),4,'Z');rng=lambda a,b:random.uniform(a,b)
L=dict(start=[-3.6,-18.2],lamps=[],hides=[],nodes=[],notes=[],roofs=[],crowd=[],gate=[1.5,12,1.2])
def take(f,names):
    t=open(f).read();a=ast.parse(t);ls=t.split('\n')
    for n in a.body:
        if isinstance(n,ast.FunctionDef) and n.name in names:exec('\n'.join(ls[n.lineno-1:n.end_lineno]),globals())
take('../pk/park.py',['text','bulbs','crate','bench']);take('../lb/lab.py',['locker','barrel','shelf','desk'])
def hang(x,y,c,z,k,h):  # a bulb on a wire
    D.tube([(x,y,h),(x,y,z+.12)],.008,'dark',4);D.cyl((x,y,z+.10),.05,.10,'brass',8);D.cyl((x,y,z+.17),.16,.10,'dark',12,.05);D.sph((x,y,z),.06,'glow_'+c,seg=10);L['lamps'].append([x,y,c,z,k])
def wall(x0,y0,x1,y1,h,n,t=.14,z0=0):
    d=math.hypot(x1-x0,y1-y0);yaw=math.degrees(math.atan2(y1-y0,x1-x0));S.box((0,0,z0+h/2),(d,t,h),n,0,T((x0+x1)/2,(y0+y1)/2,yaw),rot=True)
def floor(x0,y0,x1,y1,n,z=0):D.box(((x0+x1)/2,(y0+y1)/2,z-.05),(x1-x0,y1-y0,.1),n,0)
def roof(x0,y0,x1,y1,h,n='dark'):D.box(((x0+x1)/2,(y0+y1)/2,h+.05),(x1-x0,y1-y0,.1),n,0)
# ---------------- backstage ----------------
H=3.3;floor(-6,-20,6,-9,'plank');roof(-6,-20,6,-9,H,'wood')
wall(-6,-20,6,-20,H,'plank');wall(-6,-20,-6,-9,H,'plank');wall(6,-20,6,-9,H,'plank');wall(-6,-9,-2.4,-9,H,'board');wall(-.6,-9,6,-9,H,'board');wall(-2.4,-9,-.6,-9,H-2.4,'board',.14,2.4)
for i in range(6):D.box((-5+2*i,-14.5,H-.1),(.16,11,.2),'wood',.01)
for s in(-1,1):S.box((-1.5+s*.96,-9.0,1.25),(.14,.26,2.5),'red',.02);bulbs(D,[(-1.5+s*.96,-9.15,.4+.32*i) for i in range(7)],'rbulb')
D.box((-1.5,-9.12,2.75),(2.6,.1,.5),'dark',.03);text(D,'HALL OF MIRRORS',.28,T(-1.5,-9.19,0,2.75),'sign')
for i in range(3):   # dressing tables
    y=-18.4+2.7*i;m=T(5.45,y,90);S.box((0,0,.76),(1.7,.6,.05),'wood',.01,m);[S.box((e*.78,0,.37),(.06,.5,.74),'wood',0,m) for e in(-1,1)];D.box((0,-.36,1.55),(1.3,.05,1.0),'gold' if 0 else 'brass',.02,m);D.box((0,-.325,1.55),(1.16,.02,.86),'mirror',0,m)
    [D.cyl((-.5+.2*k,.05,.84),.035,.12,('red','cream','blue','pink')[k%4],8,m=m) for k in range(5)];S.box((-.1,.85,.24),(.42,.42,.48),'red',.04,m)
for i in range(14):D.box((-5.75,-18.9+.24*i,1.35),(.42,.16,1.15),('red','yellow','teal','cream','blue','stripe','pink')[i%7],.03)
D.tube([(-5.75,-19.2,1.95),(-5.75,-15.3,1.95)],.02,'metal',5);S.box((-5.75,-17.25,.1),(.5,4.0,.2),'wood',.01);[S.box((-5.75,y,1),(.06,.06,2.0),'metal',0) for y in(-19.2,-15.3)]
for a in((-4.6,-10.2,10,.95),(-5.2,-11.4,30,.85),(-4.7,-10.3,24,.7,.95),(3.4,-10.0,5,.95),(4.5,-10.1,-12,.85),(1.6,-19.2,14,.9),(2.7,-19.1,40,.8)):crate(*a)
barrel(-5.2,-12.6,'red');locker(-1.8,-19.55,90);D.box((0,-15,.012),(3.4,2.4,.01),'rug',0);bench(0,-13.2,0)
hang(-1.0,-15.4,'warm',2.5,.55,H);hang(4.4,-15.6,'warm',2.1,.30,H)
# ---------------- hall of mirrors: 8 x 7 cells of 3 m ----------------
CW=3.;X0_,Y0_=-12.,-9.;NC,NR=8,7;HH=3.0;cc=lambda c,r:(X0_+CW*(c+.5),Y0_+CW*(r+.5))
floor(-12,-9,12,12,'plank');roof(-12,-9,12,12,HH+.25,'dark')
beam=[[(c,1) for c in range(0,7)],[(6,r) for r in range(1,5)],[(c,4) for c in range(6,3,-1)],[(4,r) for r in range(4,7)]]
E=lambda a,b:tuple(sorted((a,b)));op=set()
for q in beam:
    for a,b in zip(q,q[1:]):op.add(E(a,b))
seen=set(c for q in beam for c in q)
# grow the maze out from the beam corridors
stack=list(seen);random.shuffle(stack)
while len(seen)<NC*NR:
    c=stack[-1] if random.random()<.7 else random.choice(stack);N=[(c[0]+a,c[1]+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if 0<=c[0]+a<NC and 0<=c[1]+b<NR and (c[0]+a,c[1]+b) not in seen]
    if not N:stack.remove(c);continue
    n=random.choice(N);op.add(E(c,n));seen.add(n);stack.append(n)
allE=[E((c,r),(c+1,r)) for c in range(NC-1) for r in range(NR)]+[E((c,r),(c,r+1)) for c in range(NC) for r in range(NR-1)]
cl=[e for e in allE if e not in op];random.shuffle(cl);deg=lambda c:sum(c in e for e in op);rem=0
for e in cl:   # no long dead ends
    if (deg(e[0])==1 or deg(e[1])==1) and rem<4:op.add(e);rem+=1
walls=[]
for e in allE:
    if e in op:continue
    (a,b),(c,d)=e;x,y=cc(a,b);u,v=cc(c,d);walls.append(((x+u)/2,(y+v)/2,90 if b==d else 0,e))
for c in range(NC):
    x,_=cc(c,0);walls+=[(x,Y0_,0,((c,-1),(c,0)))] if c!=3 else [];walls+=[(x,12.,0,((c,NR-1),(c,NR)))] if c!=4 else []
for r in range(NR):_,y=cc(0,r);walls+=[(-12.,y,90,((-1,r),(0,r))),(12.,y,90,((NC-1,r),(NC,r)))]
inn=lambda c:0<=c[0]<NC and 0<=c[1]<NR
# the live mirrors: a wall side with a deep view in front, spread out over the hall
cand=[]
for i,(x,y,yaw,e) in enumerate(walls):
    for a,b in((e[0],e[1]),(e[1],e[0])):
        if not inn(b) or b==(0,1):continue
        d=(b[0]-a[0],b[1]-a[1]);n=0;q=b
        while inn((q[0]+d[0],q[1]+d[1])) and E(q,(q[0]+d[0],q[1]+d[1])) in op:q=(q[0]+d[0],q[1]+d[1]);n+=1
        cand.append((n,i,d,b))
LM=[];first=max((c for c in cand if c[3] in((3,0),(3,1),(2,1),(4,1))),key=lambda c:c[0]);LM=[first]
while len(LM)<11:
    def sc(c):
        p=np.array(cc(*c[3]));return min(np.hypot(*(p-np.array(cc(*o[3])))) for o in LM)+min(c[0],3)*1.6
    q=[c for c in cand if all(c[1]!=o[1] and c[3]!=o[3] for o in LM)];LM.append(max(q,key=sc))
live={c[1]:c for c in LM};L['mir']=[]
P3=['board','stripe','plank','board']
for i,(x,y,yaw,e) in enumerate(walls):
    m=T(x,y,yaw);n=P3[(i*7)%4];S.box((0,0,HH/2),(2.86,.10,HH),n if i not in live else 'plank',0,m,rot=True)
    for s in(-1,1):
        w_=math.radians(yaw);nx,ny=-math.sin(w_)*s,math.cos(w_)*s;fx=(x+nx*1.5,y+ny*1.5)
        if not(-12<fx[0]<12 and -9<fx[1]<12):continue
        if i in live and (round(nx),round(ny))==live[i][2]:
            L['mir'].append([round(x+nx*.075,3),round(y+ny*.075,3),round(nx),round(ny)])
            for sx in(-1,1):D.box((sx*1.13,s*.075,1.35),(.16,.10,2.6),'brass',.03,m);D.sph((sx*1.13,s*.10,2.72),.11,'brass',seg=8)
            D.box((0,s*.075,2.60),(2.3,.10,.18),'brass',.03,m);D.box((0,s*.075,.10),(2.3,.10,.18),'brass',.03,m)
            [D.sph((math.sin(k*.5)*.62,s*.12,2.70+.10*math.cos(k*.5)),.06,'brass',seg=6,m=m) if 0 else 0 for k in range(-3,4)]
            D.tube([m@V((-1.3,s*.20,2.86)),m@V((1.3,s*.20,2.86))],.022,'brass',6)
        else:
            r=(i*3+(s>0))%5
            if r<3:   # dull old glass in a plain frame, some of it broken out
                D.box((0,s*.055,1.42),(1.9,.02,2.1),'dark',0,m)
                k=random.Random(i*2+(s>0));cols=5
                for gx in range(cols):
                    for gz in range(5):
                        if k.random()<.80 and not (r==1 and abs(gx-2)+abs(gz-2)<2):D.box((-.76+.38*gx,s*(.068+k.random()*.006),.58+.42*gz),(.37,.012,.41),'mirror',0,m@M.Translation((0,0,0))@M.Rotation(k.uniform(-.012,.012),4,'Y'))
                for sx in(-1,1):D.box((sx*.98,s*.07,1.42),(.08,.05,2.2),'red',.01,m)
                for z in(.34,2.5):D.box((0,s*.07,z),(2.04,.05,.08),'red',.01,m)
            elif r==3:
                for k in range(7):D.box((-1.14+.38*k,s*.06,1.45),(.19,.02,2.3),'red' if k%2 else 'cream',.01,m)
for i in range(NC+1):
    for j in range(NR+1):
        x,y=X0_+CW*i,Y0_+CW*j
        if (abs(x)<.1 or abs(x+3)<.1) and j==0 or (x in(0,3) and j==NR):pass
        S.box((x,y,HH/2),(.20,.20,HH),'red',.03);D.box((x,y,.14),(.28,.28,.28),'brass',.03);D.box((x,y,HH-.1),(.28,.28,.2),'brass',.03)
for i in range(NC+1):D.box((X0_+CW*i,1.5,HH+.12),(.12,21,.16),'wood',0)
def drape(x,y):
    D.sheet(lambda u,v:V((x+1.4-2.8*u,y-1.4+2.8*v,HH+.18-.34*(1-abs(2*u-1)**2)*(1-abs(2*v-1)**2))),6,6,'stripe',lambda u,v:(u*2,v*2))
[drape(*cc(c,r)) for c in range(NC) for r in range(NR) if (c+r)%2==0]
for c,r,k,q in((3,0,'warm',.45),(1,1,'teal',.45),(6,1,'red',.55),(0,3,'purple',.5),(3,2,'warm',.30),(7,3,'warm',.4),(6,4,'teal',.45),(4,4,'warm',.35),(1,5,'red',.5),(3,5,'purple',.4),(7,6,'purple',.45),(4,6,'green',.5),(0,6,'warm',.35),(2,3,'teal',.35)):x,y=cc(c,r);hang(x+.75,y+.75,k,2.35,q,HH+.2)
# the light puzzle: lamp, three turning mirrors, an eye over the door
sx,sy=cc(0,1);L['proj']=[sx-1.02,sy];S.cyl((sx-1.02,sy,.45),.26,.9,'dark',14);D.box((sx-1.02,sy,1.05),(.5,.36,.36),'gen',.04);D.cyl((sx-.72,sy,1.10),.13,.22,'brass',14,ax='x');D.cyl((sx-1.05,sy,1.32),.05,.2,'metal',8)
L['std']=[]
for c,r in((6,1),(6,4),(4,4)):
    x,y=cc(c,r);S.cyl((x,y,.32),.30,.64,'red',16,.24);D.cyl((x,y,.68),.27,.06,'brass',16);D.cyl((x,y,.03),.42,.05,'brass',18);L['std'].append([x,y])
L['eye']=[1.5,11.9,2.72]
for s in(-1,1):S.box((1.5+s*.98,12,1.3),(.16,.34,2.6),'red',.02);bulbs(D,[(1.5+s*.98,11.82,.4+.32*i) for i in range(7)],'rbulb2' if 0 else 'rbulb')
S.box((1.5,12,2.78),(3.0,.12,.6),'dark',.02)
q=[x for x in ((0,1),(0,6),(7,0),(1,6),(7,6),(7,3)) ];locker(-11.55,-7.5,0);locker(11.55,-7.5,180);locker(-11.55,7.5,0);locker(4.5+2.6,11.55-0,-90) if 0 else locker(11.55,10.5,180)
L['nodes']=[list(cc(c,r)) for c in range(NC) for r in range(NR) if (c,r) not in((6,1),(6,4),(4,4))]
L['cells']=[[*cc(c,r)] for c in range(NC) for r in range(NR)]
# ---------------- short passage ----------------
floor(0,12,3,18.4,'conc');roof(0,12,3,18.4,2.9,'dark');wall(0,12,0,18.3,2.9,'plank');wall(3,12,3,18.3,2.9,'plank');hang(1.5,15.2,'red',2.3,.4,2.9);shelf(.32,14,0,1.6,0) if 0 else crate(.55,16.9,8,.7);barrel(2.6,13.0)
# ---------------- the carousel hall ----------------
cx,cy,R=1.5,31.,13.
def side(u,v):
    a=-pi/2+.115+u*(2*pi-.23);r=R+.12*math.sin(u*2*pi*22);return V((cx+r*math.cos(a),cy+r*math.sin(a),5.6*v))
half=.118
def side2(k):
    a0,a1=(-pi/2+half,pi/2-half) if k else (pi/2+half,3*pi/2-half)
    return lambda u,v:V((cx+(R+.10*math.sin(u*pi*22))*math.cos(a0+u*(a1-a0)),cy+(R+.10*math.sin(u*pi*22))*math.sin(a0+u*(a1-a0)),5.6*v))
for k in(0,1):D.sheet(lambda u,v,k=k:side2(k)(1-u,v),66,3,'stripe',lambda u,v:(u*14,v*2))
for y,s in((cy-R,1),(cy+R,-1)):S.box((cx,y,4.2),(3.3,.16,2.9),'dark',0)
D.sheet(lambda u,v:V((cx+(R+.2)*(1-.96*v)*math.cos(-u*2*pi),cy+(R+.2)*(1-.96*v)*math.sin(-u*2*pi),5.5+6.2*v**1.15)),72,8,'stripe',lambda u,v:(u*28,v*4))
D.sheet(lambda u,v:V((cx+(8.0+5.3*v)*math.cos(-u*2*pi),cy+(8.0+5.3*v)*math.sin(-u*2*pi),0)),60,3,'plank',lambda u,v:((cx+(8.0+5.3*v)*math.cos(-u*2*pi))/2.4,(cy+(8.0+5.3*v)*math.sin(-u*2*pi))/2.4))
D.sheet(lambda u,v:V((cx+8.0*math.cos(u*2*pi),cy+8.0*math.sin(u*2*pi),-.35*v)),60,1,'dark',lambda u,v:(u,v));D.cyl((cx,cy,-.38),8.1,.06,'dark',48)
D.tube([(cx+8.03*math.cos(2*pi*i/60),cy+8.03*math.sin(2*pi*i/60),.01) for i in range(61)],.035,'brass',5)
S.cyl((cx,cy,-.05),3.3,.62,'dark',40,3.1);D.tube([(cx+3.32*math.cos(2*pi*i/48),cy+3.32*math.sin(2*pi*i/48),.24) for i in range(49)],.05,'brass',6);X.cyl((cx,cy,1),3.65,1.9,'dark',40)
n=34
for i in range(n):
    a=-pi/2+.13+i*(2*pi)/n;p=(cx+R*math.cos(a),cy+R*math.sin(a))
    if abs(math.cos(a))<.13:continue
    S.cyl((*p,2.8),.10,5.6,'wood',6)
for i in range(72):
    a=2*pi*i/72
    if abs(math.cos(a))*R<1.0:continue
    X.box((0,0,1),(1.2,.3,2),'dark',0,T(cx+(R-.05)*math.cos(a),cy+(R-.05)*math.sin(a),math.degrees(a)+90))
for y,s in((cy-R,-1),(cy+R,1)):
    for e in(-1,1):S.box((cx+e*1.25,y,1.4),(.55,.5,2.8),'red',.03);X.box((cx+e*2.4,y,1),(2.4,.4,2),'dark',0)
D.box((cx,cy+R-.32,3.35),(3.4,.1,.6),'dark',.03);text(D,'EXIT',.5,T(cx,cy+R-.39,0,3.35),'exitg')
L['pil']=[]
for i in range(6):   # painted posts, wide enough to stand behind
    a=2*pi*i/6;p=(cx+10.2*math.cos(a),cy+10.2*math.sin(a));S.box((0,0,1.35),(.42,1.25,2.7),'red',.05,T(*p,math.degrees(a)));D.box((0,0,2.78),(.60,1.45,.16),'brass',.03,T(*p,math.degrees(a)));D.box((0,0,1.4),(.45,.85,1.7),'cream',.02,T(*p,math.degrees(a)));bulbs(D,[tuple((T(*p,math.degrees(a))@V((-.24,e*.56,.5+.36*k)))) for k in range(6) for e in(-1,1)],'rbulb');L['pil'].append(list(p))
for i in range(12):a=2*pi*(i+.5)/12;L['lamps'].append([cx+11.6*math.cos(a),cy+11.6*math.sin(a),'red' if i%2 else 'warm',4.4,.0]);D.sph((cx+12.6*math.cos(a),cy+12.6*math.sin(a),4.4),.13,'rbulb',seg=8);D.tube([(cx+12.6*math.cos(a),cy+12.6*math.sin(a),4.4),(cx+13*math.cos(a),cy+13*math.sin(a),4.7)],.02,'metal',4)
for i in range(26):
    a=-pi/2+.42+(i+.5)/26*(2*pi-.84) if 0 else 2*pi*(i+.5)/26
    if abs(math.cos(a))<.22:continue
    L['crowd'].append([round(cx+12.15*math.cos(a),2),round(cy+12.15*math.sin(a),2),0,round(math.degrees(a)+180)]);X.box((0,0,1),(1.3,.5,2),'dark',0,T(cx+12.2*math.cos(a),cy+12.2*math.sin(a),math.degrees(a)+90))
L['car']=[cx,cy,8.0]
# ---------------- the last room ----------------
fy=cy+R;floor(-3.5,fy,6.5,fy+12,'plank');roof(-3.5,fy,6.5,fy+12,4.2,'dark')
for a in((-3.5,fy,-3.5,fy+12),(6.5,fy,6.5,fy+12)):wall(*a,4.2,'stripe')
wall(-3.5,fy+.3,.35,fy+.3,4.2,'plank');wall(2.65,fy+.3,6.5,fy+.3,4.2,'plank');wall(.35,fy+.3,2.65,fy+.3,1.4,'plank',.14,2.8);wall(-3.5,fy+12,4.0,fy+12,4.2,'plank');wall(5.4,fy+12,6.5,fy+12,4.2,'plank');wall(4.0,fy+12,5.4,fy+12,1.9,'plank',.14,2.3)
def seat(x,y,yaw,num=0):
    m=T(x,y,yaw);S.box((0,0,.42),(.52,.50,.10),'red',.03,m);S.box((-.25,0,.80),(.09,.52,.80),'red',.03,m);[S.box((0,e*.28,.42),(.46,.05,.55),'dark',.01,m) for e in(-1,1)]
    if num:D.box((-.30,0,1.0),(.02,.22,.12),'brass',0,m);text(D,str(num),.10,m@T(-.315,0,-90,1.0),'dark')
for r in range(3):
    for i in range(6):
        if r==1 and i in(2,3):seat(.25+.72*i-.55,fy+5.0+1.8*r,90,410+i) ;continue
        seat(.25+.72*i-.55,fy+5.0+1.8*r,90,0)
X.box((4.7,fy+12,1),(1.6,.3,2),'dark',0);L['bro']=[.25+.72*2-.55,fy+6.8];L['sit']=[.25+.72*3-.55,fy+6.8];L['door']=[4.7,fy+12]
D.sheet(lambda u,v:V((-2.6+8.2*u,fy+11.6+.12*math.sin(u*46),3.9*v)),60,1,'red',lambda u,v:(u,v)) if 0 else 0
for s in(-1,1):S.box((4.7+s*.78,fy+11.95,1.15),(.14,.24,2.3),'wood',.01)
D.box((4.7,fy+11.86,2.62),(1.0,.06,.34),'dark',.01);text(D,'WAY OUT',.18,T(4.7,fy+11.82,0,2.62),'exitg')
L['lamps'].append([1.1,fy+6.9,'warm',3.6,.9]);D.cyl((1.1,fy+6.9,3.9),.10,.5,'dark',12,.18);D.sph((1.1,fy+6.9,3.64),.09,'glow_warm',seg=10);L['lamps'].append([4.7,fy+11.2,'green',2.5,.30])
for a in((-2.8,fy+1.4,10,.95),(-2.7,fy+2.5,30,.8),(5.7,fy+1.5,-8,.9),(-2.7,fy+10.9,14,.9)):crate(*a)
# ---------------- things to find ----------------
N=lambda x,y,z,k:L['notes'].append([round(x,2),round(y,2),z,k])
N(5.3,-15.7,.80,'cleaner');N(3.4,-10.0,1.0,'eyedoor');N(-4.6,-10.2,1.68,'watch');x,y=cc(0,6);N(x-.2,y+.7,.03,'phone');x,y=cc(7,3);N(x+.6,y,.03,'shoe');N(.55,16.9,.74,'brakes');x,y=cc(5,0);N(x,y-.5,.03,'child')
L['bat']=[[-5.2,-11.3],list(cc(7,1)),list(cc(0,4)),list(cc(5,6)),[2.2,17.4]]
# parts that move
St=B()   # one turning mirror, both sides glass
St.cyl((0,0,.82),.035,.30,'brass',10);[St.box((e*.44,0,1.40),(.06,.08,1.02),'brass',.01) for e in(-1,1)];[St.box((0,0,z),(.94,.08,.06),'brass',.01) for z in(.91,1.89)];St.box((0,0,1.40),(.84,.03,.94),'mirror',0);St.cyl((.52,0,1.1),.02,.10,'red',8,ax='x')
Cl=B();Cl.sheet(lambda u,v:V(((u-.5)*2.36,.05*math.sin(u*34)+.02*math.sin(u*13),2.75*(v-1))),40,6,'rug',lambda u,v:(u,v))
Dr=B();[Dr.box((e*.44,0,1.24),(.86,.07,2.46),'dark',.01) for e in(-1,1)];[Dr.box((e*.44,-.045,z),(.62,.03,.85),'red',.02) for e in(-1,1) for z in(.72,1.80)];Dr.sph((.08,-.07,1.2),.04,'brass',seg=8);Dr.sph((-.08,-.07,1.2),.04,'brass',seg=8)
Ey=B();Ey.sph((0,0,0),.20,'brass',(1,.5,1),seg=16)
Tt=B()   # the turning floor: rings of planks
for ra,rb,nm in((3.75,5.15,'plank'),(5.15,6.55,'plank'),(6.55,7.95,'plank')):Tt.sheet(lambda u,v,ra=ra,rb=rb:V(((ra+(rb-ra)*v)*math.cos(u*2*pi),(ra+(rb-ra)*v)*math.sin(u*2*pi),0)),48,1,nm,lambda u,v,ra=ra:(u*2*pi*ra/2.4,v*1.4/2.4))
for r_ in(3.78,5.15,6.55,7.92):Tt.tube([(r_*math.cos(2*pi*i/60),r_*math.sin(2*pi*i/60),.006) for i in range(61)],.03,'brass',4)
for i in range(24):a=2*pi*i/24;Tt.box((0,0,.0),(4.1,.05,.02),'red' if i%2 else 'cream',0,T(5.85*math.cos(a),5.85*math.sin(a),math.degrees(a)))
Pt=B()   # a brake: iron box, pressure drum, three pipes, handle comes apart
Pt.box((0,0,.45),(.55,.62,.9),'dark',.04);Pt.box((.285,0,.55),(.02,.46,.5),'red',.01);Pt.cyl((0,0,1.02),.22,.26,'brass',18);[Pt.tube([(-.1,e*.2,.9),(-.25,e*.24,1.3),(-.55,e*.2,1.25),(-.9,e*.12,.4)],.045,'metal',7) for e in(-1,0,1)];Pt.cyl((.29,0,.55),.10,.05,'cream',14,ax='x')
Hn=B();Hn.box((0,0,.30),(.05,.05,.62),'metal',.01);Hn.sph((0,0,.64),.065,'red',seg=10)
Gt=B()   # iron exit shutter
for i in range(12):Gt.box((0,0,.12+.235*i),(2.3,.06,.225),'metal',.015)
Dd=B();Dd.box((.62,0,1.12),(1.24,.06,2.24),'wood',.01);Dd.sph((1.12,-.06,1.1),.04,'brass',seg=8)
Wt=B();Wt.tube([(.05*math.cos(a),.05*math.sin(a),.012) for a in[2*pi*i/16 for i in range(17)]],.008,'dark',5);Wt.cyl((0,.05,.015),.022,.012,'brass',12)
Ph=B();Ph.box((0,0,.008),(.08,.16,.014),'dark',.004);Ph.box((0,0,.016),(.07,.14,.002),'screen',0)
Sh=B();Sh.box((0,0,.035),(.09,.27,.05),'cream',.02);Sh.box((0,-.05,.08),(.085,.14,.07),'blue',.02)
Nt=B();Nt.box((0,0,.004),(.22,.30,.006),'cream',0)
for b,n in((S,'solid'),(D,'deco'),(X,'xnav'),(F,'far'),(St,'stand'),(Cl,'cloth'),(Dr,'mdoor'),(Tt,'turn'),(Pt,'brake'),(Hn,'handle'),(Gt,'shutter'),(Dd,'outdoor'),(Wt,'watch'),(Ph,'phone'),(Sh,'shoe'),(Nt,'note')):b.save(n)
bpy.ops.wm.save_as_mainfile(filepath='parts.blend');json.dump(L,open('L.json','w'));print(sum(TR.values()),'tris',TR);print('walls',len(walls),'mirrors',L['mir'],len(L['crowd']),L['hides'])
from PIL import Image,ImageDraw
im=Image.new('RGB',(500,440),(20,20,20));d=ImageDraw.Draw(im);f=lambda x,y:(250+x*20,30+(12-y)*18)
for x,y,yaw,e in walls:
    a=math.radians(yaw);d.line((*f(x-1.5*math.cos(a),y-1.5*math.sin(a)),*f(x+1.5*math.cos(a),y+1.5*math.sin(a))),fill=(200,200,200),width=2)
for x,y,nx,ny in L['mir']:p=f(x+nx*.4,y+ny*.4);d.ellipse((p[0]-4,p[1]-4,p[0]+4,p[1]+4),fill=(80,200,255))
for x,y in L['std']:p=f(x,y);d.rectangle((p[0]-4,p[1]-4,p[0]+4,p[1]+4),fill=(255,200,60))
im.save('maze.png')
