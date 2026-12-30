import bpy,numpy as np,math
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];W=me.matrix_world.copy();me.parent=None;me.data.transform(W);me.matrix_world=M()
for o in list(bpy.data.objects):
    if o is not me:bpy.data.objects.remove(o)
me.name='Widow';me.data.materials[0].name='S_widow'
P=np.array([v.co for v in me.data.vertices])
def dep(y,z,r=.018):
    s=np.sort(P[(abs(P[:,1]-y)<r)&(abs(P[:,2]-z)<r)][:,0])
    return float((s[0]+s[-1])/2) if len(s) else 0.
S=536.7;px=lambda u,v:(lambda y,z:(dep(y,z),y,z))((u-322)/S,.5-(v-322)/S)
J={'Root':(None,(0,0,0),(0,0,.1)),'Hips':('Root',(-.05,0,.33),(-.05,0,.42)),'Waist':('Hips',(-.05,0,.43),(-.05,0,.52)),'Chest':('Waist',(-.05,0,.53),(.0,0,.66)),'Neck':('Chest',(.02,0,.66),(.10,0,.73)),'Head':('Neck',(.10,0,.73),(.13,0,.95)),'Jaw':('Head',(.15,0,.71),(.24,0,.62))}
LEG={'1':((.05,.10,.29),(.17,.27,.37),(.25,.33,.20),(.246,.32,.006)),'2':((-.08,.10,.32),(-.17,.27,.35),(-.22,.35,.20),(-.229,.348,0)),'3':((.05,-.09,.29),(.17,-.21,.37),(.24,-.28,.20),(.236,-.276,.01)),'4':((-.06,-.10,.30),(-.10,-.26,.37),(-.14,-.35,.20),(-.139,-.352,.006)),'5':((-.09,-.05,.34),(-.19,-.09,.36),(-.285,-.11,.20),(-.289,-.104,.005))}
for k,(a_,b_,c_,d_) in LEG.items():J['L1_'+k]=('Hips',a_,b_);J['L2_'+k]=('L1_'+k,b_,c_);J['L3_'+k]=('L2_'+k,c_,d_)
def arm(n,*p):
    a=[px(*q) for q in p];J['UpA_'+n]=('Chest',a[0],a[1]);J['LoA_'+n]=('UpA_'+n,a[1],a[2]);J['Hnd_'+n]=('LoA_'+n,a[2],a[3]);print(n,[tuple(round(c,3) for c in q) for q in a])
arm('A',(268,282),(220,326),(180,268),(170,232));arm('B',(405,282),(445,326),(478,302),(512,335));arm('C',(290,300),(258,368),(302,448),(318,498));arm('D',(395,315),(425,375),(460,450),(470,505))
u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.reshape(-1);n=len(u);E=inv[np.array([e.vertices for e in me.data.edges])];E=E[E[:,0]!=E[:,1]];L=np.linalg.norm(u[E[:,0]]-u[E[:,1]],axis=1)+1e-6
wheel=np.zeros(n,bool);e=E;l=L
G=coo_matrix((np.r_[l,l],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr()
def seg(p,a,b):
    a,b=np.array(a),np.array(b);t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1),t
limbs={**{k:['UpA_'+k,'LoA_'+k,'Hnd_'+k] for k in 'ABCD'},**{'g'+k:['L1_'+k,'L2_'+k,'L3_'+k] for k in LEG},'T':['Hips','Waist','Chest'],'H':['Neck','Head']};D=[]
for k,bs in limbs.items():
    s=np.zeros(n,bool)
    if k=='T':s=(abs(u[:,1])<.07)&(u[:,2]>.34)&(u[:,2]<.66)&(u[:,0]<.08)|(abs(u[:,1])<.045)&(u[:,2]>.27)&(u[:,2]<.40)&(u[:,0]>-.12)&(u[:,0]<.04)|(u[:,2]>.6)&(u[:,2]<.80)&(u[:,0]<-.0)
    elif k=='H':s=(u[:,2]>.74)&(u[:,0]>.03)|(u[:,0]>.16)&(u[:,2]>.6)&(abs(u[:,1])<.09)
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
        a=sm(cl((z-.38)/.07));b=sm(cl((z-.48)/.08));w[I,ix['Hips']]=1-a;w[I,ix['Waist']]=a*(1-b);w[I,ix['Chest']]=a*b
    elif k=='H':
        t_=((p-np.array((.02,0,.66)))@np.array((.09,0,.10)))/(.09**2+.10**2);a=np.where((p[:,0]>.15)|(z>.80),1,sm(cl((t_-.6)/.5)));q_=sm(cl((.712-z)/.02))*sm(cl((p[:,0]-.13)/.03))*(abs(p[:,1])<.075);w[I,ix['Neck']]=1-a;w[I,ix['Head']]=a*(1-q_);w[I,ix['Jaw']]=a*q_
    else:
        ds=np.array([seg(p,*J[b][1:])[0] for b in bs]);q=1/np.maximum(ds,.006)**5;q/=q.sum(0)
        for b,r in zip(bs,q):w[I,ix[b]]=r
A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for _ in range(12):w=.4*w+.6*(A@w)
w[w<.02]=0;o=np.sort(w,1)[:,-4][:,None];w[w<o]=0;w/=np.maximum(w.sum(1,keepdims=True),1e-9)
ad=bpy.data.armatures.new('Rig');ar=bpy.data.objects.new('Rig',ad);bpy.context.scene.collection.objects.link(ar);bpy.context.view_layer.objects.active=ar;bpy.ops.object.mode_set(mode='EDIT')
for k,(p,h,t) in J.items():
    b=ad.edit_bones.new(k);b.head=h;b.tail=t;b.roll=0
    if p:b.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT');full=w[inv];
for k in names:
    g=me.vertex_groups.new(name=k);c=full[:,ix[k]]
    for i in np.where(c>0)[0]:g.add([int(i)],float(c[i]),'REPLACE')
me.parent=ar;mo=me.modifiers.new('Rig','ARMATURE');mo.object=ar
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

hd={k:V(v[1]) for k,v in J.items()}
def legq(k,sw,lift):   # swing the leg about the hip, fold it to lift the claw
    a_,b_,c_,d_=map(V,LEG[k]);o=(b_-a_);o.z=0;o.normalize();ax_=V((0,0,1)).cross(o);f=lambda d:Q(ax_,math.radians(d));z=Q((0,0,1),math.radians(sw))
    return {'L1_'+k:z@f(-16*lift),'L2_'+k:f(-10*lift),'L3_'+k:f(12*lift)}
def arms(u,c=0,k=1):return {'UpA_A':R(-12*c,0,8*s1(u,k)+10*c),'LoA_A':R(8*s1(u,k,.2)),'Hnd_A':R(16*s1(u,2*k,.2)),'UpA_B':R(-14*c+4*s1(u,k,.3)),'LoA_B':R(7*s1(u,k,.5)-10*c),'Hnd_B':R(14*s1(u,2*k,.1)),'UpA_C':R(-20*c+4*s1(u,k,.6)),'LoA_C':R(-14*c+5*s1(u,k,.7)),'Hnd_C':R(12*s1(u,2*k,.4)),'UpA_D':R(-6*c+3*s1(u,k,.1)),'Hnd_D':R(6*s1(u,3*k))}
def idle(u,t,f):
    b=s1(u,2);q=arms(u);q.update({'Waist':R(2+b),'Chest':R(2*b,4*s1(u)),'Neck':R(3*b,9*s1(u,1,.1)),'Head':R(-2,8*s1(u,1,.2),16*s1(u,1,.3)),'Jaw':R(6+8*b)})
    for k in LEG:q.update(legq(k,0,.12*max(0,s1(u,3,.2*int(k)))))
    pose(f,q,Q(),(0,0,0))
def crawl(u,t,f):
    q=arms(u,.8);q.update({'Hips':R(4+2*s1(u,2),4*s1(u),3*s1(u,1,.25)),'Waist':R(8),'Chest':R(12+3*s1(u,2,.2),-6*s1(u)),'Neck':R(4,5*s1(u)),'Head':R(-24-4*s1(u,2,.3),0,9*s1(u,1,.4)),'Jaw':R(14+9*s1(u,2))})
    for k,ph in(('1',0),('4',.08),('3',.5),('2',.55),('5',.3)):
        g=(u+ph)%1;sd=1 if LEG[k][1][1]>0 else -1
        if g<.55:sw=13*(1-2*g/.55);li=0
        else:h=(g-.55)/.45;sw=13*(-1+2*ss(h));li=math.sin(math.pi*h)
        q.update(legq(k,-sd*sw,li))
    pose(f,q,Q(),(0,0,.012*s1(u,2,.1)))
def attack(u,t,f):
    r=key(t,((0,0),(.20,1),(.42,-.2),(.7,0),(1.8,0)));l=key(t,((0,0),(.20,0),(.42,1),(1.8,1)));sh=l*(math.sin(t*49)*2.2+math.sin(t*33)*2)
    q={'Hips':R(-14*r+5*l),'Waist':R(-8*r+7*l),'Chest':R(-10*r+9*l+sh*.4),'Neck':R(-10*r+8*l+sh*.5),'Head':R(-6*r-26*l+sh,sh,8*l+sh),'Jaw':R(8+20*r+20*l+6*math.sin(t*24)*l),'UpA_A':R(-34*r-52*l,0,30*r),'LoA_A':R(-18*l),'Hnd_A':R(20*l+sh*2),'UpA_B':R(-34*r-46*l,0,-26*r),'LoA_B':R(-20*l),'UpA_C':R(-40*r-60*l),'LoA_C':R(-26*l),'Hnd_C':R(sh*3),'UpA_D':R(-20*l)}
    for k in LEG:q.update(legq(k,0,.9*max(r,.35*l) if k in '13' else .1))
    pose(f,q,Q(),(-.03*r+.03*l,0,.02*r))
for a in (('Idle',4,idle),('Crawl',.64,crawl),('Attack',1.8,attack)):clip(*a)
bpy.ops.wm.save_as_mainfile(filepath='rig.blend');bpy.ops.export_scene.gltf(filepath='/home/claude/tent/src/clown_widow.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_image_format='AUTO')
