import bpy,numpy as np,math
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];W=me.matrix_world.copy();me.parent=None;me.data.transform(W);me.matrix_world=M()
for o in list(bpy.data.objects):
    if o is not me:bpy.data.objects.remove(o)
me.name='WheelClown';me.data.materials[0].name='S_wheel'
import bmesh
bm=bmesh.new();bm.from_mesh(me.data);C_=V((.027,-.036,.165));iw=lambda v:math.hypot(v.co.x-C_.x,v.co.z-C_.z)<.178 and abs(v.co.y-C_.y)<.056
wf=[f for f in bm.faces if all(iw(v) for v in f.verts)];ang=lambda f:math.degrees(math.atan2(f.calc_center_median().z-C_.z,f.calc_center_median().x-C_.x));keep=[f for f in wf if -80<=ang(f)<10];sp_=bmesh.ops.split(bm,geom=keep);keep=[g for g in sp_['geom'] if isinstance(g,bmesh.types.BMFace)];ks=set(keep);wf=[f for f in bm.faces if all(iw(v) for v in f.verts)];TG=bm.verts.layers.int.new('tg')
for f in keep:
    for v in f.verts:v[TG]=1
for k in (1,2,3):
    d=bmesh.ops.duplicate(bm,geom=keep);vs=[g for g in d['geom'] if isinstance(g,bmesh.types.BMVert)];bmesh.ops.rotate(bm,verts=vs,cent=C_,matrix=M.Rotation(math.pi/2*k,3,'Y'))
bmesh.ops.delete(bm,geom=[f for f in wf if f not in ks],context='FACES');print('wheel quarter',len(keep),'of',len(wf));bm.to_mesh(me.data);bm.free()
P=np.array([v.co for v in me.data.vertices]);tg=np.array([a.value for a in me.data.attributes['tg'].data])>0;me.data.attributes.remove(me.data.attributes['tg'])
def dep(y,z,r=.018):
    s=np.sort(P[(abs(P[:,1]-y)<r)&(abs(P[:,2]-z)<r)][:,0])
    return float((s[0]+s[-1])/2) if len(s) else 0.
S=585.5;px=lambda u,v:(lambda y,z:(dep(y,z),y,z))((u-322)/S,.5-(v-322)/S)
WC=(.027,-.036,.165)
J={'Root':(None,(0,-.036,0),(0,-.036,.1)),'Wheel':('Root',WC,(WC[0],WC[1]+.1,WC[2])),'Hips':('Root',(-.01,-.036,.33),(-.02,-.036,.40)),'Waist':('Hips',(-.02,-.036,.40),(-.03,-.036,.50)),'Chest':('Waist',(-.03,-.036,.50),(-.05,-.036,.66)),'Neck':('Chest',(-.05,-.034,.66),(-.03,-.034,.78)),'Head':('Neck',(-.03,-.034,.78),(.05,-.034,.93)),'Jaw':('Head',(.02,-.034,.795),(.08,-.034,.69))}
def arm(n,*p):
    a=[px(*q) for q in p];J['UpA_'+n]=('Chest',a[0],a[1]);J['LoA_'+n]=('UpA_'+n,a[1],a[2]);J['Hnd_'+n]=('LoA_'+n,a[2],a[3]);print(n,[tuple(round(c,3) for c in q) for q in a])
arm('A',(232,280),(178,352),(152,280),(150,238));arm('B',(372,280),(442,332),(485,262),(492,210))
arm('C',(238,340),(190,400),(172,425),(158,470));arm('D',(370,335),(425,385),(462,425),(505,420))
u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.reshape(-1);n=len(u);E=inv[np.array([e.vertices for e in me.data.edges])];E=E[E[:,0]!=E[:,1]];L=np.linalg.norm(u[E[:,0]]-u[E[:,1]],axis=1)+1e-6
wheel=(np.hypot(u[:,0]-WC[0],u[:,2]-WC[2])<.178)&(abs(u[:,1]-WC[1])<.056)
ok=wheel[E[:,0]]==wheel[E[:,1]];e=E[ok];l=L[ok]
G=coo_matrix((np.r_[l,l],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr()
def seg(p,a,b):
    a,b=np.array(a),np.array(b);t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1),t
limbs={**{k:['UpA_'+k,'LoA_'+k,'Hnd_'+k] for k in 'ABCD'},'T':['Hips','Waist','Chest'],'H':['Neck','Head']};D=[]
for k,bs in limbs.items():
    s=np.zeros(n,bool)
    if k=='T':s=(abs(u[:,1]+.036)<.075)&(u[:,2]>.35)&(u[:,2]<.62)|(u[:,2]<.36)&(abs(u[:,1]+.036)<.12)|(u[:,2]<.4)&(u[:,0]<-.12)|(u[:,2]>.58)&(u[:,2]<.67)&(abs(u[:,1]+.036)<.13)
    elif k=='H':s=(u[:,2]>.72)&(abs(u[:,1]+.034)<.14)
    else:
        for i,b in enumerate(bs):
            d,t=seg(u,*J[b][1:]);s|=(d<(.03 if i<2 else .035))&(t>=(.4 if i==0 else 0))
    s&=~wheel;print(k,s.sum(),end=' ');D.append(dijkstra(G,indices=np.where(s)[0],min_only=True))
D=np.array(D);bad=~np.isfinite(D.min(0))&~wheel;lab=D.argmin(0);print('\nloose',bad.sum(),'wheel',wheel.sum())
gd=~bad&~wheel
if bad.any():lab[bad]=lab[gd][cKDTree(u[gd]).query(u[bad])[1]]
names=[b for b in J if b!='Root'];ix={b:i for i,b in enumerate(names)};w=np.zeros((n,len(names)));sm=lambda x:x*x*(3-2*x);cl=lambda x:np.clip(x,0,1)
for li,(k,bs) in enumerate(limbs.items()):
    I=np.where((lab==li)&~wheel)[0];p=u[I];z=p[:,2]
    if k=='T':
        a=sm(cl((z-.37)/.07));b=sm(cl((z-.47)/.08));w[I,ix['Hips']]=1-a;w[I,ix['Waist']]=a*(1-b);w[I,ix['Chest']]=a*b
    elif k=='H':
        a=np.where(p[:,0]>.06,1,sm(cl((z-.72)/.10)));c=np.where((p[:,0]>.03),0,sm(cl((.70-z)/.05)));q_=sm(cl((.80-z)/.018))*sm(cl((p[:,0]-.045)/.03));tongue=(p[:,0]>.115)&(z>.735)
        q_=np.where(tongue,0,q_);w[I,ix['Neck']]=(1-a)*(1-c);w[I,ix['Chest']]+=(1-a)*c;w[I,ix['Head']]=a*(1-q_);w[I,ix['Jaw']]=a*q_
    else:
        ds=np.array([seg(p,*J[b][1:])[0] for b in bs]);q=1/np.maximum(ds,.006)**5;q/=q.sum(0)
        for b,r in zip(bs,q):w[I,ix[b]]=r
A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for _ in range(12):w=.4*w+.6*(A@w)
w[wheel]=0;w[wheel,ix['Wheel']]=1;w[w<.02]=0;o=np.sort(w,1)[:,-4][:,None];w[w<o]=0;w/=np.maximum(w.sum(1,keepdims=True),1e-9)
nv0=len(me.data.vertices)
bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.052,depth=.088,location=WC,rotation=(math.pi/2,0,0));hb=bpy.context.object;bpy.ops.object.transform_apply();hb.data.materials.append(bpy.data.materials.new('S_brass'))
bpy.ops.object.select_all(action='DESELECT');hb.select_set(True);me.select_set(True);bpy.context.view_layer.objects.active=me;bpy.ops.object.join()
ad=bpy.data.armatures.new('Rig');ar=bpy.data.objects.new('Rig',ad);bpy.context.scene.collection.objects.link(ar);bpy.context.view_layer.objects.active=ar;bpy.ops.object.mode_set(mode='EDIT')
for k,(p,h,t) in J.items():
    b=ad.edit_bones.new(k);b.head=h;b.tail=t;b.roll=0
    if p:b.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT');full=w[inv];q_=full[:,ix['Wheel']]>0;full[q_&~tg]=0;full[q_&~tg,ix['Hips']]=1;full[tg]=0;full[tg,ix['Wheel']]=1
for k in names:
    g=me.vertex_groups.new(name=k);c=full[:,ix[k]]
    for i in np.where(c>0)[0]:g.add([int(i)],float(c[i]),'REPLACE')
me.vertex_groups['Wheel'].add(list(range(nv0,len(me.data.vertices))),1.,'REPLACE');me.parent=ar;mo=me.modifiers.new('Rig','ARMATURE');mo.object=ar
FPS=30;ax=lambda a,d:Q(a,math.radians(d));R=lambda p=0,y=0,r=0:ax((0,0,1),y)@ax((0,1,0),p)@ax((1,0,0),r)
rest={b.name:b.matrix_local.to_quaternion() for b in ad.bones};last={}
for b in ar.pose.bones:b.rotation_mode='QUATERNION'
def pose(f,q,root=Q(),drop=(0,0,0)):
    w_={'Root':root}
    for k,(p,_,_) in J.items():
        if p:w_[k]=w_[p]@q.get(k,Q())
    for b in ar.pose.bones:
        k=b.name;p=J[k][0];rq=rest[k];loc=(w_[p].inverted()@w_[k]) if p else root;x=rq.inverted()@loc@rq
        if k in last and last[k].dot(x)<0:x.negate()
        last[k]=x.copy();b.rotation_quaternion=x;b.keyframe_insert('rotation_quaternion',frame=f)
        if k=='Root':b.location=rq.inverted()@V(drop);b.keyframe_insert('location',frame=f)
def clip(name,T,fn):
    last.clear();act=bpy.data.actions.new(name);ar.animation_data_create();ar.animation_data.action=act;N=round(T*FPS)
    for i in range(N+1):fn(i/N,i/FPS,i+1)
    act.use_fake_user=True;tr=ar.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,1,act);tr.mute=True;ar.animation_data.action=None;print('clip',name,N)
s1=lambda t,k=1,p=0:math.sin(2*math.pi*(t*k+p));ss=lambda x:0 if x<0 else 1 if x>1 else x*x*(3-2*x)
def key(t,ks):
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b:return x+(y-x)*ss((t-a)/(b-a))
    return ks[-1][1]
SP=lambda a:R(a)   # wheel turns about the axle
def idle(u,t,f):
    b=s1(u,2);ro=5*s1(u);q={'Wheel':SP(ro),'Waist':R(3+b),'Chest':R(3+2*b,6*s1(u,1,.1)),'Neck':R(5+3*b,10*s1(u,1,.15)),'Head':R(-4,8*s1(u,1,.2),14*s1(u,1,.35)),'Jaw':R(4+7*b),'UpA_A':R(5*b,0,4*b),'LoA_A':R(8*s1(u,1,.3)),'Hnd_A':R(18*s1(u,3)),'UpA_B':R(-6*b),'LoA_B':R(9*s1(u,1,.6)),'Hnd_B':R(16*s1(u,2,.3)),'UpA_C':R(8*s1(u,1,.4)),'Hnd_C':R(12*s1(u,3,.2)),'UpA_D':R(6*s1(u,1,.7))}
    pose(f,q,R(0,0,3*s1(u)),(0,0,0))
def roll(u,t,f):  # one turn of the wheel, leaning in
    b=s1(u,2);q={'Wheel':SP(360*u),'Hips':R(6,0,3*s1(u)),'Waist':R(8),'Chest':R(12+4*b,5*s1(u)),'Neck':R(10+4*s1(u,2,.2)),'Head':R(-26-4*s1(u,2,.3),0,9*s1(u,1,.2)),'Jaw':R(14+10*b),'UpA_A':R(-46+7*s1(u,1),0,18),'LoA_A':R(-30+8*b),'Hnd_A':R(20*s1(u,2,.3)),'UpA_B':R(-42+7*s1(u,1,.5),0,-18),'LoA_B':R(-26+8*s1(u,2,.4)),'Hnd_B':R(20*s1(u,2,.6)),'UpA_C':R(-30+6*s1(u,1,.3)),'LoA_C':R(-18),'Hnd_C':R(14*s1(u,2)),'UpA_D':R(-24+6*s1(u,1,.8)),'LoA_D':R(-10)}
    pose(f,q,R(9,0,2.5*s1(u,1,.25)))
def horn(u,t,f):  # rears back, blows the horn, then he is off
    r=key(t,((0,0),(.4,1),(1.0,1),(1.5,0)));q={'Wheel':SP(-40*r),'Waist':R(-10*r),'Chest':R(-14*r+3),'Neck':R(6*r+4),'Head':R(24*r-4,0,8*math.sin(t*30)*r*.4),'Jaw':R(6+30*r),'UpA_D':R(-70*r,0,10*r),'LoA_D':R(-50*r),'UpA_A':R(-60*r,0,30*r),'UpA_B':R(-60*r,0,-30*r),'LoA_A':R(-14*r),'LoA_B':R(-14*r),'UpA_C':R(-20*r)};pose(f,q,R(-7*r))
def attack(u,t,f):
    r=key(t,((0,0),(.22,1),(.46,-.2),(.7,0),(1.8,0)));l=key(t,((0,0),(.22,0),(.46,1),(1.8,1)));sh=l*(math.sin(t*47)*2.2+math.sin(t*31)*2)
    q={'Wheel':SP(60*l+500*max(0,t-.46)*.2),'Hips':R(-8*r+4*l),'Waist':R(-10*r+8*l),'Chest':R(-12*r+12*l+sh*.4),'Neck':R(-14*r+14*l+sh*.5),'Head':R(-8*r-30*l+sh,sh,8*l+sh),'Jaw':R(10+22*r+20*l+6*math.sin(t*24)*l),'UpA_A':R(-40*r-66*l,0,34*r-10*l),'LoA_A':R(-20*l),'Hnd_A':R(20*l+sh*2),'UpA_B':R(-40*r-62*l,0,-34*r+10*l),'LoA_B':R(-18*l),'UpA_C':R(-40*r-60*l,0,10*r),'LoA_C':R(-24*l),'Hnd_C':R(sh*3),'UpA_D':R(-40*r-40*l)};pose(f,q,R(-8*r+5*l))
for a in (('Idle',4,idle),('Roll',.8,roll),('Horn',1.5,horn),('Attack',1.8,attack)):clip(*a)
bpy.ops.wm.save_as_mainfile(filepath='rig.blend');bpy.ops.export_scene.gltf(filepath='/home/claude/tent/src/clown_wheel.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_image_format='AUTO')
