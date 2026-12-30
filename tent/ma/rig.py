import bpy,numpy as np,math
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];W=me.matrix_world.copy();me.parent=None;me.data.transform(W);me.matrix_world=M()
for o in list(bpy.data.objects):
    if o is not me:bpy.data.objects.remove(o)
me.name='Mannequin';me.data.materials[0].name='S_mannequin'
P=np.array([v.co for v in me.data.vertices])
def dep(y,z,r=.018):
    s=np.sort(P[(abs(P[:,1]-y)<r)&(abs(P[:,2]-z)<r)][:,0])
    return float((s[0]+s[-1])/2) if len(s) else 0.
S=585.5;px=lambda u,v:(lambda y,z:(dep(y,z),y,z))((u-322)/S,.5-(v-322)/S)
J={'Root':(None,(0,0,0),(0,0,.1)),'Hips':('Root',(-.01,0,.52),(-.01,0,.60)),'Chest':('Hips',(-.01,0,.62),(-.01,0,.80)),'Neck':('Chest',(-.01,0,.835),(0,0,.875)),'Head':('Neck',(0,0,.875),(0,0,.99))}
for n,s_ in(('L',1),('R',-1)):
    y=lambda v:s_*v
    J['UpA_'+n]=('Chest',(-.005,y(.105),.785),(0,y(.248),.778));J['LoA_'+n]=('UpA_'+n,(0,y(.248),.778),(0,y(.389),.777));J['Hnd_'+n]=('LoA_'+n,(0,y(.389),.777),(0,y(.49),.777))
    J['UpL_'+n]=('Hips',(-.01,y(.055),.50),(-.01,y(.054),.303));J['LoL_'+n]=('UpL_'+n,(-.01,y(.054),.303),(-.015,y(.055),.088));J['Ft_'+n]=('LoL_'+n,(-.015,y(.055),.088),(.06,y(.058),.02))
u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.reshape(-1);n=len(u);E=inv[np.array([e.vertices for e in me.data.edges])];E=E[E[:,0]!=E[:,1]];L=np.linalg.norm(u[E[:,0]]-u[E[:,1]],axis=1)+1e-6
e=E
names=[b for b in J if b!='Root'];ix={b:i for i,b in enumerate(names)};w=np.zeros((n,len(names)));cl=lambda x:np.clip(x,0,1);sm=lambda x:x*x*(3-2*x)
x,y,z=u.T;ay=abs(y)
for i in range(n):
    S_='L' if y[i]>0 else 'R'
    if ay[i]>.105 and z[i]>.70:
        k=sm(cl((ay[i]-.105)/.035));m=ix['LoA_'+S_] if ay[i]>.248 else ix['UpA_'+S_]
        if ay[i]>.389:m=ix['Hnd_'+S_]
        w[i,m]+=k;w[i,ix['Chest']]+=1-k
    elif z[i]>.845 and ay[i]<.07:
        k=sm(cl((z[i]-.855)/.02));k=1 if x[i]>.045 and z[i]>.84 else k;w[i,ix['Head']]=k;w[i,ix['Neck']]=1-k
    elif z[i]>.60:
        k=sm(cl((z[i]-.60)/.05));w[i,ix['Chest']]=k;w[i,ix['Hips']]=1-k
    else:
        t=(x[i]<-.055 and z[i]>.40) ;k=0 if t else sm(cl((.505-z[i])/.05))
        m='Ft_' if z[i]<.092 else 'LoL_' if z[i]<.303 else 'UpL_';w[i,ix[m+S_]]=k;w[i,ix['Hips']]=1-k
A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for _ in range(2):w=.6*w+.4*(A@w)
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

def P_(q,drop=(0,0,0),root=Q()):return lambda u,t,f:pose(f,q,root,drop)
D=lambda l=78,r=78,f=0:{'UpA_L':R(0,-f,-l),'UpA_R':R(0,f,r)}
PO={
'Stand':P_({**D(),'LoA_L':R(0,-14),'LoA_R':R(0,14),'Head':R(6,0,0)}),
'Tilt':P_({**D(74,80),'LoA_L':R(0,-20),'LoA_R':R(0,10),'Head':R(4,14,24),'Chest':R(2,0,3)}),
'Reach':P_({'UpA_L':R(0,-76,-4),'UpA_R':R(0,80,10),'LoA_L':R(0,-12),'LoA_R':R(0,8),'Hnd_L':R(0,0,14),'Chest':R(8),'Neck':R(4),'Head':R(-4,-6,8),'UpL_L':R(-16),'UpL_R':R(12),'LoL_R':R(8),'Ft_R':R(-14),'Ft_L':R(8)},(0,0,-.012)),
'Point':P_({'UpA_R':R(0,86,2),'UpA_L':R(0,0,-80),'LoA_L':R(0,-22),'Head':R(8,8,-6),'Chest':R(3,-10)}),
'Wave':P_({'UpA_L':R(0,-20,8),'LoA_L':R(0,0,84),'Hnd_L':R(0,0,10),'UpA_R':R(0,0,80),'LoA_R':R(0,16),'Head':R(2,-8,-16)}),
'Walk':P_({'UpA_L':R(0,24,-74),'UpA_R':R(0,34,70),'LoA_L':R(0,-20),'LoA_R':R(0,34),'UpL_L':R(-26),'LoL_L':R(8),'UpL_R':R(20),'LoL_R':R(16),'Ft_R':R(-18),'Ft_L':R(14),'Chest':R(7,-6),'Head':R(-5,6)},(0,0,-.032)),
'Stoop':P_({'Hips':R(10),'Chest':R(40),'Neck':R(6),'Head':R(-42,0,14),'UpA_L':R(0,-60,-34),'UpA_R':R(0,64,30),'LoA_L':R(0,-26),'LoA_R':R(0,20),'UpL_L':R(-34),'LoL_L':R(36),'UpL_R':R(-6),'LoL_R':R(28),'Ft_L':R(-10),'Ft_R':R(-22)},(-.03,0,-.03)),
'Bow':P_({**D(60,84,30),'Chest':R(48),'Head':R(-10,0,20),'LoA_L':R(0,-70)}),
}
def attack(u,t,f):
    k=key(t,((0,0),(.16,1),(1.8,1)));sh=k*(math.sin(t*41)*2+math.sin(t*29)*1.6);q={'Hips':R(6*k),'Chest':R(16*k+sh*.4),'Neck':R(4),'Head':R(-18*k+sh,sh,18*math.sin(t*2.6)*k+sh),'UpA_L':R(0,-84,14*k+sh),'UpA_R':R(0,84,-14*k-sh),'LoA_L':R(0,-10*k),'LoA_R':R(0,10*k),'Hnd_L':R(0,-24*k,18),'Hnd_R':R(0,24*k,-18),'UpL_L':R(-20),'LoL_L':R(10),'UpL_R':R(14),'LoL_R':R(12)};pose(f,q,Q(),(0,0,-.02))
for k,fn in PO.items():clip(k,.05,fn)
clip('Attack',1.8,attack)
bpy.ops.wm.save_as_mainfile(filepath='rig.blend');bpy.ops.export_scene.gltf(filepath='/home/claude/tent/src/mannequin.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_image_format='AUTO')
