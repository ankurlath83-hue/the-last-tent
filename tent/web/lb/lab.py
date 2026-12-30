import bpy,bmesh,math,random,json,numpy as np
from mathutils import Vector as V,Matrix as M
src=open('/home/claude/tent/level.py').read();TR={};exec(src[:src.index("TR={};wipe()")].replace("bpy.ops.export_scene.gltf(filepath=OUT+name","0 and bpy.ops.export_scene.gltf(filepath=OUT+name"));TR={};random.seed(5);TILE.update(tile=2,conc=4,metal=1.4,plank=2.4);bpy.ops.wm.read_factory_settings(use_empty=True);pi=math.pi
FONT=bpy.data.fonts.load('/home/claude/tent/ui/rye.ttf')
GL=lambda n:n.startswith('glow') or n in('screen','bulb','exitg')
class BD(B):
    def add(s,bm2,n,*a,**k):return B.add(F if GL(n) else s,bm2,n,*a,**k)
F=B();S,D,X=BD(),BD(),B()
T=lambda x,y,yaw=0,z=0:M.Translation((x,y,z))@M.Rotation(math.radians(yaw),4,'Z')
rng=lambda a,b:random.uniform(a,b)
def text(b,s,size,m,n):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=FONT;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=0;c.resolution_u=1;o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));k=bmesh.new();k.from_mesh(me);bpy.data.objects.remove(o);b.add(k,n,m@M.Rotation(pi/2,4,'X'))
L=dict(start=[-20.4,-14.6],lamps=[],hides=[],jars=[],bottles=[],tanks=[],water=[],glass=[],tables=[],nodes=[],gate=[0,16,1.2])
MAP='''GGGGGGccLLLLLLccCCCCCC
GGGGGGccLLLLLLccCCCCCC
GGGGGGccccccccccCCCCCC
GGGGGGccccccccccCCCCCC
GGGGGGcTTTTTTTTcCCCCCC
SSSSSScTTTTTTTTcCCCCCC
SSSSSScTTTTTTTTcAAAAAA
SSSSSScTTTTTTTTcAAAAAA
SSSSSScTTTTTTTTcOOOOOO
RRRRRRcTTTTTTTTcOOOOOO
RRRRRRcTTTTTTTTcOOOOOO
RRRRRRccccccccccOOOOOO
RRRRRRccccccccccOOOOOO
RRRRRR..WWWWWW..OOOOOO
RRRRRR..WWWWWW..OOOOOO
RRRRRR..WWWWWW..OOOOOO'''.split('\n')
at=lambda r,c:MAP[r][c] if 0<=r<16 and 0<=c<22 else '.'
DOOR={('v',12,6),('h',9,2),('v',6,6),('h',5,3),('v',3,6),('h',2,8),('h',2,13),('v',2,16),('h',6,19),('v',7,16),('h',8,18),('v',12,16),('v',6,7),('v',9,7),('v',8,15),('h',11,9),('h',4,11),('h',13,9),('h',13,12)}
LIFT={('h',0,10),('h',0,11)};L['doors']=[]
def wall(kind,r,c,a,b):
    x0,y0=(-22+2*c,16-2*r)
    m=T(x0,y0-1,90) if kind=='v' else T(x0+1,y0,0);H=4.2 if 'T' in(a,b) else 3.0;n='conc' if 'G' in(a,b) or 'A' in(a,b) else 'tile'
    if (kind,r,c) in LIFT:return
    if (kind,r,c) in DOOR:
        p=m@V((0,0,0));L['doors'].append([round(p.x,2),round(p.y,2),kind])
        for s in(-1,1):S.box((s*.84,0,1.12),(.34,.2,2.24),n,0,m);S.box((s*.70,0,1.12),(.10,.28,2.24),'metal',.012,m)
        S.box((0,0,(H+2.24)/2),(2.02,.2,H-2.24),n,0,m);S.box((0,0,2.27),(1.5,.28,.10),'metal',.012,m)
        for s in(-1,1):D.box((0,s*.125,2.52),(.62,.03,.2),'dark',.006,m)
        for s in(-1,1):text(D,{'G':'GENERATOR','L':'LIFT','C':'COLD STORE','S':'REST ROOM','R':'RECEPTION','T':'TANK HALL','O':'OPERATING','A':'ARCHIVE','W':'WASH ROOM','c':'WAY OUT' if 'L' in(a,b) else 'CORRIDOR'}[(a if (s>0)==(kind=='h') else b) if 0 else (b if (s>0) else a)],.095,m@T(0,s*.143,0 if s<0 else 180,2.52),'exitg')
        return
    S.box((0,0,H/2),(2.02,.2,H),n,0,m)
    for s in(-1,1):D.box((0,s*.106,1.28),(2.02,.012,.09),'gen',0,m);D.box((0,s*.11,.07),(2.02,.03,.14),'dark',0,m)
for r in range(17):
    for c in range(23):
        a,b=at(r,c-1),at(r,c)
        if r<16 and a!=b:wall('v',r,c,a,b)
        a,b=at(r-1,c),at(r,c)
        if c<22 and a!=b:wall('h',r,c,a,b)
for r in range(16):
    for c in range(22):
        k=MAP[r][c]
        if k=='.':continue
        x,y=-22+2*c,14-2*r;q=lambda z,n,up:D.sheet((lambda u,v:V((x+2*u,y+2*v,z))) if up else(lambda u,v:V((x+2*(1-u),y+2*v,z))),2,2,n,(lambda u,v:((x+2*u)/TILE[n],(y+2*v)/TILE[n])) if up else(lambda u,v:((x+2*(1-u))/TILE[n],(y+2*v)/TILE[n])))
        q(0,'tile' if k in'OCW' else 'conc',1);q(4.2 if k=='T' else 3.0,'conc',0)
# ---------------- things ----------------
def pipe(pts,r=.06,n='metal'):D.tube([V(p) for p in pts],r,n,7)
def locker(x,y,yaw,hide=True):
    m=T(x,y,yaw);d,w,h=.76,1.0,2.08
    S.box((-d/2+.015,0,h/2),(.03,w,h),'gen',.004,m);[S.box((0,s*(w/2-.015),h/2),(d,.03,h),'gen',.004,m) for s in(-1,1)];S.box((0,0,.05),(d,w,.1),'gen',.006,m);S.box((0,0,h),(d+.02,w+.02,.05),'gen',.01,m)
    for s in(-1,1):
        yy=s*w/4
        for e in(-1,1):S.box((d/2,yy+e*(w/4-.035),h/2),(.03,.05,h-.14),'gen',.004,m)
        S.box((d/2,yy,.62),(.025,w/2-.06,1.0),'gen',.003,m);S.box((d/2,yy,h-.16),(.025,w/2-.06,.16),'gen',.003,m)
        for i in range(9):S.box((0,0,0),(.01,w/2-.1,.06),'gen',0,m@M.Translation((d/2,yy,1.18+i*.075))@M.Rotation(.7,4,'Y'))
        D.box((d/2+.03,s*.05,1.05),(.03,.02,.14),'brass',.004,m)
    if hide:L['hides'].append([x,y,yaw])
def desk(x,y,yaw,w=1.8,n='wood'):
    m=T(x,y,yaw);S.box((0,0,.76),(.8,w,.05),n,.01,m);[S.box((0,s*(w/2-.2),.37),(.7,.36,.74),n,.01,m) for s in(-1,1)];[D.box((.36,s*(w/2-.2),.2+.24*i),(.02,.30,.2),'dark',.004,m) for s in(-1,1) for i in range(3)];return m
def bench(x,y,yaw,w=2.4):   # steel lab bench
    m=T(x,y,yaw);S.box((0,0,.88),(.75,w,.05),'metal',.012,m);S.box((-.05,0,.42),(.6,w-.1,.82),'white',.01,m);[D.box((.26,-w/2+.35+.6*i,.45),(.02,.52,.66),'cream',.006,m) for i in range(int((w-.1)/.6))];return m
def flask(m,k=0,glow=None):
    D.cyl((0,0,.07),.065,.13,'glassy',10,.03,m);D.cyl((0,0,.17),.02,.1,'glassy',8,m=m);D.cyl((0,0,.05),.058,.075,glow or 'liquid',10,.04,m)
def monitor(m,on=True):D.box((0,0,.24),(.36,.42,.36),'cream',.03,m);D.box((.185,0,.25),(.01,.32,.25),'screen' if on else 'dark',.004,m);D.box((0,0,.03),(.26,.3,.06),'cream',.01,m);D.box((.38,0,.015),(.16,.38,.03),'cream',.006,m)
def chair(x,y,yaw,fall=False):
    m=T(x,y,yaw)@(M.Translation((0,0,.24))@M.Rotation(1.45,4,'X') if fall else M());S.box((0,0,.45),(.42,.42,.05),'gen',.012,m);S.box((-.2,0,.8),(.04,.40,.4),'gen',.012,m);[S.tube([m@V((a*.18,b*.18,0)),m@V((a*.18,b*.18,.44))],.014,'metal',5) for a in(-1,1) for b in(-1,1)];[D.tube([m@V((-.2,b*.17,.44)),m@V((-.2,b*.17,.64))],.014,'metal',5) for b in(-1,1)]
def shelf(x,y,yaw,w=1.9,full=1,h=2.15):
    m=T(x,y,yaw);[S.box((a*.2,b*(w/2-.02),h/2),(.035,.035,h),'metal',0,m) for a in(-1,1) for b in(-1,1)]
    for z in(.15,.65,1.15,1.65,h-.05):S.box((0,0,z),(.45,w,.03),'metal',.004,m)
    for z in(.17,.67,1.17,1.67):
        yy=-w/2+.16
        while yy<w/2-.12:
            k=random.random();q=m@M.Translation((rng(-.05,.08),yy,z))
            if full==1:
                if k<.5:D.cyl((0,0,.13),.075,.26,'glassy',10,m=q);D.cyl((0,0,.10),.066,.18,'liquid',10,m=q);D.cyl((0,0,.27),.08,.03,'dark',10,m=q);D.sph((0,0,.1),.045,'flesh',(1,.8,1.3),seg=7,m=q);yy+=.19
                elif k<.75:D.box((0,0,.11),(.26,.17,.22),'wood',.006,q);yy+=.22
                else:yy+=.2
            else:
                if k<.8:l=rng(.18,.4);hh=rng(.22,.32);D.box((0,l/2-.08,hh/2),(.3,l,hh),random.choice(('wood','cream','red','gen','dark')),.004,q);yy+=l+.03
                else:yy+=.25
def barrel(x,y,n='gen'):S.cyl((x,y,.44),.29,.88,n,16);[D.cyl((x,y,z),.305,.04,'metal',16) for z in(.03,.3,.6,.87)]
def tank(x,y,st):   # st 0 whole with creature, 1 empty, 2 broken
    S.cyl((x,y,.28),.86,.56,'dark',22,.80);D.cyl((x,y,.58),.80,.07,'brass',22);D.cyl((x,y,3.2),.80,.6,'dark',22,.84);D.cyl((x,y,2.9),.80,.07,'brass',22);[D.tube([(x+.3*math.cos(a),y+.3*math.sin(a),3.45),(x+.34*math.cos(a),y+.34*math.sin(a),4.2)],.07,'metal',6) for a in(0,2.1,4.2)]
    for i in range(4):a=i*pi/2+.5;D.box((x+.80*math.cos(a),y+.80*math.sin(a),1.74),(.05,.05,2.3),'metal',0)
    D.box((x+.84,y,.36),(.10,.34,.2),'metal',.02);D.cyl((x+.90,y+.08,.38),.03,.02,'glow_green' if st<2 else 'glow_red',8,ax='x');X.cyl((x,y,1),.82,2,'dark',20);L['tanks'].append([x,y,st])
    if st==2:
        for i in range(16):
            a=2*pi*i/16;h=rng(.1,.75)
            if rng(0,1)<.8:k=bmesh.new();vs=[k.verts.new(p) for p in((x+.76*math.cos(a-.17),y+.76*math.sin(a-.17),.6),(x+.76*math.cos(a+.17),y+.76*math.sin(a+.17),.6),(x+.76*math.cos(a+rng(-.1,.1)),y+.76*math.sin(a+.05),.6+h))];k.faces.new(vs);B.add(D,k,'glassy')
        shards(x+.9,y-.7,1.25)
def shards(x,y,r):
    L['glass'].append([round(x,2),round(y,2),r])
    for i in range(int(46*r)):
        a,q=rng(0,2*pi),r*math.sqrt(rng(0,1));s=rng(.03,.13);k=bmesh.new();c=V((x+q*math.cos(a),y+q*math.sin(a),.012));t=rng(0,6.28);k.faces.new([k.verts.new(c+V((s*math.cos(t+j*2.1+rng(-.3,.3)),s*math.sin(t+j*2.1),rng(0,.05)))) for j in range(3)]);B.add(D,k,'glassy')
def water(x0,y0,x1,y1):L['water'].append([x0,y0,x1,y1])
def lamp(x,y,c,k=1,yaw=0,z=3.0,vis=1):
    m=T(x,y,yaw,z);D.box((0,0,-.05),(1.25,.2,.09),'metal',.012,m)
    if vis:D.cyl((0,0,-.12),.035,1.1,'glow_'+c if c!='dead' else 'cream',8,ax='x',m=m)
    if c!='dead':L['lamps'].append([x,y,c,round(z-.12,2),k])
def bottle(x,y,z=0):L['bottles'].append([x,y,z])
# tank hall
for i,(x,y,s) in enumerate(((-5.6,5.4,0),(-2,5.4,2),(2,5.4,0),(5.6,5.4,0),(-5.6,-3.4,1),(-2,-3.4,0),(2,-3.4,0),(5.6,-3.4,2))):tank(x,y,s)
S.cyl((0,1.4,.5),1.05,1.0,'dark',26,.95);D.cyl((0,1.4,1.02),.98,.08,'brass',26);S.cyl((0,1.4,1.9),.42,1.8,'metal',18);D.cyl((0,1.4,3.4),.6,1.6,'dark',18,.9);[D.tube([(.5*math.cos(a),1.4+.5*math.sin(a),1.1),(.72*math.cos(a),1.4+.72*math.sin(a),1.9),(.5*math.cos(a),1.4+.5*math.sin(a),2.8)],.05,'red' if i%2 else 'metal',7) for i,a in enumerate([.4+j*1.05 for j in range(6)])]
m=T(0,.05,-90);S.box((0,0,.5),(.55,1.7,1.0),'gen',.03,m);S.box((-.05,0,1.12),(.4,1.6,.3),'gen',.03,m);[D.cyl((.02,-.5+.5*i,1.28),.10,.10,'dark',14,m=m) for i in range(3)];D.box((.285,0,.72),(.02,1.4,.4),'dark',.01,m);text(D,'SAMPLES',.16,m@T(.30,0,90,.8),'exitg');[D.cyl((.29,-.5+.25*i,.6),.025,.02,'glow_red' if i%2 else 'glow_green',8,ax='x',m=m) for i in range(5)]
L['mach']=[0,-.95];L['slots']=[[-.5,.03,1.33],[0,.03,1.33],[.5,.03,1.33]]
for a in((-7.3,1,'green',.9,90),(7.3,1,'green',.9,90),(0,-1.6,'green',.8,0),(0,6.9,'dead',1,0),(-4,-5.2,'dead',1,0)):lamp(a[0],a[1],a[2],a[3],a[4],4.2)
water(-7.9,-5.8,-2.6,-1.2);shards(6.7,-1.4,1.0);bottle(-7.4,3.4);bottle(7.3,3.2);chair(-3.8,-1.0,40,True);chair(3.4,.2,200)
[pipe([(-7.8,y,3.9),(7.8,y,3.9)],.09) for y in(-5.6,7.6)];[pipe([(x,-5.8,4.0),(x,7.8,4.0)],.06,'red') for x in(-3.8,3.8)]
# reception (start)
m=desk(-14.2,-7.2,180,3.0);S.box((-.42,0,.6),(.08,3.0,1.2),'wood',.02,m);D.box((-.42,0,1.22),(.3,3.1,.05),'dark',.01,m);monitor(m@T(.0,.6,180,.79),False);[D.box((rng(-.2,.2),-.9+.2*i,.80),(.21,.3,.01),'cream',0,m@M.Rotation(rng(-.1,.1),4,'Z')) for i in range(4)];chair(-12.8,-6.9,150)
[chair(-21.3,-6.2-.62*i,0) for i in range(4)];locker(-13.6,-15.5,90);shelf(-16.5,-15.6,90,2.2,0);barrel(-10.6,-14.9);S.box((-20.6,-2.55,.35),(1.4,.6,.7),'plank',.01)
D.box((-16,-2.13,2.3),(4.4,.04,1.0),'dark',.01);text(D,'LABORATORY 4',.42,T(-16,-2.17,0,2.5),'exitg');text(D,'QUIET PLEASE. IT CANNOT SEE YOU.',.17,T(-16,-2.17,0,2.08),'exitg')
lamp(-19.5,-12,'ice',.55);lamp(-14.5,-9.5,'green',.8);lamp(-13,-13.4,'dead');bottle(-12.4,-15.2);bottle(-14.0,-8.0,.79)
D.box((-22+.16,-14.6,1.1),(.1,1.6,2.2),'metal',.02);text(D,'NO WAY BACK',.16,T(-21.76,-14.6,90,2.0),'red')
# rest room
L['axo']=[-19.6,3.4,-50];D.box((-18.6,2.6,.01),(4.6,3.4,.02),'rug',.004);D.box((-18.6,2.6,.014),(4.0,2.8,.02),'cream',.004);D.box((-18.6,2.6,.018),(3.7,2.5,.02),'rug',.004)
for a in((-15.2,5.3,-90),(-13.0,5.3,-90)):
    m=T(*a);S.box((0,0,.28),(.85,1.7,.36),'red',.10,m);S.box((-.36,0,.62),(.22,1.7,.62),'red',.09,m);[S.box((0,s*.78,.45),(.8,.2,.5),'red',.08,m) for s in(-1,1)]
m=T(-14.1,3.8);S.cyl((0,0,.22),.45,.44,'wood',16,m=m);D.cyl((0,0,.46),.5,.04,'wood',18,m=m);[flask(m@T(.2*math.cos(i*2),.2*math.sin(i*2),0,.48),glow='glow_warm' if i==0 else None) for i in range(3)]
for k in range(3):
    p=[(-21.8+i*.98,(5.7,2.2,-1.4)[k]-.0,2.86-.32*abs(math.sin(pi*i/2.4+k))) for i in range(13)];D.tube(p,.012,'dark',3)
    for i,q in enumerate(p):
        b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=6,v_segments=4,radius=.05);F.add(b,'bulb',M.Translation((q[0],q[1],q[2]-.07)),smooth=True)
shelf(-10.9,-.6,180,1.8,0);shelf(-10.9,4.4,180,1.8,0);[L['lamps'].append([x,y,'warm',2.6,k]) for x,y,k in((-18.8,2.6,.8),(-13.5,3.2,.55),(-15.5,-.8,.45))]
for i in range(3):S.box((-21.3,-.9+.02*i,.2+.4*i),(.7-.1*i,1.1-.2*i,.4),'plank',.01)
# generator room, half under water
def gen(x,y,yaw):
    m=T(x,y,yaw);S.box((0,0,.2),(1.5,3.0,.4),'dark',.03,m);S.box((0,.5,.95),(1.1,1.7,1.1),'gen',.06,m);S.cyl((0,-.95,.95),.52,1.1,'red',20,ax='y',m=m);[D.box((0,.0+.22*i,1.52),(.9,.1,.09),'dark',.02,m) for i in range(5)];D.tube([m@V((.3,1.0,1.4)),m@V((.3,1.0,2.6)),m@V((.3,2.0,2.8))],.09,'metal',8);D.cyl((0,-1.52,.95),.3,.05,'brass',16,ax='y',m=m);[D.cyl((.56,.2+.3*i,1.2),.08,.03,'cream',12,ax='x',m=m) for i in range(3)]
gen(-19.6,12.4,0);gen(-16,12.4,0);water(-21.9,6.1,-13.0,15.9);[barrel(*p) for p in((-10.7,15.2,'red'),(-11.4,15.4),(-10.6,14.5),(-21.3,7.0,'red'))]
m=bench(-21.3,15.0,-0,1.6);L['jars'].append([-21.2,14.8,.92]);m=desk(-12.6,6.8,90,1.6,'metal')
[pipe([(-21.8,15.6-.2*i,2.7-.1*i),(-10.2,15.6-.2*i,2.7-.1*i)],.05+.02*i,('metal','red','brass')[i]) for i in range(3)];locker(-13.2,15.5,-90);lamp(-18,9.2,'red',.9);lamp(-12.4,11.8,'red',.8);bottle(-14.4,7.2);bottle(-10.6,11.0)
# lift lobby
for x0,w in((-3.55,4.9),(3.55,4.9)):S.box((x0,16,1.5),(w,.2,3.0),'tile',0)
S.box((0,16,2.65),(2.3,.2,.7),'tile',0);[S.box((s*1.08,15.98,1.15),(.14,.3,2.3),'metal',.02) for s in(-1,1)];D.box((0,15.98,2.33),(2.3,.3,.14),'metal',.02);D.box((0,15.86,2.62),(.7,.03,.26),'dark',.006);text(D,'LIFT',.2,T(0,15.83,0,2.62),'exitg')
for s in(-1,1):S.box((s*1.25,17.3,1.4),(.08,2.5,2.8),'metal',.01)
S.box((0,18.5,1.4),(2.6,.08,2.8),'metal',.01);D.box((0,17.3,.0),(2.5,2.5,.05),'metal',0);D.box((0,17.3,2.62),(2.5,2.5,.06),'metal',0);D.cyl((0,17.3,2.57),.28,.04,'glow_ice',16);L['lamps'].append([0,17.3,'ice',2.4,.5]);[D.box((s*1.19,17.3,1.0),(.04,2.2,.06),'brass',.01) for s in(-1,1)]
S.box((1.5,15.84,1.2),(.22,.06,.34),'metal',.01);D.cyl((1.5,15.80,1.25),.05,.03,'glow_red',10,ax='y');L['call']=[1.5,15.1];locker(-5.4,14.6,0);locker(5.4,14.6,180);lamp(-2.6,13.6,'green',.8);lamp(3,13.6,'dead');bottle(4.6,12.5)
# cold store
for i in range(5):
    x=12+2*i
    S.box((x,15.62,1.2),(1.9,.6,2.4),'metal',.01)
    for r_ in range(3):
        for s in(-1,1):D.box((x+s*.46,15.29,.45+.74*r_),(.84,.06,.66),'white',.02);D.box((x+s*.46,15.24,.55+.74*r_),(.3,.05,.05),'metal',.01);D.box((x+s*.46,15.255,.72+.74*r_),(.16,.012,.09),'cream',0)
D.box((18.9,14.6,.93),(.84,1.5,.06),'white',.02);S.box((18.9,14.55,.98),(.8,1.4,.04),'metal',.01)
L['tables']+=[[14,9.4,20],[18.4,10.4,-15]];L['jars'].append([18.9,14.4,1.02]);shelf(21.6,8.6,180,2.0);shelf(21.6,11.2,180,2.0);locker(20.9,4.5,90);shelf(10.5,14.0,0,1.8);barrel(10.7,5.0,'white');barrel(11.4,4.7,'white')
for i in range(18):   # plastic strips at the door
    k=bmesh.new();y0=11+(-.62+.073*i);h=rng(1.5,1.95);k.faces.new([k.verts.new(p) for p in((10.13,y0-.03,2.2),(10.13,y0+.03,2.2),(10.13+rng(-.03,.03),y0+.03,2.2-h),(10.13+rng(-.03,.03),y0-.03,2.2-h))]);B.add(D,k,'glassy')
lamp(13.4,11.6,'ice',1.0);lamp(19.4,8,'ice',.9);lamp(18.8,13.2,'dead');shards(15.6,12.6,.9);bottle(11.2,8.0);bottle(21.5,13.4)
# archive
for i in range(3):shelf(12.6+3.0*i,.9,90,2.4,0);shelf(12.6+3.0*i,1.45,-90,2.4,0)
m=desk(20.9,1.3,180,1.6);monitor(m@T(0,0,0,.79));chair(19.7,1.4,20)
for i in range(60):D.box((rng(10.4,21.4),rng(.3,3.7),.008+i*.0002),(.21,.3,.002),'cream',0,M()) if 0 else D.add((lambda k,x,y,a:(k.faces.new([k.verts.new((x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a),.006+i*.0003)) for u,v in((-.1,-.15),(.1,-.15),(.1,.15),(-.1,.15))]),k)[1])(bmesh.new(),rng(10.4,21.4),rng(.3,3.7),rng(0,6)),'cream')
lamp(14.6,2.9,'green',.55);lamp(20.4,2.8,'warm',.4,0,3.0);bottle(18.3,3.5)
# operating room
L['tables'].append([16,-7.4,90]);D.tube([(16,-7.4,3.0),(16,-7.4,2.5)],.05,'metal',8);D.cyl((16,-7.4,2.42),.62,.16,'white',24,.5);[D.cyl((16+.33*math.cos(a),-7.4+.33*math.sin(a),2.33),.13,.03,'glow_ice',12) for a in[i*pi/3 for i in range(6)]];L['lamps'].append([16,-7.4,'ice',2.2,1.3])
m=bench(21.3,-6,180,3.0);[flask(m@T(rng(-.2,.2),-1.2+.4*i,0,.905),glow='glow_green' if i==4 else None) for i in range(6)];m=bench(21.3,-9.6,180,3.0);monitor(m@T(-.05,.7,0,.905));L['jars'].append([21.2,-13.6,.93]);bench(21.3,-13.4,180,2.6)
m=T(14.3,-6.5,10);S.box((0,0,.8),(.5,.8,.03),'metal',.006,m);S.box((0,0,.3),(.5,.8,.03),'metal',.006,m);[S.tube([m@V((a*.22,b*.37,.05)),m@V((a*.22,b*.37,.95))],.013,'metal',5) for a in(-1,1) for b in(-1,1)];[D.box((-.1+.06*i,rng(-.1,.1),.83),(.015,.28,.012),'white',0,m) for i in range(5)]
for x in(13,19):
    D.sheet(lambda u,v:V((x+.10*math.sin(u*22)*(1-.3*v),-12.6+2.6*u,2.7-2.45*v)),40,2,'curtain',lambda u,v:(u,v));D.tube([(x,-12.7,2.72),(x,-9.9,2.72)],.02,'metal',5)
locker(10.9,-15.4,90);locker(12.2,-15.4,90);shelf(16.5,-15.6,90,2.2);water(14,-15.8,20.4,-12.4);lamp(12.4,-10.4,'green',.6);lamp(17.4,-13.4,'dead');shards(11.6,-8.8,.8);bottle(10.7,-5.2);bottle(13.2,-14.2)
# wash room
for i in range(3):locker(-4.8+1.15*i,-15.4,90,i==1)
for i in range(3):S.box((2.2+1.4*i,-15.5,.8),(.7,.55,.2),'white',.06);D.box((2.2+1.4*i,-15.86,1.6),(.6,.03,.8),'mirror',.01);D.tube([(2.2+1.4*i,-15.7,.9),(2.2+1.4*i,-15.7,1.12),(2.2+1.4*i,-15.5,1.12)],.02,'metal',6)
water(-1,-15.9,5.9,-12.4);lamp(0,-12.6,'green',.7);bottle(-5.5,-10.8);S.box((.2,-13.2,.25),(1.6,.4,.5),'wood',.02)
# corridors
for a in((-9,14,'red',.55,90),(-9,4.6,'green',.6,90),(-9,-3.6,'dead',1,90),(-7,-8,'green',.75,0),(0,-8,'dead',1,0),(7,-8,'green',.6,0),(9,-2,'green',.55,90),(9,5,'dead',1,90),(-4,10,'dead',1,0),(3.4,10,'green',.6,0),(9,12.6,'ice',.5,90)):lamp(*a[:5])
for y in(8.35,11.7):[pipe([(-9.7,y-.12*i,2.85-.02*i),(9.7,y-.12*i,2.85-.02*i)],.04+.012*i,('metal','brass')[i%2]) for i in range(2)]
for y in(-9.75,-6.3):[pipe([(-9.7,y+.13*i,2.82),(9.7,y+.13*i,2.82)],.05,('red','metal')[i%2]) for i in range(2)]
def duct(x0,y0,x1,y1):
    l=math.hypot(x1-x0,y1-y0);m=T((x0+x1)/2,(y0+y1)/2,math.degrees(math.atan2(y1-y0,x1-x0)));D.box((0,0,2.74),(l,.62,.44),'metal',.01,m);[D.box((-l/2+i*1.5,0,2.74),(.05,.68,.50),'metal',.008,m) for i in range(int(l/1.5)+1)];D.box((0,0,2.515),(.9,.42,.02),'dark',0,m)
duct(-9.6,10.4,9.6,10.4);duct(-9.6,-7.6,9.6,-7.6);duct(-9.45,-5.8,-9.45,7.6);duct(9.45,-5.8,9.45,7.6)
barrel(-9.5,7.4);barrel(9.5,-5.4,'red');barrel(8.9,-5.7);shards(-8.9,-1.2,.85);shards(-3.4,9.0,.95);shards(8.9,1.6,.8);water(3.8,8.1,8.8,11.9);water(-6.4,-9.9,-1.2,-7.2);bottle(-9.6,1.4);bottle(9.6,3.4);bottle(-9.5,-9.5);bottle(7.6,11.7);chair(-6.6,11.3,100,True);S.box((5.2,-9.5,.4),(1.5,.6,.8),'plank',.012);m=T(2.6,-6.4,5);S.box((0,0,.62),(1.9,.65,.08),'white',.03,m);[S.tube([m@V((a*.8,b*.26,0)),m@V((a*.8,b*.26,.6))],.02,'metal',5) for a in(-1,1) for b in(-1,1)]
L['nodes']=[[-7,-8],[0,-8.4],[7,-8],[-9,0],[-9,5],[9,0],[9,5],[-8,10],[0,9.6],[8,10],[0,13.4],[-6.6,1],[6.6,1],[-3.8,-1.4],[3.8,3],[-16,-10],[-12.4,-10],[-14.4,9.8],[-18,9.4],[13,7],[16.4,12.4],[19,6.4],[17.4,3],[13,-4.4],[16,-11],[19.6,-3.4],[0,-11.6]]
for x,y,a in L['tables']:X.box((0,0,.6),(.8,1.9,1.0),'dark',0,T(x,y,a))
X.cyl((-19.6,3.4,1),.5,2,'dark',12)
# parts that move
Ld=B();Ld.box((0,0,1.13),(.98,.06,2.26),'metal',.01);[Ld.box((0,s*.035,z),(.8,.01,.9),'metal',.006) for s in(-1,1) for z in(.6,1.65)]
Jr=B();Jr.cyl((0,0,.15),.085,.26,'glassy',16);Jr.cyl((0,0,.30),.092,.05,'brass',16);Jr.cyl((0,0,.02),.092,.04,'brass',16);Jr.cyl((0,0,.14),.07,.20,'glow_green',14);Jr.sph((0,0,.15),.045,'flesh',(1,.8,1.4),seg=10)
Bo=B();Bo.cyl((0,0,.10),.042,.2,'bottle',12);Bo.cyl((0,0,.23),.040,.07,'bottle',12,.016);Bo.cyl((0,0,.29),.016,.07,'bottle',8);Bo.cyl((0,0,.33),.019,.02,'dark',8);Bo.cyl((0,0,.11),.043,.08,'cream',12)
Lt=B()
for b,n in((S,'solid'),(D,'deco'),(X,'xnav'),(F,'far'),(Ld,'ldoor'),(Jr,'jar'),(Bo,'bottle')):b.save(n)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/tent/web/lb/parts.blend');json.dump(L,open('L.json','w'));print(TR,sum(TR.values()));print(len(L['bottles']),'bottles',len(L['hides']),'lockers',len(L['lamps']),'lamps')
