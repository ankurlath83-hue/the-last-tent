import bpy,bmesh,math,random,json,os
from mathutils import Vector as V,Matrix as M,noise
OUT='/home/claude/tent/src/';random.seed(7)
TILE=dict(stripe=4,board=3.6,dust=3,mud=3.5,plank=2.4,wood=1.2,metal=1.4,cloth=2)
def wipe(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n):
    m=bpy.data.materials.get('S_'+n) or bpy.data.materials.new('S_'+n);return m
class B:
    def __init__(s): s.bm=bmesh.new();s.uv=s.bm.loops.layers.uv.new('UVMap');s.ms=[]
    def mi(s,n):
        if n not in s.ms:s.ms.append(n)
        return s.ms.index(n)
    def boxuv(s,fs,n,rot=False):
        t=TILE.get(n,1)
        for f in fs:
            f.normal_update();a=[abs(c) for c in f.normal]
            for l in f.loops:
                p=l.vert.co
                if a[2]>=max(a[0],a[1]):u=(p.x,p.y)
                elif a[0]>a[1]:u=(p.y,p.z)
                else:u=(p.x,p.z)
                if rot:u=(u[1],u[0])
                l[s.uv].uv=(u[0]/t,u[1]/t)
    def add(s,bm2,n,m=M(),smooth=False,rot=False,keep=False):
        s0=len(s.bm.faces);mp={}
        l2=bm2.loops.layers.uv.active
        for v in bm2.verts:mp[v]=s.bm.verts.new(m@v.co)
        fs=[]
        for f in bm2.faces:
            try:g=s.bm.faces.new([mp[v] for v in f.verts])
            except ValueError:continue
            g.material_index=s.mi(n);g.smooth=smooth;fs.append(g)
            if keep and l2:
                for a,b in zip(g.loops,f.loops):a[s.uv].uv=b[l2].uv
        if not keep:s.boxuv(fs,n,rot)
        bm2.free();return fs
    def box(s,c,d,n,bev=.012,m=M(),rot=False):
        b=bmesh.new();bmesh.ops.create_cube(b,size=1);bmesh.ops.scale(b,vec=d,verts=b.verts)
        if bev:bmesh.ops.bevel(b,geom=b.edges[:],offset=min(bev,min(d)*.3),segments=2,affect='EDGES',profile=.6)
        return s.add(b,n,m@M.Translation(c),rot=rot)
    def cyl(s,c,r,h,n,seg=20,r2=None,m=M(),bev=0,ax='z'):
        b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
        R=M() if ax=='z' else M.Rotation(math.pi/2,4,'Y' if ax=='x' else 'X')
        if bev:bmesh.ops.bevel(b,geom=[e for e in b.edges if e.is_boundary or e.calc_face_angle(0)>1],offset=bev,segments=2,affect='EDGES')
        fs=s.add(b,n,m@M.Translation(c)@R,smooth=True)
        return fs
    def sph(s,c,r,n,sc=(1,1,1),fn=None,seg=24,m=M()):
        b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=seg,v_segments=seg*2//3,radius=r)
        for v in b.verts:
            v.co=V((v.co.x*sc[0],v.co.y*sc[1],v.co.z*sc[2]))
            if fn:v.co=fn(v.co)
        return s.add(b,n,m@M.Translation(c),smooth=True)
    def tube(s,pts,r,n,seg=7,m=M()):
        b=bmesh.new();rings=[]
        for i,p in enumerate(pts):
            t=(V(pts[min(i+1,len(pts)-1)])-V(pts[max(i-1,0)])).normalized();a=t.orthogonal().normalized();c=t.cross(a);rr=r(i/(len(pts)-1)) if callable(r) else r
            rings.append([b.verts.new(V(p)+(a*math.cos(k*2*math.pi/seg)+c*math.sin(k*2*math.pi/seg))*rr) for k in range(seg)])
        for A,C in zip(rings,rings[1:]):
            for k in range(seg):b.faces.new((A[k],A[(k+1)%seg],C[(k+1)%seg],C[k]))
        return s.add(b,n,m,smooth=True)
    def sheet(s,fn,nu,nv,n,uvf,both=False,th=0):
        b=bmesh.new();l=b.loops.layers.uv.new('UVMap');g=[[b.verts.new(fn(i/nu,j/nv)) for j in range(nv+1)] for i in range(nu+1)]
        for i in range(nu):
            for j in range(nv):
                f=b.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
                for lp,(a,c) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))):lp[l].uv=uvf(a/nu,c/nv)
        return s.add(b,n,smooth=True,keep=True)
    def save(s,name,uv2=False):
        me=bpy.data.meshes.new(name);bmesh.ops.triangulate(s.bm,faces=s.bm.faces[:]);s.bm.to_mesh(me);tri=len(me.polygons);s.bm.free()
        for n in s.ms:me.materials.append(mat(n))
        o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
        for q in bpy.context.selected_objects:q.select_set(False)
        o.select_set(True);bpy.context.view_layer.objects.active=o
        if tri>20:
            try:bpy.ops.object.shade_smooth_by_angle(angle=.7)
            except Exception:pass
        bpy.ops.export_scene.gltf(filepath=OUT+name+'.glb',use_selection=True,export_format='GLB',export_tangents=False);print(name,tri,s.ms);TR[name]=tri
TR={};wipe()
# ================= building =================
H=3.6;info={'doors':[],'walls':0}
def wall(b,p,q,n,h=H,open_=(),th=.10,torn=True):
    """wall from p to q; openings as (centre distance, width, height)"""
    p,q=V((*p,0)),V((*q,0));L=(q-p).length;d=(q-p)/L;nn=V((-d.y,d.x,0));cuts=sorted((c-w/2,c+w/2,oh) for c,w,oh in open_);x=0;segs=[]
    for a,c,oh in cuts:segs+= [(x,a,0,h),(a,c,oh,h)];x=c
    segs.append((x,L,0,h))
    for a,c,z0,z1 in segs:
        if c-a<.05:continue
        if n=='stripe' or n=='cloth':
            nu=max(2,int((c-a)/.14));nv=max(3,int((z1-z0)/.45));sd=p.x*3+p.y
            def f(u,v,off=0):
                s_=a+(c-a)*u;z=z0+(z1-z0)*v;e=min(1,min(u*(c-a),(1-u)*(c-a))/.3)
                k=(math.sin(s_*5.2+sd)+.6*math.sin(s_*9.7+sd*2+z*.6))*.045*e*(1.15-.55*v)
                if z0==0 and v==0:z=0
                return p+d*s_+nn*(k+off)+V((0,0,z))
            for off,fl in ((.03,0),(-.03,1)):
                fs=b.sheet(lambda u,v:f(u,v,off),nu,nv,n,lambda u,v:((a+(c-a)*u)/4+sd*.13,(z0+(z1-z0)*v)/h))
                if fl:
                    for g in fs:g.normal_flip()
        else:
            mm=M.Translation(p)@M.Rotation(math.atan2(d.y,d.x),4,'Z')
            b2=b.box((0,0,0),(c-a,th,z1-z0),n,.008,M())
            for vv in {v for g in b2 for v in g.verts}:vv.co=mm@(vv.co+V(((a+c)/2,0,(z0+z1)/2)))
            for g in b2:
                for l in g.loops:
                    co=mm.inverted()@l.vert.co;l[b.uv].uv=(co.x/3.6+p.x*.1,co.z/h)
    for a,c,oh in cuts: # timber frame round every opening
        for s_ in (a,c):b.box((0,0,0),(.13,.24,oh+.12),'wood',.012,M.Translation(p+d*s_+V((0,0,(oh+.12)/2)))@M.Rotation(math.atan2(d.y,d.x),4,'Z'),rot=True)
        b.box((0,0,0),(c-a+.36,.24,.15),'wood',.012,M.Translation(p+d*((a+c)/2)+V((0,0,oh+.07)))@M.Rotation(math.atan2(d.y,d.x),4,'Z'))
    # posts and skirting along the wall
    k=max(1,round(L/3))
    for i in range(k+1):
        s_=L*i/k
        if any(a-.2<s_<c+.2 for a,c,_ in cuts):continue
        for sgn in (1,-1):b.box((0,0,0),(.11,.09,h),'wood',.014,M.Translation(p+d*s_+nn*(sgn*.10)+V((0,0,h/2)))@M.Rotation(math.atan2(d.y,d.x),4,'Z'),rot=True)
W=B();D=2.5
R=9;c=4.2 # octagon ring wall
pts=[(-R,-c),(-c,-R),(c,-R),(R,-c),(R,c),(c,R),(-c,R),(-R,c)]
for i in range(8):
    p,q=pts[i],pts[(i+1)%8];L=math.dist(p,q);flat=abs(p[0]-q[0])<.1 or abs(p[1]-q[1])<.1
    wall(W,p,q,'stripe',open_=[(L/2,2.6,D)] if flat else [])
O=13
wall(W,(-O,-O),(O,-O),'board');wall(W,(-O,O),(O,O),'board',open_=[(O,3.0,2.7)])
wall(W,(-O,-O),(-O,O),'board',open_=[(5,1.7,2.5),(20.5,1.7,2.5)]);wall(W,(O,-O),(O,O),'board',open_=[(5.5,1.7,2.5),(20,1.7,2.5)])
X=22
for s in (-1,1):
    wall(W,(s*X,-O),(s*X,O),'board');wall(W,(s*O,-O),(s*X,-O),'board');wall(W,(s*O,O),(s*X,O),'board');wall(W,(s*O,0),(s*X,0),'board',open_=[(6.5,1.7,2.5)])
# yard outside the gate
wall(W,(-1.9,O),(-1.9,O+7),'board',h=2.6);wall(W,(1.9,O),(1.9,O+7),'board',h=2.6)
W.save('walls')
F=B()
def floor(x0,x1,y0,y1,n,step=.5,amp=.02,mask=None):
    nx,ny=int((x1-x0)/step),int((y1-y0)/step);t=TILE[n]
    def f(u,v):
        x,y=x0+(x1-x0)*u,y0+(y1-y0)*v;return V((x,y,noise.noise(V((x*.7,y*.7,3)))*amp))
    F.sheet(f,nx,ny,n,lambda u,v:((x0+(x1-x0)*u)/t,(y0+(y1-y0)*v)/t))
floor(-O,O,-O,O,'mud',.5,.03);floor(-X,-O,-O,O,'plank',1,0);floor(O,X,-O,O,'plank',1,0);floor(-5,5,O,O+8,'mud',.5,.05)
F.sheet(lambda u,v:V((v*8.4*math.cos(u*2*math.pi),v*8.4*math.sin(u*2*math.pi),.05+.02*noise.noise(V((v*9*math.cos(u*6.283),v*9*math.sin(u*6.283),1))))),48,14,'dust',lambda u,v:(v*2.8*math.cos(u*2*math.pi),v*2.8*math.sin(u*2*math.pi)))
F.save('floors')
C=B() # canvas roofs
def roof(x0,x1,y0,y1,z,sag=.35):
    nx,ny=int((x1-x0)/.4),int((y1-y0)/.4)
    def f(u,v):
        x,y=x0+(x1-x0)*u,y0+(y1-y0)*v;return V((x,y,z-sag*(math.sin(math.pi*u)*math.sin(math.pi*v))**.6+.05*math.sin(x*4+y*1.3)))
    for g in C.sheet(f,nx,ny,'stripe',lambda u,v:((x0+(x1-x0)*u)/4,(y0+(y1-y0)*v)/9)):g.normal_flip()
for a in ((-O,O,R-.1,O),(-O,O,-O,-R+.1),(-O,-R+.1,-R,R),(R-.1,O,-R,R),(-X,-O,0,O),(-X,-O,-O,0),(O,X,0,O),(O,X,-O,0)):roof(*a,H+.02)
def octr(a):
    best=1e9
    for i in range(8):
        p,q=V(pts[i]),V(pts[(i+1)%8]);n=V((q.y-p.y,p.x-q.x)).normalized();dd=abs(n.dot(p));cc=abs(V((math.cos(a),math.sin(a))).dot(n if n.dot(p)>0 else -n));s=V((math.cos(a),math.sin(a))).dot(n if n.dot(p)>0 else -n)
        if s>.05:best=min(best,dd/s)
    return best
def cone(u,v):
    a=u*2*math.pi;r=(octr(a)+.05)*(1-v)+.35*v;z=H-.05+(9.3-H)*(v**1.25);z+=.10*math.sin(a*16)*(1-v)*v*3;return V((r*math.cos(a),r*math.sin(a),z))
for g in C.sheet(cone,128,16,'stripe',lambda u,v:(u*8,v*.98)):g.normal_flip()
# corner infill between corridor square roof and octagon
for sx in (-1,1):
    for sy in (-1,1):
        g=C.sheet(lambda u,v:V((sx*(c+(R-c)*u),sy*(R-(R-c)*u*(v)) if 0 else sy*((R+(c-R)*u)*(1-v)+R*v),H-.02)),8,4,'stripe',lambda u,v:(u,v))
        if sx*sy>0:
            for q in g:q.normal_flip()
C.save('roofs')
# ================= props =================
def prop(n):
    b=B();return b
b=B() # wardrobe you hide in; front faces +X, inside is hollow, slatted doors
w,d,h=1.05,.78,2.1
b.box((-d/2+.02,0,h/2),(.04,w,h),'wood',.006,rot=False);[b.box((0,s*(w/2-.02),h/2),(d,.04,h),'wood',.006) for s in(-1,1)];b.box((0,0,.06),(d,w,.12),'wood',.01);b.box((0,0,h+.03),(d+.12,w+.12,.09),'wood',.02);b.box((.02,0,h+.10),(d-.1,w-.2,.06),'wood',.02)
for s in(-1,1):
    y=s*w/4
    for yy in(y-w/4+.05,y+w/4-.05):b.box((d/2,yy,h/2+.03),(.045,.075,h-.18),'red',.008)
    for z in(.2,.95,h-.1):b.box((d/2,y,z),(.04,w/2-.06,.11),'red',.008)
    b.box((d/2-.005,y,.57),(.02,w/2-.1,.66),'red',.003)
    for i in range(9):b.box((0,0,0),(.012,w/2-.14,.075),'red',.002,M.Translation((d/2,y,1.08+i*.103))@M.Rotation(.75,4,'Y'))
    b.cyl((d/2+.05,s*.06,1.0),.018,.05,'brass',12,ax='x');b.sph((d/2+.08,s*.06,1.0),.026,'brass',seg=12)
b.save('wardrobe')
b=B()
for z in(.12,.5,.88):b.cyl((0,0,z),.305,.05,'metal',28)
b.cyl((0,0,.25),.27,.5,'wood',28,.30);b.cyl((0,0,.75),.30,.5,'wood',28,.27);b.save('barrel')
b=B();s=.8
b.box((0,0,s/2),(s-.06,s-.06,s-.06),'plank',.005)
for a in range(3):
    for i in(-1,1):
        for j in(-1,1):
            c_=[0,0,0];dd=[.07,.07,.07];dd[a]=s;c_[(a+1)%3]=i*(s/2-.035);c_[(a+2)%3]=j*(s/2-.035);c_[2]+=s/2;b.box(c_,dd,'wood',.008,rot=a==2)
for f,(ax,sg) in enumerate((('x',1),('x',-1),('y',1),('y',-1))):
    mm=M.Translation((sg*(s/2-.022) if ax=='x' else 0,sg*(s/2-.022) if ax=='y' else 0,s/2))@M.Rotation(0 if ax=='y' else math.pi/2,4,'Z')@M.Rotation(.785,4,'Y');b.box((0,0,0),(.95,.03,.09),'wood',.006,mm)
b.save('crate')
b=B() # bleachers 3 m wide, faces +X toward ring
for i in range(4):
    b.box((-i*.55,0,.42+i*.38),(.38,3,.05),'plank',.008,rot=True);b.box((-i*.55-.25,0,.2+i*.38),(.24,3,.04),'plank',.008,rot=True)
for y in(-1.4,0,1.4):
    b.box((0,0,0),(2.35,.08,.10),'red',.01,M.Translation((-.85,y,.86))@M.Rotation(.605,4,'Y'));[b.box((-i*.55,y,(.40+i*.38)/2),(.08,.08,.40+i*.38),'red',.01) for i in range(4)]
b.save('bleacher')
b=B();b.cyl((0,0,4.6),.13,9.2,'red',20,.09);b.cyl((0,0,.15),.24,.3,'metal',20,.18)
for z in(1.2,2.4,3.4,5,7):b.cyl((0,0,z),.145,.09,'brass',20)
b.save('kingpole')
b=B() # ring kerb, one of 24 curved blocks
for k in range(1):
    A=2*math.pi/28*.94;r0,r1=6.2,6.6;b.sheet(lambda u,v:V((((r0,r0+.03,r1-.03,r1)[min(3,int(round(v*3)))])*math.cos((u-.5)*A),((r0,r0+.03,r1-.03,r1)[min(3,int(round(v*3)))])*math.sin((u-.5)*A),(0,.42,.42,0)[min(3,int(round(v*3)))])),6,3,'red',lambda u,v:(u,v))
    for sg in(-1,1):
        t=sg*A/2;e=V((math.cos(t),math.sin(t),0));bb=bmesh.new();vs=[bb.verts.new(e*r+V((0,0,z))) for r,z in((r0,0),(r0+.03,.42),(r1-.03,.42),(r1,0))];bb.faces.new(vs if sg>0 else vs[::-1]);b.add(bb,'red')
    b.sheet(lambda u,v:V(((r0-.02+(r1-r0+.04)*v)*math.cos((u-.5)*A),(r0-.02+(r1-r0+.04)*v)*math.sin((u-.5)*A),.445+.02*math.sin(math.pi*v))),6,4,'cream',lambda u,v:(u,v))
b.save('kerb')
b=B() # animal cage 2.4 x 1.7 x 2.2, open door side +X
w,d,h=2.4,1.7,2.1
b.box((0,0,.08),(d,w,.16),'plank',.01);b.box((0,0,h),(d+.1,w+.1,.12),'red',.02)
for x in(-d/2,d/2):
    for i in range(17):
        y=-w/2+w*i/16
        if x>0 and 5<i<11:continue
        b.cyl((x,y,h/2+.05),.014,h-.15,'metal',8)
for y in(-w/2,w/2):
    for i in range(1,12):b.cyl((-d/2+d*i/12,y,h/2+.05),.014,h-.15,'metal',8)
for x in(-d/2,d/2):
    for y in(-w/2,w/2):b.box((x,y,h/2),(.07,.07,h),'red',.012)
mm=M.Translation((d/2,-w/2+w*5/16,0))@M.Rotation(-.9,4,'Z')
for i in range(7):b.cyl((0,i*.15,h/2+.05),.014,h-.25,'metal',8,m=mm)
for z in(.25,1.1,h-.12):b.box((0,.45,z),(.03,.92,.04),'metal',.005,mm)
b.save('cage')
b=B() # generator, controls face +X
b.box((0,0,.12),(.95,1.7,.10),'metal',.02);b.box((0,-.1,.62),(.72,1.1,.85),'gen',.04);b.box((0,-.1,1.09),(.78,1.16,.08),'metal',.02)
for i in range(8):b.box((.365,-.42+i*.062,.62),(.02,.028,.5),'dark',.004)
b.box((.37,.28,.75),(.06,.26,.42),'metal',.012);[b.cyl((.41,.22+.12*i,.86),.04,.03,'cream',16,ax='x') for i in(0,1)];b.cyl((.42,.28,.66),.03,.06,'red',14,ax='x')
b.cyl((0,.66,.55),.24,.38,'metal',24,ax='y');b.cyl((0,.87,.55),.17,.05,'dark',24,ax='y');b.box((.18,.93,.62),(.03,.03,.30),'metal',.006)
b.tube([(-.2,-.5,1.1),(-.2,-.5,1.5),(-.2,-.55,1.62),(-.2,-.7,1.7),(-.2,-1.0,1.72)],.045,'metal',12)
b.cyl((-.1,-.72,.45),.19,.18,'gen',20,ax='y')
for y in(-.7,.7):[b.box((x,y,.05),(.12,.14,.1),'dark',.02) for x in(-.35,.35)]
b.save('generator')
b=B() # gate leaf: 1.45 wide from hinge at y=0
for y in(.05,.72,1.40):b.box((0,y,1.32),(.07,.09,2.6),'metal',.012)
for z in(.1,1.3,2.55):b.box((0,.72,z),(.07,1.42,.09),'metal',.012)
for i in range(11):b.cyl((0,.05+1.35*i/11+.06,1.32),.013,2.5,'metal',8)
b.box((.0,.72,.68),(.02,1.3,1.1),'gen',.003);b.save('gateleaf')
b=B();b.cyl((0,0,.08),.032,.10,'glowa',16);[b.cyl((0,0,z),.038,.03,'brass',16) for z in(.02,.14)];b.cyl((0,0,.0),.10,.015,'metal',16);b.save('fuse')
def coc(p):
    n_=noise.noise(p*4.5+V((1,2,3)));t=p.z;q=p.copy();k=1+.16*n_+.06*math.sin(t*22+math.atan2(p.y,p.x)*2);q.x*=k;q.y*=k;return q
b=B();b.sph((0,0,-1.15),.30,'flesh',(1,.86,2.2),coc,36);b.tube([(0,0,0),(.01,.01,-.2),(0,.02,-.5)],lambda t:.03+.05*t,'flesh',10)
for i in range(9):
    a=i*2.4;b.tube([(math.cos(a)*(.10+.21*math.sin(math.pi*t)),math.sin(a)*(.10+.19*math.sin(math.pi*t)),-.55-1.15*t) for t in [k/14 for k in range(15)] for a in [i*.7+t*(4 if i%2 else -4)]],.012,'sinew',6)
for i in range(6):x,y=.12*math.cos(i*1.1),.1*math.sin(i*1.1);b.tube([(x,y,-1.7),(x*.9,y*.9,-1.9-.1*(i%3)),(x*.9,y*.9,-2.0-.13*(i%3))],lambda t:.02*(1-t)+.002,'flesh',6)
b.save('cocoon')
b=B();b.sph((0,0,0),.19,'balloon',(1,1,1.2),lambda p:V((p.x*(1+.18*min(0,p.z)/.2),p.y*(1+.18*min(0,p.z)/.2),p.z)),32);b.cyl((0,0,-.245),.022,.04,'balloon',12,.008);b.tube([(0.02*math.sin(t*7),.015*math.sin(t*5+1),-.26-1.25*t) for t in[k/16 for k in range(17)]],.0028,'cream',5);b.save('balloon')
b=B() # string of bulbs, 4 m along Y
P=[(0,-2+4*t,-.45*math.sin(math.pi*t)) for t in[k/20 for k in range(21)]];b.tube(P,.008,'dark',6)
for k in range(2,20,4):x,y,z=P[k];b.cyl((x,y,z-.03),.018,.05,'dark',10);b.sph((x,y,z-.085),.034,'bulb',(1,1,1.2),seg=12)
b.save('bulbs')
b=B()
P=[(0,-2+4*t,-.35*math.sin(math.pi*t)) for t in[k/20 for k in range(21)]];b.tube(P,.006,'cream',5)
for k in range(10):
    x,y,z=P[k*2+1];n_=('red','cream','gen')[k%3]
    for s_ in(1,-1):
        bb=bmesh.new();vs=[bb.verts.new(q) for q in((s_*.002,y-.14,z),(s_*.002,y+.14,z),(.03+s_*.002,y+random.uniform(-.03,.03),z-.36))];bb.faces.new(vs if s_>0 else vs[::-1]);b.add(bb,n_)
b.save('bunting')
for i in(1,2,3):
    b=B();
    b.sheet(lambda u,v:V((.012+.006*math.sin(u*9+v*5),(u-.5)*.9,(v-.5)*1.2)),8,8,f'poster{i}',lambda u,v:(u,v))
    for s_ in(-1,1):b.box((.01,s_*.475,0),(.05,.06,1.32),'wood',.01,rot=True);b.box((.01,0,s_*.63),(.05,1.01,.06),'wood',.01)
    b.save(f'poster_{i}')
b=B() # dressing table with a cracked mirror and bulbs
b.box((0,0,.76),(.55,1.3,.05),'wood',.012);[b.box((x,y,.37),(.06,.06,.74),'wood',.01,rot=True) for x in(-.22,.22) for y in(-.6,.6)];b.box((.02,.35,.64),(.46,.5,.18),'wood',.01);b.sph((.27,.35,.64),.02,'brass',seg=10)
b.box((-.24,0,1.38),(.05,1.15,1.1),'wood',.015);b.box((-.21,0,1.38),(.012,.92,.88),'mirror',.002)
for z in(1.0,1.25,1.5,1.75):[b.sph((-.19,s_*.52,z),.033,'bulb' if (z>1.4)==(s_>0) else 'cream',seg=12) for s_ in(-1,1)]
for i in range(5):b.cyl((random.uniform(-.1,.18),random.uniform(-.5,.0),.83),random.uniform(.02,.04),.09,('red','cream','gen')[i%3],12)
b.save('dresser')
b=B();b.cyl((0,0,.32),.55,.64,'red',28,.42);b.cyl((0,0,.65),.45,.05,'cream',28);b.cyl((0,0,.03),.58,.06,'brass',28);b.save('pedestal')
b=B();b.sph((0,0,.42),.42,'stripe',seg=32);b.save('ball')
b=B();b.cyl((0,0,-.12),.05,.24,'metal',14);b.cyl((0,0,-.28),.17,.10,'metal',20,.05);b.sph((0,0,-.36),.05,'bulbg',seg=14);b.tube([(0,0,0),(0,0,.4)],.008,'dark',6);b.save('lamp')
b=B()  # torch lying in hand
b.cyl((.12,0,0),.028,.22,'dark',18,ax='x',m=M());b.cyl((.255,0,0),.04,.06,'metal',18,ax='x');b.cyl((.288,0,0),.034,.006,'lens',18,ax='x');b.save('torch')
# ================= placement (Blender metres; yaw degrees) =================
PL=[]
def put(n,x,y,z=0,yaw=0,s=1):PL.append(dict(m=n,x=x,y=y,z=z,yaw=yaw,s=s))
hides=[(-19.5,12.45,-90),(-13.45,-3,180),(-8.6,-12.45,90),(8.6,12.45,-90),(12.45,-3.0,180),(21.45,4.0,180),(14.6,-12.45,90),(-21.45,-6,0)]
for x,y,a in hides:put('wardrobe',x,y,0,a)
for a in range(28):
    t=a*360/28+6.4
    if min(abs((t-k+180)%360-180) for k in(0,90,180,270))>11:put('kerb',0,0,.03,t)
put('kingpole',0,0,.03)
for k in(45,135,225,315):
    r=math.radians(k);put('bleacher',7.05*math.cos(r),7.05*math.sin(r),.03,k+180)
put('pedestal',2.6,1.4,.05);put('pedestal',-2.4,-2.0,.05,0,.8);put('ball',3.7,.1,.05,40);put('ball',-3.2,2.9,.05,100,.7)
for i,(x,y) in enumerate(((-16,-1.0),(-20.9,-12.2),(-20.1,-12.3),(-20.6,-11.4),(-14,-11.8),(20.9,-1),(20.1,-.9),(11.9,-12.2),(-12.2,12.2),(12.2,9.6),(-11.9,-9.8),(16.4,12.2))):put('crate',x,y,.0,random.uniform(-14,14),random.uniform(.85,1.1))
put('crate',-20.6,-12.2,.86,20,.8)
for x,y in((-13.8,-1.1),(-15,-12.3),(21.3,-2),(10.9,-12.4),(-12.3,11.1),(12.4,12.3),(-9.8,-12.4),(17.5,-12.3),(18.2,-12.4)):put('barrel',x,y,0,random.uniform(0,360))
put('dresser',-21.55,4.6,0,0);put('dresser',-21.55,7.4,0,0);put('dresser',-17,12.55,0,-90)
put('cage',20.6,11.6,0,180);put('cage',20.6,8.6,0,180);put('cage',17.2,.95,0,90);put('cage',-18.8,-12.0,0,90)
put('generator',19.8,-9,0,180)
for i,(x,y,a) in enumerate(((-12.86,8,0),(-6,12.86,-90),(5.5,12.86,-90),(12.86,3.5,180),(3,-12.86,90),(-4,-12.86,90),(-12.86,-11,0),(12.86,-9.8,180),(-21.86,10.5,0))):put(f'poster_{i%3+1}',x,y,1.75,a)
for x,y,z,s in((-11,3,3.45,.9),(-10.6,-4.5,3.5,1),(-5,-11,3.5,.8),(6.2,-10.6,3.5,1),(11.2,5.5,3.5,.95),(4.7,10.9,3.5,.85),(17.5,5,3.4,1),(15.2,9,3.4,.8),(3.3,4.0,6.4,1.5),(-4.6,.6,6.1,1.35),(1.5,-5.0,5.9,1.3),(-1.8,5.2,5.9,1.1),(20.3,3.0,3.4,.9),(-19.5,-3.5,3.4,.8)):put('cocoon',x,y,z,random.uniform(0,360),s)
for x,y,a in((-11,0,0),(-11,8,0),(-11,-8,0),(11,0,0),(11,8,0),(11,-8,0),(0,11,90),(8,11,90),(-8,11,90),(0,-11,90),(8,-11,90),(-8,-11,90)):put('bunting',x,y,3.3,a);
for x,y,a in((-9.8,2.6,0),(2.2,-9.8,90),(-17.5,6.5,0),(3.2,9.9,90)):put('bulbs',x,y,3.1,a)
fus=[(-21.4,4.25,.82),(20.5,8.9,.2),(-18.8,-11.9,.2),(-2.4,-2.0,.62)]
for n in('walls','floors','roofs'):put(n,0,0)
info.update(place=PL,hides=hides,fuses=fus,gen=(19.8,-9),gate=(0,13),start=(-17.5,10,.95,-90),clown=(17,8),tris=TR,
 nodes=[(-11,0),(-11,11),(0,11),(11,11),(11,0),(11,-11),(0,-11),(-11,-11),(0,3.5),(3.5,-1.5),(-4.5,0),(-17,5),(-17.5,-5),(17,5),(17,-5)],
 lamps=[(-11,5,'warm'),(0,-11,'green'),(11,-5.5,'green'),(-17.5,-7,'warm'),(17.5,7,'red'),(17.5,-7,'green'),(-5.5,11,'purple'),(-17.5,6.5,'warm'),(8,11,'red')])
json.dump(info,open(OUT+'level.json','w'));bpy.ops.wm.save_as_mainfile(filepath='/home/claude/tent/parts.blend')
print(sum(TR.get(p['m'],0) for p in PL),'triangles placed',len(PL))
