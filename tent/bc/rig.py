import bpy,numpy as np,math,sys
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];W=me.matrix_world.copy()
me.parent=None;me.modifiers.clear();me.vertex_groups.clear();me.data.transform(W);me.matrix_world=M()
for o in list(bpy.data.objects):
    if o is not me:bpy.data.objects.remove(o)
me.name='Clown';me.data.materials[0].name='S_clown'
J={ # bone: (parent, head, tail)
'Root':(None,(0,0,0),(0,0,.1)),
'Hips':('Root',(-.075,0,.48),(-.07,0,.54)),'Waist':('Hips',(-.07,0,.54),(-.045,0,.62)),'Chest':('Waist',(-.045,0,.62),(-.01,0,.73)),'Neck':('Chest',(-.01,0,.73),(.035,0,.795)),'Head':('Neck',(.035,0,.795),(.04,0,.97)),'Jaw':('Head',(.085,0,.80),(.145,0,.70)),
'UpA_R1':('Chest',(-.03,-.085,.655),(.018,-.185,.585)),'LoA_R1':('UpA_R1',(.018,-.185,.585),(.078,-.2,.705)),'Hnd_R1':('LoA_R1',(.078,-.2,.705),(.09,-.205,.80)),
'UpA_L1':('Chest',(-.02,.088,.657),(.005,.195,.590)),'LoA_L1':('UpA_L1',(.005,.195,.590),(.07,.205,.70)),'Hnd_L1':('LoA_L1',(.07,.205,.70),(.10,.213,.77)),
'UpA_R2':('Chest',(-.03,-.085,.60),(0,-.17,.523)),'LoA_R2':('UpA_R2',(0,-.17,.523),(.10,-.085,.45)),'Hnd_R2':('LoA_R2',(.10,-.085,.45),(.125,-.055,.36)),
'UpA_L2':('Chest',(-.05,.098,.60),(-.097,.165,.515)),'LoA_L2':('UpA_L2',(-.097,.165,.515),(-.025,.235,.462)),'Hnd_L2':('LoA_L2',(-.025,.235,.462),(0,.255,.36)),
'Thi_R':('Hips',(-.075,-.055,.47),(.02,-.08,.31)),'Shi_R':('Thi_R',(.02,-.08,.31),(-.115,-.072,.20)),'Met_R':('Shi_R',(-.115,-.072,.20),(-.10,-.075,.05)),'Toe_R':('Met_R',(-.10,-.075,.05),(0,-.11,.012)),
'Thi_L':('Hips',(-.075,.055,.47),(.02,.08,.31)),'Shi_L':('Thi_L',(.02,.08,.31),(-.115,.072,.20)),'Met_L':('Shi_L',(-.115,.072,.20),(-.10,.075,.05)),'Toe_L':('Met_L',(-.10,.075,.05),(0,.11,.012)),
'Balloon':('Hnd_L1',(.085,.21,.76),(.085,.21,.90))}
P=np.array([v.co for v in me.data.vertices]);u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.reshape(-1);n=len(u)
E=inv[np.array([e.vertices for e in me.data.edges])];E=E[E[:,0]!=E[:,1]];L=np.linalg.norm(u[E[:,0]]-u[E[:,1]],axis=1)+1e-6
G=coo_matrix((np.r_[L,L],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();G.data=np.minimum(G.data,.05)
def seg(p,a,b):
    a,b=np.array(a),np.array(b);t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1),t
limbs=dict(R1=['UpA_R1','LoA_R1','Hnd_R1'],L1=['UpA_L1','LoA_L1','Hnd_L1'],R2=['UpA_R2','LoA_R2','Hnd_R2'],L2=['UpA_L2','LoA_L2','Hnd_L2'],RL=['Thi_R','Shi_R','Met_R','Toe_R'],LL=['Thi_L','Shi_L','Met_L','Toe_L'],T=['Hips','Waist','Chest'],H=['Neck','Head'])
D=[]
for k,bs in limbs.items():
    if k in('T',):
        s=(np.abs(u[:,1])<.055)&(u[:,2]>.50)&(u[:,2]<.70)&(u[:,0]<.075) | (u[:,2]>.665)&(u[:,2]<.735)&(np.abs(u[:,1])<.115)&(u[:,0]<.055)|(u[:,2]>.49)&(u[:,2]<.545)&(np.abs(u[:,1])<.085)&(u[:,0]<0)
    elif k=='H':s=(u[:,2]>.80)&(np.abs(u[:,1])<.075)
    elif k in('RL','LL'):
        s=np.zeros(n,bool)
        for b in bs:d,t=seg(u,*J[b][1:]);s|=(d<(.055 if b[:3]=='Thi' else .035))&(t>(.35 if b[:3]=='Thi' else 0))
        s&=(u[:,1]<-.02) if k=='RL' else (u[:,1]>.02)
    else:
        s=np.zeros(n,bool)
        for b,r,t0 in zip(bs,(.030,.030,.035),(.55,0,0)):d,t=seg(u,*J[b][1:]);s|=(d<r)&(t>=t0)
        if k=='R2':s&=~((u[:,2]<.47)&(u[:,0]<.055))
        s&=(u[:,1]<-.03) if k[0]=='R' else (u[:,1]>.03)
    print(k,'seeds',s.sum());D.append(dijkstra(G,indices=np.where(s)[0],min_only=True))
D=np.array(D);lab=D.argmin(0);names=[b for b in J if b not in('Root','Balloon')];ix={b:i for i,b in enumerate(names)};w=np.zeros((n,len(names)));sm=lambda x:x*x*(3-2*x)
for li,(k,bs) in enumerate(limbs.items()):
    I=np.where(lab==li)[0];p=u[I]
    if k in('T','H'):
        z=p[:,2]
        if k=='T':
            a=sm(np.clip((z-.515)/.05,0,1));b=sm(np.clip((z-.585)/.07,0,1));w[I,ix['Hips']]=1-a;w[I,ix['Waist']]=a*(1-b);w[I,ix['Chest']]=a*b
        else:
            a=sm(np.clip((z-.735)/.05,0,1));a=np.where(p[:,0]>.085,1,a);w[I,ix['Neck']]=1-a
            j=sm(np.clip((.775-z)/.028,0,1))*sm(np.clip((p[:,0]-.055)/.03,0,1))*(np.abs(p[:,1])<.062);w[I,ix['Head']]=a*(1-j);w[I,ix['Jaw']]=a*j
        continue
    # chain: distance to every segment, sharpened
    ds=np.array([seg(p,*J[b][1:])[0] for b in bs]);q=1/np.maximum(ds,.006)**5;q/=q.sum(0)
    for b,r in zip(bs,q):w[I,ix[b]]=r
A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for _ in range(14):w=.4*w+.6*(A@w)
w[w<.02]=0;o=np.sort(w,1)[:,-4][:,None];w[w<o]=0;w/=w.sum(1,keepdims=True)
# balloon with a short string, joined on
with bpy.data.libraries.load('/home/claude/tent/parts.blend') as (a,b):b.objects=['balloon']
bo=b.objects[0];bpy.context.scene.collection.objects.link(bo);S=1/2.3
for v in bo.data.vertices:
    z=v.co.z;c=v.co.copy()
    if z<-.262:c.z=-.26+(z+.26)*.34
    v.co=V((.085,.21,.752))+V((c.x,c.y,c.z+.26+1.25*.34))*S
nb=len(bo.data.vertices);nv=len(me.data.vertices)
for m in bo.data.materials:
    if not m.name.startswith('S_'):m.name='S_'+m.name
for q in bpy.context.selected_objects:q.select_set(False)
bo.select_set(True);me.select_set(True);bpy.context.view_layer.objects.active=me;bpy.ops.object.join();print([m.name for m in me.data.materials],nv,len(me.data.vertices))
ad=bpy.data.armatures.new('Rig');ar=bpy.data.objects.new('Rig',ad);bpy.context.scene.collection.objects.link(ar);bpy.context.view_layer.objects.active=ar;bpy.ops.object.mode_set(mode='EDIT')
for k,(p,h,t) in J.items():
    e=ad.edit_bones.new(k);e.head=h;e.tail=t;e.roll=0
    if p:e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
full=w[inv]
for k in names:
    g=me.vertex_groups.new(name=k);c=full[:,ix[k]]
    for i in np.where(c>0)[0]:g.add([int(i)],float(c[i]),'REPLACE')
g=me.vertex_groups.new(name='Balloon');g.add(list(range(nv,len(me.data.vertices))),1.,'REPLACE')
me.parent=ar;mo=me.modifiers.new('Rig','ARMATURE');mo.object=ar
# ================= movements =================
FPS=30;RY=lambda d:Q((0,1,0),math.radians(d));RZ=lambda d:Q((0,0,1),math.radians(d));RX=lambda d:Q((1,0,0),math.radians(d))
def R(p=0,y=0,r=0):return RZ(y)@RY(p)@RX(r)      # p: lean forward, y: turn to his left, r: tip to his right
rest={b.name:b.matrix_local.to_quaternion() for b in ad.bones};hd={k:V(v[1]) for k,v in J.items()};tl={k:V(v[2]) for k,v in J.items()}
for b in ar.pose.bones:b.rotation_mode='QUATERNION'
def pose(f,q,drop=(0,0,0),feet=None):
    """q: turn of each bone against its parent, in world axes at rest. feet: ball position + metatarsal pitch per side"""
    w_={};
    for k,(p,_,_) in J.items():w_[k]=(w_[p] if p else Q())@q.get(k,Q())
    if feet:
        for s in 'RL':
            hip=hd['Thi_'+s]-hd['Hips'];hip.rotate(w_['Hips']);hip=hip+hd['Hips']+V(drop);bx,bz,mp,tp=feet[s]
            mv=hd['Met_'+s]-hd['Toe_'+s];mv.rotate(RY(mp));ball=hd['Toe_'+s]+V((bx,0,bz));hock=ball+mv
            a=V((hd['Shi_'+s]-hd['Thi_'+s])[:]);c=V((hd['Met_'+s]-hd['Shi_'+s])[:]);la,lc=math.hypot(a.x,a.z),math.hypot(c.x,c.z);d=V((hock.x-hip.x,0,hock.z-hip.z));l=min(max(d.length,abs(la-lc)+.01),(la+lc)*.995);base=math.atan2(d.x,-d.z)
            al=math.acos(max(-1,min(1,(la*la+l*l-lc*lc)/(2*la*l))));t1=base+al;kn=V((hip.x+la*math.sin(t1),0,hip.z-la*math.cos(t1)));hk=V((hip.x+l*math.sin(base),0,hip.z-l*math.cos(base)));t2=math.atan2(hk.x-kn.x,-(hk.z-kn.z))
            r1=math.atan2(a.x,-a.z);r2=math.atan2(c.x,-c.z);yaw=Q()
            w_['Thi_'+s]=RY(-math.degrees(t1-r1));w_['Shi_'+s]=RY(-math.degrees(t2-r2));w_['Met_'+s]=RY(mp);w_['Toe_'+s]=RY(tp)
    # the balloon always pulls upwards
    w_['Balloon']=q.get('Balloon',Q())
    for b in ar.pose.bones:
        k=b.name;p=J[k][0];loc=(w_[p].inverted() if p else Q())@w_[k];rq=rest[k];x=rq.inverted()@loc@rq
        if k in last and last[k].dot(x)<0:x.negate()
        last[k]=x.copy();b.rotation_quaternion=x;b.keyframe_insert('rotation_quaternion',frame=f)
        if k=='Hips':b.location=rq.inverted()@V(drop);b.keyframe_insert('location',frame=f)
last={}
def clip(name,T,fn):
    last.clear();act=bpy.data.actions.new(name);ar.animation_data_create();ar.animation_data.action=act;N=round(T*FPS)
    for i in range(N+1):fn(i/N,i/FPS,i+1)
    act.use_fake_user=True;tr=ar.animation_data.nla_tracks.new();tr.name=name;st=tr.strips.new(name,1,act);tr.mute=True;ar.animation_data.action=None;print('clip',name,N)
s1=lambda t,k=1,p=0:math.sin(2*math.pi*(t*k+p));ss=lambda x:0 if x<0 else 1 if x>1 else x*x*(3-2*x)
def key(t,ks):
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b:return x+(y-x)*ss((t-a)/(b-a))
    return ks[-1][1]
FLAT={'R':(0,0,0,0),'L':(0,0,0,0)}
def arms(u=0,br=0,claw=0,sw=0):  # small life in all four arms
    return {'UpA_R1':R(-6*br,0,3*br),'LoA_R1':R(4*s1(u,1,.2)),'Hnd_R1':R(8*s1(u,2,.1),0,10*s1(u,1,.4)),'UpA_L1':R(-4*br,0,-3*br),'LoA_L1':R(3*s1(u,1,.6)),'Hnd_L1':R(4*s1(u,1,.1)),
            'UpA_R2':R(-10*claw+sw,0,5*br+5*claw),'LoA_R2':R(-16*claw-5*s1(u,1,.7)),'Hnd_R2':R(-18*claw+10*s1(u,2,.3)),'UpA_L2':R(-22*claw-sw,0,-5*br-3*claw),'LoA_L2':R(-28*claw-5*s1(u,1,.15)),'Hnd_L2':R(-14*claw+10*s1(u,2,.65))}
def idle(u,t,f):
    b=s1(u,2);tw=math.exp(-((u-.62)/.012)**2)*14-math.exp(-((u-.66)/.012)**2)*10;q=arms(u,b,.25)
    q.update({'Hips':R(2*s1(u),0,2*s1(u,1,.25)),'Waist':R(3+1.5*b),'Chest':R(3+2.5*b,3*s1(u),0),'Neck':R(-3,5*s1(u,1,.1)),'Head':R(-3-2*b,8*s1(u,1,.05)+tw,12*s1(u,1,.3)),'Jaw':R(5+4*b),'Balloon':R(3*s1(u,2,.2),0,4*s1(u,1,.1))})
    pose(f,q,(.008*s1(u),.012*s1(u),-.02+.006*b),FLAT)
def gait(u,stride,duty,lift,push):  # one foot: returns x, z, metatarsal pitch, toe pitch
    u%=1
    if u<duty:
        k=u/duty;x=stride*(.5-k);h=ss((k-.62)/.38);return x,push*.02*h,push*30*h,0
    k=(u-duty)/(1-duty);x=stride*(-.5+ss(k));z=lift*math.sin(math.pi*k)**1.1+push*.02*(1-ss(k*3));return x,z,push*30*(1-ss(k*1.6))+ -10*math.sin(math.pi*k)*(k>.5),30*math.sin(math.pi*min(1,k*1.5))*(k<.67)
def walk(u,t,f):
    st=.835*.62;fR=gait(u,st,.62,.085,1);fL=gait(u+.5,st,.62,.085,1);q=arms(u,0,.5,14*s1(u,1,.05))
    q.update({'Hips':R(5+2*s1(u,2),7*s1(u,1,.02),4*s1(u,1,.27)),'Waist':R(6),'Chest':R(7+2*s1(u,2,.2),-11*s1(u,1,.02),-4*s1(u,1,.27)),'Neck':R(-8),'Head':R(-9-3*s1(u,2,.2),3*s1(u,1,.02),9*s1(u,1,.4)),'Jaw':R(8+4*s1(u,2)),'Balloon':R(-9+4*s1(u,2,.1),0,5*s1(u,1,.3))})
    pose(f,q,(.0,.018*s1(u,1,.27),-.045+.012*s1(u,2,.1)),{'R':fR,'L':fL})
def run(u,t,f):
    st=1.304*.34;fR=gait(u,st,.34,.17,1.3);fL=gait(u+.5,st,.34,.17,1.3);a=s1(u,1,.05);q={'Hips':R(16+4*s1(u,2),10*a,5*s1(u,1,.27)),'Waist':R(11),'Chest':R(12+4*s1(u,2,.2),-17*a,0),'Neck':R(-14),'Head':R(-20-5*s1(u,2,.2),6*a,9*s1(u,1,.3)),'Jaw':R(24+6*s1(u,2)),
       'UpA_R1':R(-26-18*a,0,8),'LoA_R1':R(16),'Hnd_R1':R(26),'UpA_L1':R(-8+10*a),'LoA_L1':R(6),'Hnd_L1':R(0),'UpA_R2':R(-42+26*a,0,14),'LoA_R2':R(-34),'Hnd_R2':R(-34),'UpA_L2':R(-62-26*a,0,-10),'LoA_L2':R(-46),'Hnd_L2':R(-26),'Balloon':R(-42+8*s1(u,2,.1),0,8*s1(u,1,.2))}
    pose(f,q,(.02,.012*s1(u,1,.27),-.05+.03*s1(u,2,.12)),{'R':fR,'L':fL})
def attack(u,t,f):
    r=key(t,((0,0),(.28,1),(.5,-.25),(.75,0),(1.8,0)));l=key(t,((0,0),(.28,.0),(.5,1),(1.8,1)));sh=l*(math.sin(t*47)*2.4+math.sin(t*31)*2);q={'Hips':R(-6*r+10*l),'Waist':R(-10*r+9*l),'Chest':R(-12*r+12*l+sh*.4),'Neck':R(-10*r+2*l),'Head':R(-12*r-40*l+sh,sh*.8,14*l+sh),'Jaw':R(12+22*r+32*l+5*math.sin(t*23)*l),
       'UpA_R1':R(-30*r-46*l,0,34*r-6*l),'LoA_R1':R(-6*r+34*l),'Hnd_R1':R(-20*r+44*l),'UpA_L1':R(-26*r-40*l,0,-34*r+6*l),'LoA_L1':R(-6*r+26*l),'Hnd_L1':R(20*l),'UpA_R2':R(-40*r-66*l,0,34*r+2*l),'LoA_R2':R(-20*r-34*l),'Hnd_R2':R(-20*r-24*l+sh),'UpA_L2':R(-46*r-84*l,0,-34*r-2*l),'LoA_L2':R(-20*r-46*l),'Hnd_L2':R(-10*r-20*l-sh),'Balloon':R(-24*l+8*math.sin(t*7))}
    pose(f,q,(.03*l-.03*r,0,-.03*l+.01*r),FLAT)
def peek(u,t,f):
    b=s1(u,3);q={'Hips':R(12),'Waist':R(12+b),'Chest':R(10+2*b),'Neck':R(-10,4*s1(u)),'Head':R(-17-2*b,7*s1(u),key(u,((0,-6),(.2,26),(.45,26),(.55,-24),(.85,-24),(1,-6)))),'Jaw':R(4+5*max(0,b)),'UpA_R1':R(-24,0,6),'LoA_R1':R(10),'Hnd_R1':R(18+6*s1(u,4)),'UpA_L1':R(-6),'LoA_L1':R(4),'UpA_R2':R(-52,0,16),'LoA_R2':R(-44),'Hnd_R2':R(16+8*s1(u,5)),'UpA_L2':R(-78,0,-12),'LoA_L2':R(-58),'Hnd_L2':R(20+8*s1(u,4,.3)),'Balloon':R(3*s1(u,2),0,4*s1(u))}
    pose(f,q,(-.04,0,-.075+.004*b),FLAT)
def search(u,t,f):
    y=key(u,((0,0),(.18,48),(.40,42),(.62,-50),(.85,-44),(1,0)));b=s1(u,4);q=arms(u,b,.7);q.update({'Hips':R(8,y*.12),'Waist':R(8,y*.15),'Chest':R(8+2*b,y*.2),'Neck':R(-8,y*.25),'Head':R(-10-3*b,y*.5,14*s1(u,1,.1)),'Jaw':R(7+5*b),'Balloon':R(4*b,0,5*s1(u,1,.2))});pose(f,q,(0,.01*s1(u),-.06),FLAT)
for a in (('Idle',5,idle),('Walk',1.2,walk),('Run',.5,run),('Attack',1.8,attack),('Peek',4,peek),('Search',3,search)):clip(*a)
bpy.ops.wm.save_as_mainfile(filepath='rig.blend')
bpy.ops.export_scene.gltf(filepath='/home/claude/tent/src/clown2.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_image_format='AUTO',export_tangents=False)
