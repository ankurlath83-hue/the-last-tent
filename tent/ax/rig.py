import bpy,numpy as np,math
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];W=me.matrix_world.copy();me.parent=None;me.data.transform(W);me.matrix_world=M()
for o in list(bpy.data.objects):
    if o is not me:bpy.data.objects.remove(o)
me.name='Axolotl';me.data.materials[0].name='S_axolotl'
P=np.array([v.co for v in me.data.vertices])
def dep(y,z,r=.018):
    s=np.sort(P[(abs(P[:,1]-y)<r)&(abs(P[:,2]-z)<r)][:,0])
    return float((s[0]+s[-1])/2) if len(s) else 0.
S=436.4;px=lambda u,v:(lambda y,z:(dep(y,z),y,z))((u-240)/S,.5-(v-240)/S)
J={'Root':(None,(0,0,0),(0,0,.1)),'Hips':('Root',(0,0,.42),(0,0,.50)),'Chest':('Hips',(0,0,.51),(0,0,.70)),'Neck':('Chest',(0,0,.71),(.0,0,.79)),'Head':('Neck',(0,0,.79),(0,0,.95))}
def arm(n,*p):
    a=[px(*q) for q in p];J['UpA_'+n]=('Chest',a[0],a[1]);J['LoA_'+n]=('UpA_'+n,a[1],a[2]);J['Hnd_'+n]=('LoA_'+n,a[2],a[3]);print(n,[tuple(round(c,3) for c in q) for q in a])
arm('A',(203,190),(166,205),(143,165),(120,138));arm('B',(281,190),(320,205),(340,165),(360,140))
u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.reshape(-1);n=len(u);E=inv[np.array([e.vertices for e in me.data.edges])];E=E[E[:,0]!=E[:,1]];L=np.linalg.norm(u[E[:,0]]-u[E[:,1]],axis=1)+1e-6
wheel=np.zeros(n,bool);e=E;l=L
G=coo_matrix((np.r_[l,l],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr()
def seg(p,a,b):
    a,b=np.array(a),np.array(b);t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1),t
limbs={**{k:['UpA_'+k,'LoA_'+k,'Hnd_'+k] for k in 'AB'},'T':['Hips','Chest'],'H':['Neck','Head']};D=[]
for k,bs in limbs.items():
    s=np.zeros(n,bool)
    if k=='T':s=(abs(u[:,1])<.08)&(u[:,2]>.35)&(u[:,2]<.70)|(u[:,2]<.50)|(u[:,2]>.64)&(u[:,2]<.72)&(abs(u[:,1])<.12)
    elif k=='H':s=(u[:,2]>.80)&(np.hypot(u[:,1],0)<.24)&~((abs(u[:,1])>.235)&(u[:,2]<.80))
    else:
        for i,b in enumerate(bs):
            d,t=seg(u,*J[b][1:]);s|=(d<(.03 if i<2 else .035))&(t>=(.55 if i==0 else 0))
    s&=~wheel;print(k,s.sum(),end=' ');D.append(dijkstra(G,indices=np.where(s)[0],min_only=True))
D=np.array(D);bad=~np.isfinite(D.min(0))&~wheel;lab=D.argmin(0);print('\nloose',bad.sum(),'wheel',wheel.sum())
gd=~bad&~wheel
if bad.any():lab[bad]=lab[gd][cKDTree(u[gd]).query(u[bad])[1]]
names=[b for b in J if b!='Root'];ix={b:i for i,b in enumerate(names)};w=np.zeros((n,len(names)));sm=lambda x:x*x*(3-2*x);cl=lambda x:np.clip(x,0,1)
for li,(k,bs) in enumerate(limbs.items()):
    I=np.where((lab==li)&~wheel)[0];p=u[I];z=p[:,2]
    if k=='T':
        a=sm(cl((z-.46)/.08));w[I,ix['Hips']]=1-a;w[I,ix['Chest']]=a
    elif k=='H':
        a=np.where((z>.80)|(z>.9),1,sm(cl((z-.745)/.05)));w[I,ix['Neck']]=(1-a);w[I,ix['Head']]=a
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

def idle(u,t,f):   # plays a slow waltz
    b=s1(u,4);pose(f,{'Hips':R(2*b,5*s1(u,2),3*s1(u,2,.1)),'Chest':R(3*b,7*s1(u,2,.1),5*s1(u,2,.2)),'Neck':R(3*b,6*s1(u,1)),'Head':R(-3+3*b,9*s1(u,1,.1),13*s1(u,2,.3)),'UpA_A':R(9*s1(u,2,.2),0,12*s1(u,2)),'LoA_A':R(9*s1(u,2,.4),0,14*s1(u,2,.2)),'Hnd_A':R(14*s1(u,4,.3)),'UpA_B':R(9*s1(u,2,.7),0,-12*s1(u,2,.5)),'LoA_B':R(9*s1(u,2,.9),0,-14*s1(u,2,.7)),'Hnd_B':R(14*s1(u,4,.8))})
clip('Idle',6.24,idle);
bpy.ops.wm.save_as_mainfile(filepath='rig.blend');bpy.ops.export_scene.gltf(filepath='/home/claude/tent/src/axolotl.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_image_format='AUTO')
