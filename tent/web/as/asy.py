import bpy,bmesh,math,random,json,ast,numpy as np
from mathutils import Vector as V,Matrix as M
src=open('/home/claude/tent/level.py').read();exec(src[:src.index("TR={};wipe()")].replace("bpy.ops.export_scene.gltf(filepath=OUT+name","0 and bpy.ops.export_scene.gltf(filepath=OUT+name"));TR={};random.seed(9);TILE.update(tile=2,conc=4,metal=1.4,plank=2.4,stripe=3);bpy.ops.wm.read_factory_settings(use_empty=True);pi=math.pi
FONT=bpy.data.fonts.load('/home/claude/tent/ui/rye.ttf')
FARM={'bulb','rbulb','screen','exitg'}
class BD(B):
    def add(s,bm2,n,*a,**k):return B.add(F if n in FARM or n.startswith('glow') else s,bm2,n,*a,**k)
F=B();S,D,X=BD(),BD(),B();T=lambda x,y,yaw=0,z=0:M.Translation((x,y,z))@M.Rotation(math.radians(yaw),4,'Z');rng=lambda a,b:random.uniform(a,b)
L=dict(start=[-5.4,-15.6],lamps=[],hides=[],nodes=[],notes=[],thr=[],water=[],glass=[],tanks=[],jars=[],bottles=[],tables=[],crowd=[],balls=[],bat=[],dolls=[])
def take(f,names):
    t=open(f).read();a=ast.parse(t);ls=t.split('\n')
    for n in a.body:
        if isinstance(n,ast.FunctionDef) and n.name in names:exec('\n'.join(ls[n.lineno-1:n.end_lineno]),globals())
take('../lb/lab.py',['text','pipe','locker','desk','bench','chair','shelf','barrel','lamp','water','shards','flask','monitor']);take('../pk/park.py',['bulbs','crate'])
MAP='''AAAAAAcTTTTTTTTcBBBBBB
AAAAAAcTTTTTTTTcBBBBBB
AAAAAAcTTTTTTTTcBBBBBB
AAAAAAcTTTTTTTTcBBBBBB
AAAAAAcTTTTTTTTcBBBBBB
cccccccccccccccccccccc
cccccccccccccccccccccc
CCCCCCcJJJJJJJJcEEEEEE
CCCCCCcJJJJJJJJcEEEEEE
CCCCCCcJJJJJJJJcEEEEEE
CCCCCCcJJJJJJJJcEEEEEE
CCCCCCcJJJJJJJJcEEEEEE
cccccccccccccccccccccc
cccccccccccccccccccccc
OOOOOO.LLLLLLLL.SSSSSS
OOOOOO.LLLLLLLL.SSSSSS
OOOOOO.LLLLLLLL.SSSSSS'''.split('\n');NR=17
at=lambda r,c:MAP[r][c] if 0<=r<NR and 0<=c<22 else '.'
DOOR={('h',14,10),('h',12,11),('h',7,10),('h',5,11),('h',5,2),('v',3,6),('h',5,19),('v',1,16),('h',7,4),('h',12,2),('h',7,18),('h',12,20),('h',14,4),('h',14,17)}
NM={'L':'ADMISSIONS','J':'DAY HALL','A':'WARD A','B':'CHILDREN','C':'BATHS','E':'TREATMENT','O':'RECORDS','S':'WORKSHOP','T':'THEATRE','c':'CORRIDOR'};L['doors']=[]
def wall(kind,r,c,a,b):
    x0,y0=-22+2*c,17-2*r;m=T(x0,y0-1,90) if kind=='v' else T(x0+1,y0,0);H=6.4 if 'T' in(a,b) else 3.2;n='tile' if a in'CE' or b in'CE' else 'conc'
    if (kind,r,c) in DOOR:
        p=m@V((0,0,0));L['doors'].append([round(p.x,2),round(p.y,2),kind]);big='T' in(a,b);w='red' if big else 'wood'
        for s in(-1,1):S.box((s*.84,0,1.12),(.34,.2,2.24),n,0,m);S.box((s*.70,0,1.12),(.10,.28,2.24),w,.012,m)
        S.box((0,0,(H+2.24)/2),(2.02,.2,H-2.24),n,0,m);S.box((0,0,2.27),(1.5,.28,.10),w,.012,m)
        for s in(-1,1):
            D.box((0,s*.125,2.55),(1.05,.03,.24),'dark',.006,m);k=(b if s>0 else a) if kind=='h' else (b if s>0 else a);k=(a if s<0 else b) if 0 else k
            text(D,NM[k] if k!='.' else '',.125,m@T(0,s*.143,0 if s<0 else 180,2.55),'cream')
        return
    S.box((0,0,H/2),(2.02,.2,H),n,0,m)
    for s in(-1,1):D.box((0,s*.106,.62),(2.02,.012,1.24),'gen' if n=='conc' else 'teal',0,m) if n=='conc' else None;D.box((0,s*.108,1.27),(2.02,.016,.06),'red',0,m);D.box((0,s*.112,.08),(2.02,.03,.16),'dark',0,m)
for r in range(NR+1):
    for c in range(23):
        a,b=at(r,c-1),at(r,c)
        if r<NR and a!=b:wall('v',r,c,a,b)
        a,b=at(r-1,c),at(r,c)
        if c<22 and a!=b:wall('h',r,c,a,b)
for r in range(NR):
    for c in range(22):
        k=MAP[r][c]
        if k=='.':continue
        x,y=-22+2*c,15-2*r;q=lambda z,n,up:D.sheet((lambda u,v:V((x+2*u,y+2*v,z))) if up else(lambda u,v:V((x+2*(1-u),y+2*v,z))),1,1,n,(lambda u,v:((x+2*u)/TILE[n],(y+2*v)/TILE[n])) if up else(lambda u,v:((x+2*(1-u))/TILE[n],(y+2*v)/TILE[n])))
        q(0,'plank' if k in'ABTOS' else 'tile',1);q(6.4 if k=='T' else 3.2,'conc',0)
lm=lambda x,y,c,k=1,yaw=0,z=3.2:lamp(x,y,c,k,yaw,z)
def bed(x,y,yaw,who=0):
    m=T(x,y,yaw);S.box((0,0,.42),(1.95,.86,.10),'metal',.01,m);S.box((0,0,.54),(1.86,.80,.16),'cream',.05,m)
    for e,h in((-1,1.12),(1,.86)):
        [S.tube([m@V((e*.97,s*.42,0)),m@V((e*.97,s*.42,h))],.022,'metal',6) for s in(-1,1)];D.tube([m@V((e*.97,-.42,h)),m@V((e*.97,.42,h))],.022,'metal',6);[D.tube([m@V((e*.97,-.28+.14*i,.42)),m@V((e*.97,-.28+.14*i,h))],.010,'metal',4) for i in range(5)]
    D.box((-.72,0,.67),(.36,.62,.12),'white',.05,m)
    if who:   # somebody wound up in thread
        D.sph((-.62,0,.80),.13,'cream',(1.1,.9,.95),m=m,seg=12) if 0 else None
        q=[(-.66,.12),(-.50,.10),(-.30,.21),(0,.23),(.35,.18),(.70,.11),(.84,.07)]
        for i,(u,r_) in enumerate(q):
            b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=12,v_segments=8,radius=1);B.add(D,b,'cream',m@M.Translation((u,0,.62+r_*.75))@M.Diagonal((.22,r_*1.05,r_*.9,1)),smooth=True)
        for i in range(17):u=-.72+.095*i;h=.16+.10*math.sin((i+2)*.3);D.tube([m@V((u+rng(-.02,.02),-h*1.1,.64)),m@V((u,-h*.6,.64+h*1.45)),m@V((u+.03,h*.6,.64+h*1.45)),m@V((u+rng(-.03,.03),h*1.1,.64))],.010,'red',4)
        for i in range(3):u=-.5+.5*i;D.tube([m@V((u,0,.90)),m@V((u+rng(-.15,.15),rng(-.2,.2),3.2))],.006,'red',3)
    else:D.box((.2,.05,.63),(1.3,.88,.05),('gen','cream','teal')[int(abs(x*3+y))%3],.02,m@M.Rotation(.04,4,'Z'))
def wchair(x,y,yaw):
    m=T(x,y,yaw);S.box((0,0,.50),(.46,.48,.05),'dark',.01,m);S.box((-.24,0,.80),(.05,.46,.56),'dark',.01,m)
    for s in(-1,1):S.tube([m@V((-.05+.30*math.cos(a),s*.29,.31+.30*math.sin(a))) for a in[2*pi*i/16 for i in range(17)]],.018,'rubber',5);D.tube([m@V((.28,s*.2,.08)),m@V((.22,s*.2,.5))],.015,'metal',5);D.box((-.02,s*.26,.72),(.40,.05,.04),'wood',.01,m)
def doll(x,y,z,k):   # a little puppet on a string
    c=('red','teal','yellow','pink','blue')[k%5];D.tube([(x,y,z+.32),(x+.02,y,3.2)],.004,'red',3);D.sph((x,y,z+.22),.085,'cream',seg=8);D.box((x,y,z+.03),(.14,.10,.22),c,.03);D.sph((x+.085,y,z+.22),.02,'red',seg=6);D.cyl((x,y,z+.33),.05,.12,c,7,.0)
    for s in(-1,1):D.tube([(x,y+s*.07,z+.10),(x+.03,y+s*.16,z+rng(-.08,.05))],.018,'cream',4);D.tube([(x,y+s*.035,z-.08),(x+.02,y+s*.05,z-.26)],.02,'cream',4)
def bunt(a,b,z,sag=.35):
    n=max(4,int(math.hypot(b[0]-a[0],b[1]-a[1])/.42));P_=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,z-sag*4*(i/n)*(1-i/n)) for i in range(n+1)];D.tube(P_,.008,'dark',3)
    dx,dy=(b[0]-a[0])/n,(b[1]-a[1])/n
    for i,p in enumerate(P_[:-1]):
        for f in(0,1):
            k=bmesh.new();vs=[k.verts.new(q) for q in((p[0]+dx*.1,p[1]+dy*.1,p[2]),(p[0]+dx*.9,p[1]+dy*.9,p[2]),(p[0]+dx*.5,p[1]+dy*.5,p[2]-.26))];k.faces.new(vs if f else vs[::-1]);B.add(D,k,('red','cream','yellow','teal')[i%4])
# admissions
m=desk(0,-13.2,-90,3.2) if 0 else None;mm=T(2.2,-15.6,90);S.box((0,0,.55),(.7,3.0,1.1),'wood',.02,T(3.2,-14.2,90));D.box((3.2,-14.2,1.13),(3.1,.8,.05),'dark',.01);[D.box((2.4+.35*i,-14.2,1.16),(.22,.30,.01),'cream',0,M()) for i in range(4)]
[chair(-7.4,-12.4-.7*i,0) for i in range(4)];wchair(5.8,-12.4,200);locker(-4.0,-16.6,90);crate(6.6,-15.8,12,.9)
D.box((0,-16.86,2.35),(5.6,.04,.9),'dark',.01);text(D,'SAINT VELLUM ASYLUM',.40,T(0,-16.82,180,2.5),'cream');text(D,'NOBODY IS ALLOWED TO BE SAD',.18,T(0,-16.82,180,2.10),'red');D.box((-6.2,-16.86,1.1),(1.7,.10,2.2),'metal',.02);text(D,'LOCKED',.16,T(-6.2,-16.79,180,1.9),'red')
bunt((-7.9,-11.3),(7.9,-16.6),3.0);lm(-3,-14,'warm',.75);lm(4.6,-12.6,'dead')
# records
for i in range(3):shelf(-20.4+3.0*i,-15.9,90,2.4,0);shelf(-20.4+3.0*i,-12.2 if i<1 else -14.0,90 if i<1 else -90,2.4,0) if i!=2 else 0
m=desk(-11.4,-14.6,180,1.7);chair(-12.6,-14.6,0);lm(-14.6,-13.2,'green',.6);locker(-10.6,-16.4,180) if 0 else locker(-21.4,-12.0,0) if 0 else 0
for i in range(50):D.add((lambda k,x,y,a:(k.faces.new([k.verts.new((x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a),.006+i*.0003)) for u,v in((-.1,-.15),(.1,-.15),(.1,.15),(-.1,.15))]),k)[1])(bmesh.new(),rng(-21,-10.6),rng(-16.4,-11.6),rng(0,6)),'cream')
# workshop: where the puppets are made
for y in(-12.0,-16.2):S.box((17.5,y,.86),(4.4,.8,.07),'wood',.01);[S.box((17.5+a*2.0,y+b*.3,.42),(.09,.09,.84),'wood',0) for a in(-1,1) for b in(-1,1)]
for i in range(6):D.sph((15.8+.62*i,-16.2,1.02),.11,'cream',(1,.9,1.15),seg=10);D.sph((15.8+.62*i,-16.09,1.02),.028,'red',seg=6)
for i in range(5):D.tube([(15.7+.7*i,-12.0,.93),(16.0+.7*i,-12.1,.95),(16.2+.7*i,-11.9,.93)],.035,'cream',6)
[D.cyl((21.4,-12.4-.42*i,1.0+.0*i),.16,.30,'red',14,ax='y') for i in range(8)];S.box((21.5,-13.9,.8),(.5,3.6,.06),'wood',.01);locker(10.7,-16.2,0);lm(17.4,-14.1,'warm',.8);lm(12.4,-12.8,'dead');crate(11.0,-12.0,8,.9);L['sci']=[16.4,-14.0+2.0-.0,.93]
[D.tube([(rng(14,21),rng(-16,-11.6),3.2) for _ in(0,)]+[(rng(14,21),rng(-16,-11.6),rng(1.9,2.5))],.006,'red',3) for _ in range(12)]
# day hall: the Juggler lives here
L['jug']=[-3.4,-1.6,-20];D.cyl((-3.4,-1.6,.10),1.35,.20,'red',28);D.cyl((-3.4,-1.6,.21),1.22,.03,'cream',28);X.cyl((-3.4,-1.6,1),1.0,2,'dark',16);D.tube([(-3.4+1.36*math.cos(2*pi*i/30),-1.6+1.36*math.sin(2*pi*i/30),.18) for i in range(31)],.03,'brass',5)
L['tab']=[3.0,-2.0];S.cyl((3.0,-2.0,.40),.16,.80,'wood',12);S.cyl((3.0,-2.0,.82),.62,.06,'wood',24);S.cyl((3,-2,.03),.42,.06,'wood',18);D.cyl((3.0,-2.0,.855),.60,.01,'red',24)
for a in((-6.6,-5.8,60),(-5.2,-6.2,90),(5.8,-5.9,110),(6.9,1.6,200),(6.5,.2,170)):wchair(*a)
D.box((0,-2,.008),(7,4.6,.012),'rug',0);D.box((0,-2,.012),(6.4,4.0,.012),'cream',0);D.box((0,-2,.016),(6.1,3.7,.012),'rug',0);[bunt(a,b,3.05) for a,b in(((-7.9,-6.8),(7.9,2.8)),((-7.9,2.8),(7.9,-6.8)),((-7.9,-2),(7.9,-2)))]
locker(-7.4,1.6,0);locker(7.4,-3.6,180)
for x,y,k in((-3.4,-1.6,.95),(3.0,-2.0,.75),(-6.2,-5.4,.35),(5.8,1.8,.35)):D.tube([(x,y,3.2),(x,y,2.72)],.01,'dark',4);D.sph((x,y,2.62),.13,'glow_warm',(1,1,1.25),seg=10);L['lamps'].append([x,y,'warm',2.6,k])
S.box((7.3,-6.2,.62),(1.0,.9,1.24),'wood',.03);D.box((6.80,-6.2,.8),(.02,.6,.3),'cream',.01)   # wireless
# ward A
for i in range(5):bed(-20.6+.0,15.4-1.85*i,0,i in(0,2,3));
for i in range(4):bed(-12.0+.0,15.9-1.75*i,180,i in(1,2)) if i<3 else None
locker(-16.4,16.5,-90);wchair(-15.0,15.4,-60);lm(-16.4,14.2,'teal',.6);lm(-18.2,9.2,'dead');lm(-13.0,8.8,'red',.55);bunt((-21.9,8),(-10.1,16.8),3.0);D.box((-16.0,7.6+.0,.01),(1.6,3,.01),'dark',0) if 0 else 0
# children's ward
def cot(x,y,yaw,k):
    m=T(x,y,yaw);S.box((0,0,.38),(1.3,.70,.10),'white',.02,m);D.box((0,0,.48),(1.22,.62,.10),('pink','teal','yellow','cream')[k%4],.04,m)
    for s in(-1,1):S.box((0,s*.35,.92),(1.3,.03,.04),'white',.005,m);[D.box((-.6+.12*i,s*.35,.66),(.022,.022,.52),'white',0,m) for i in range(11)]
    for s in(-1,1):S.box((s*.65,0,.52),(.04,.72,1.04),'white',.01,m)
for i in range(4):cot(20.9,15.8-1.7*i,0,i);cot(12.6+2.0*i if i<3 else 14,16.2,90,i+1) if i<3 else 0
k_=0
for x in(12.2,14.0,15.8,17.6,19.4):
    for y in(9.0,11.0,13.0,14.8):
        if rng(0,1)<.78:doll(x+rng(-.4,.4),y+rng(-.4,.4),rng(1.95,2.35),k_);k_+=1
for i in range(14):x,y=rng(12,19),rng(8,14.6);S.box((x,y,.09),(.18,.18,.18),('red','yellow','blue','teal')[i%4],.01,M()) if 0 else D.box((x,y,.09),(.18,.18,.18),('red','yellow','blue','teal')[i%4],.01)
S.cyl((15.6,11.6,.28),.55,.5,'red',18);D.cyl((15.6,11.6,.56),.62,.06,'cream',18);D.cyl((15.6,11.6,1.2),.05,1.3,'brass',8);D.cyl((15.6,11.6,1.95),.7,.35,'stripe',12,.05);L['p_doll']=[15.6,10.9]
locker(10.7,8.0,0);lm(13.4,9.6,'purple',.6);lm(18.6,13.2,'dead');lm(19.6,8.8,'warm',.3)
# baths
for i in range(3):
    for x in(-20.4,-14.6):
        m=T(x,1.4-3.0*i,0)
        if x==-14.6 and i==0:continue
        S.box((0,0,.34),(1.7,.80,.46),'white',.16,m);D.box((0,0,.575),(1.46,.58,.02),'liquid' if i!=1 else 'dark',.0,m);[D.sph((a*.7,b*.3,.07),.07,'brass',seg=6,m=m) if 0 else 0 for a in(-1,1) for b in(-1,1)];S.tube([m@V((-.92,0,0)),m@V((-.92,0,.92)),m@V((-.70,0,.92)),m@V((-.70,0,.80))],.025,'metal',6);D.tube([m@V((.2,.1,.6)),m@V((.25,0,3.2))],.006,'red',3)
water(-21.9,-6.9,-10.1,2.9);locker(-10.6,-5.6,180);[pipe([(-21.8,y,2.9),(-10.2,y,2.9)],.06,('metal','brass')[i]) for i,y in enumerate((2.6,2.3))];lm(-18.0,-.2,'ice',.6);lm(-12.8,-4.4,'green',.45);lm(-16,-5.6,'dead')
for x in(-17.6,):D.sheet(lambda u,v:V((x+.10*math.sin(u*22)*(1-.3*v),-6.7+3.2*u,2.7-2.45*v)),40,2,'curtain',lambda u,v:(u,v));D.tube([(x,-6.8,2.72),(x,-3.4,2.72)],.02,'metal',5)
# treatment
m=T(16,-1.8,90);S.box((0,0,.45),(.62,.62,.12),'wood',.02,m);S.box((-.32,0,.95),(.10,.60,1.0),'wood',.02,m);[S.box((.02,s*.33,.68),(.56,.08,.06),'wood',.01,m) for s in(-1,1)];[S.box((a*.26,b*.26,.2),(.08,.08,.4),'wood',0,m) for a in(-1,1) for b in(-1,1)];D.cyl((-.20,0,1.62),.17,.16,'brass',16,.10,m);D.tube([m@V((-.2,0,1.7)),m@V((-.2,0,2.4)),m@V((-1.6,.4,2.6)),m@V((-2.2,.6,1.4))],.02,'dark',5);[D.box((.02,s*.33,.73),(.10,.12,.04),'red',.01,m) for s in(-1,1)];D.cyl((16,-1.8,.012),1.5,.02,'dark',28)
m=T(21.3,-1.6,180);S.box((0,0,.8),(.7,2.4,1.6),'gen',.03,m);[D.cyl((.36,-.8+.4*i,1.2),.12,.03,'cream',14,ax='x',m=m) for i in range(5)];[D.cyl((.37,-.8+.4*i,.8),.03,.03,'glow_red' if i%2 else 'glow_green',8,ax='x',m=m) for i in range(5)]
L['tables']=[];bench(21.3,1.6,180,2.2);bench(10.9,-3.0,0,2.6);shelf(12.8,-6.6,90,2.2);locker(10.7,1.6,0);lm(16,-.4,'ice',.9);lm(13,-5,'dead');lm(19,-5,'red',.5);shards(18.6,.8,.8)
# her theatre
D.box((0,15.4,.0),(15.8,3.2,.05),'red',0) if 0 else 0
for s in(-1,1):
    D.sheet(lambda u,v,s=s:V((s*(7.8-3.0*u)*1.0,14.3+.14*math.sin(u*44),5.4*(1-v)) if s<0 else (s*(4.8+3.0*u),14.3+.14*math.sin(u*44),5.4*(1-v))),46,3,'red',lambda u,v:(u,v))
    D.sheet(lambda u,v,s=s:V((s*(7.85-.12*math.sin(u*70)),7.3+6.6*(u if s>0 else 1-u),6.2*(1-v))),60,2,'stripe',lambda u,v:(u*3,v*2))
D.sheet(lambda u,v:V((-7.8+15.6*(u),14.25+.10*math.sin(u*90),6.3-(1.0+.35*abs(math.sin(u*pi*6)))*(v))),96,2,'red',lambda u,v:(u,v));D.box((0,14.2,6.2),(15.6,.12,.2),'brass',.02)
L['win']=[[-6.9,8.4],[6.9,8.4],[-6.6,13.2],[6.6,13.2],[0,16.3]]
for x,y in L['win']:S.box((x,y,.35),(.5,.5,.7),'wood',.02);S.cyl((x,y,.86),.17,.42,'red',14,ax='x');D.cyl((x-.25,y,.86),.24,.04,'metal',14,ax='x');D.cyl((x+.25,y,.86),.24,.04,'metal',14,ax='x')
S.cyl((0,9.4,.42),.32,.84,'red',18,.26);D.cyl((0,9.4,.86),.34,.05,'brass',18);L['ped']=[0,9.4]
for r_ in range(1):
    for x in(-5.2,-3.7,3.7,5.2):wchair(x,8.4+.0*r_,90);L['crowd'].append([x,8.45,0,90])
for i in range(9):x=-7+14*i/8;D.sph((x,14.0,5.0),.10,'glow_red' if i%2 else 'glow_warm',seg=8)
L['lamps']+=[[-4,14.0,'warm',4.8,.8],[4,14.0,'warm',4.8,.8],[0,9.6,'warm',5.4,.5],[-6,10.5,'red',4.6,.6],[6,10.5,'red',4.6,.6]];S.box((0,17.0-.12,1.15),(1.5,.06,2.3),'dark',.02);L['exit']=[0,16.8-1.2];text(D,'WAY OUT',.2,T(0,16.80,0,2.5),'exitg');D.sheet(lambda u,v:V((-1.0+2*u,16.72+.05*math.sin(u*30),2.35*(1-v))),20,1,'rug',lambda u,v:(u,v)) if 0 else 0
# corridors
for a in((-20,-9,'dead',1),(-14,-9,'green',.55),(-3,-9,'warm',.4),(5.4,-9,'dead',1),(13,-9,'teal',.55),(20,-9,'red',.45),(-20,5,'red',.5),(-12,5,'dead',1),(-5.4,5,'teal',.55),(4,5,'warm',.45),(12,5,'dead',1),(19,5,'green',.55),(-9,-2,'dead',1,90),(-9,1.6,'purple',.5,90),(9,-4,'purple',.45,90),(9,1.4,'dead',1,90),(-9,13,'green',.5,90),(9,11,'red',.5,90)):lm(*a)
for y in(-10.8,6.8):[pipe([(-21.8,y-.13*i*(1 if y<0 else 1),3.0),(21.8,y-.13*i,3.0)],.04,('metal','red')[i]) for i in range(2)]
for a in((-21.2,-9.8,10,.9),(21.2,-8.0,20,.9),(-9.5,16.2,5,.8),(9.4,8.0,12,.8)):crate(*a)
wchair(-7.0,-8.0,40);wchair(16.0,4.0,190);wchair(-17,6.2,10);locker(21.4,-10.2,180);locker(-21.4,4.0,0);locker(9.4,16.4,-90);locker(-6.4,6.4,-90) if 0 else 0
for i in range(30):   # thread left on the walls and ceiling
    x=rng(-21,21);y=random.choice((-9,5))+rng(-1.7,1.7);D.tube([(x,y,3.2),(x+rng(-.1,.1),y,3.2-rng(.3,1.0))],.006,'red',3)
# ---------------- her threads: x0,y0,x1,y1,mode,h0,h1,period,phase   mode 0 still, 1 up and down, 2 blinks ----------------
th=lambda x0,y0,x1,y1,mo,h0,h1=0,p=6,f=0:L['thr'].append([x0,y0,x1,y1,mo,h0,h1,p,f])
th(-5.4,-10.9,-5.4,-7.1,0,1.28);th(5.0,-10.9,5.0,-7.1,1,.08,1.95,7,0);th(10.6,-10.9,10.6,-7.1,1,.08,1.95,6,2);th(12.2,-10.9,12.2,-7.1,1,.08,1.95,6,3.4) if 0 else 0
th(-11.6,-10.9,-11.6,-7.1,1,.08,1.95,6.5,1);th(17.0,-10.9,17.0,-7.1,0,1.28)
th(-9.9,-4.0,-8.1,-4.0,1,.08,1.95,6,0);th(-9.9,-.6,-8.1,-.6,0,1.28);th(9.9,-1.0,8.1,-1.0,0,.85);th(9.9,-5.0,8.1,-5.0,1,.08,1.95,5.5,2)
th(-15.0,3.1,-15.0,6.9,1,.08,1.95,6.5,0) if 0 else th(-19.6,3.1,-19.6,6.9,0,.85);th(-7.0,3.1,-7.0,6.9,1,.08,1.95,6,1);th(-4.4,3.1,-4.4,6.9,1,.08,1.95,6,3.2);th(5.4,3.1,5.4,6.9,0,1.28);th(12.6,3.1,12.6,6.9,1,.08,1.95,6,2)
th(-9.9,8.6,-8.1,8.6,1,.08,1.95,5,0);th(9.9,12.0,8.1,12.0,0,1.28)
for i,(y,f) in enumerate(((8.9,0),(10.9,2.2),(13.0,4.0))):th(-19.4,y,-13.2,y,1,.08,1.95,6.6,f)
for i,(x,f) in enumerate(((12.6,0),(14.2,2.1),(17.2,1.0),(18.9,3.0))):th(x,7.2,x,15.2,1,.08,1.95,6.4,f)
th(-21.8,-1.0,-10.2,-1.0,1,.5,2.0,6.4,0);th(-21.8,-3.9,-10.2,-3.9,1,.5,2.0,6.4,2.6);th(-12.4,-6.8,-12.4,2.8,0,1.28)
for i,(x,f) in enumerate(((13.4,0),(14.6,1.5),(17.6,.7),(18.8,2.2))):th(x,-6.8,x,2.8,2,.95,0,4.2,f)
nT=len(L['thr'])
for a in((-7.6,10.6,7.6,10.6,1,.08,1.95,6,0),(-7.6,12.0,7.6,12.0,1,.08,1.95,6,3),(-3.4,7.4,-3.4,14,1,.08,1.95,7,1),(3.4,7.4,3.4,14,1,.08,1.95,7,4.5),(-5.4,7.4,-5.4,14.2,0,1.28),(5.4,7.4,5.4,14.2,0,1.28)):th(*a)
L['nT']=nT
L['parts']=[[-20.0,16.3+.0,'drum'],[15.6,10.75,'dancer'],[-20.4,-4.6+.0,'comb'],[16,-2.0,'key']];L['parts']=[[-16.6,15.6,.02,'drum'],[15.6,10.72,.62,'dancer'],[-20.4,-6.1,.02,'comb'],[16.0,-1.75,.53,'key']]
N=lambda x,y,z,k:L['notes'].append([round(x,2),round(y,2),z,k])
N(2.4,-14.2,1.17,'admit');N(-11.4,-14.6,.80,'record');N(20.0,-12.0,.90,'maker');N(-12.9,9.9,.02,'nurse');N(12.6,10.4,.02,'crayon');N(21.2,1.2,.92,'doctor')
L['balls']=[[-20.6,-12.6],[-14.8,8.0],[20.0,9.0],[-11.0,1.6],[12.2,-.6],[21.0,5.8]]
L['bat']=[[6.9,-11.9],[-21.0,-13.6],[12.8,-14.4],[-14.4,12.0],[18.0,16.0],[-10.9,-2.6],[20.8,-6.2],[-.8,1.9]]
L['nodes']=[[-20,-9],[-14,-9.4],[-8.8,-9],[-3,-8.8],[3,-9.4],[8,-9],[14,-9],[19.5,-8.8],[-9,-6],[-9,1.6],[9,-3],[9,1.8],[-20.6,5.4],[-16,5],[-10,5],[-2,5],[2.6,5],[8,5],[14.4,5.6],[20,5.2],[-9,11],[9,10],[-16.4,11],[-16.4,8.4],[15.8,8.6],[19,11],[-17.4,-1.6] if 0 else [-17.6,1.0],[-13.2,-2.4],[12.4,1.6],[19.6,-3.6],[13.2,-1.6],[-14,-12.4],[13.6,-14.0],[0,-13]]
L['mar']=[[[-20,-9],[19.4,-8.8]],[[-20,5.4],[20,5.2]],[[-9,-6],[-9,14.6]]]
# parts that move
Dr=B();[Dr.box((e*.33,0,1.12),(.64,.06,2.24),'red',.012) for e in(-1,1)];[Dr.box((e*.33,s*.04,z),(.44,.02,.8),'brass',.01) for e in(-1,1) for s in(-1,1) for z in(.65,1.65)]
Bx=B();Bx.box((0,0,.11),(.36,.26,.22),'wood',.02);Bx.box((0,0,.225),(.33,.23,.012),'brass',.004);Bx.box((0,.15,.34),(.36,.02,.24),'wood',.01);Bx.box((0,.135,.34),(.30,.01,.18),'mirror',0)
Dm=B();Dm.cyl((0,0,.045),.04,.20,'brass',16,ax='x');[Dm.sph((rng(-.09,.09),.041*math.cos(a),.045+.041*math.sin(a)),.005,'cream',seg=4) for a in[rng(0,6.28) for _ in range(46)]]
Da=B();Da.cyl((0,0,.02),.035,.02,'brass',12);Da.cyl((0,0,.11),.055,.06,'pink',12,.012);Da.cyl((0,0,.07),.006,.09,'cream',6);Da.sph((0,0,.175),.018,'cream',seg=8);Da.tube([(0,0,.15),(.03,0,.18),(0,0,.22)],.005,'cream',4);Da.tube([(0,0,.15),(-.03,0,.18),(0,0,.22)],.005,'cream',4)
Cb=B();Cb.box((0,0,.02),(.20,.03,.02),'brass',.003);[Cb.box((-.09+.0095*i,-.045,.022),(.006,.07,.006),'metal',0) for i in range(20)]
Kw=B();Kw.cyl((0,0,.05),.010,.10,'brass',8);[Kw.tube([(s*.035+.03*math.cos(a),0,.125+.03*math.sin(a)) for a in[2*pi*i/12 for i in range(13)]],.008,'brass',5) for s in(-1,1)]
Sc=B()
for s in(-1,1):Sc.box((0,0,0),(.24,.026,.006),'metal',.002,M.Translation((.09,s*.012,.012+s*.004))@M.Rotation(s*.10,4,'Z'));Sc.tube([(-.10+.045*math.cos(a),s*.055+.038*math.sin(a),.012) for a in[2*pi*i/12 for i in range(13)]],.008,'red',5);Sc.tube([(-.03,s*.004,.012),(-.075,s*.03,.012)],.008,'red',5)
Nt=B();Nt.box((0,0,.004),(.22,.30,.006),'cream',0)
for b,n in((S,'solid'),(D,'deco'),(X,'xnav'),(F,'far'),(Dr,'tdoor'),(Bx,'mbox'),(Dm,'drum'),(Da,'dancer'),(Cb,'comb'),(Kw,'wkey'),(Sc,'scissors'),(Nt,'note')):b.save(n)
bpy.ops.wm.save_as_mainfile(filepath='parts.blend');json.dump(L,open('L.json','w'));print(sum(TR.values()),'tris');print(len(L['thr']),'threads',nT,len(L['hides']),'lockers')
