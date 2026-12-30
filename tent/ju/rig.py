import bpy,numpy as np,math
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from scipy.sparse import coo_matrix,diags
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];W=me.matrix_world.copy();me.parent=None;me.data.transform(W);me.matrix_world=M()
for o in list(bpy.data.objects):
    if o is not me:bpy.data.objects.remove(o)
me.name='Juggler';me.data.materials[0].name='S_juggler';P=np.array([v.co for v in me.data.vertices])
A={'UL':((-.08,-.17,.62),(-.04,-.27,.665),(.04,-.31,.79)),'ML':((-.10,-.19,.53),(.0,-.27,.51),(.08,-.39,.55)),'UR':((-.08,.17,.62),(-.04,.265,.665),(.02,.32,.82)),'MR':((-.12,.18,.57),(-.10,.26,.57),(-.04,.39,.61)),'LR':((-.04,.17,.46),(.0,.24,.455),(.02,.35,.47))}
J={'Root':(None,(0,0,0),(0,0,.1)),'Spine':('Root',(-.08,-.02,.26),(-.08,-.02,.62)),'Head':('Spine',(-.08,0,.66),(-.08,0,1.))}
for k,(a,b,c) in A.items():J['Arm_'+k]=('Spine',a,b);J['For_'+k]=('Arm_'+k,b,c)
u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.reshape(-1);n=len(u);E=inv[np.array([e.vertices for e in me.data.edges])];E=E[E[:,0]!=E[:,1]]
def seg(p,a,b):
    a,b=np.array(a),np.array(b);t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1),t
names=list(J);ix={b:i for i,b in enumerate(names)};w=np.zeros((n,len(names)));sm=lambda x:x*x*(3-2*x);cl=lambda x:np.clip(x,0,1);x,y,z=u.T
sp=sm(cl((z-.14)/.16));hd=sm(cl((z-.655)/.05))*(abs(y+.01)<.205);w[:,0]=1-sp;w[:,ix['Spine']]=sp*(1-hd);w[:,ix['Head']]=sp*hd
D={k:np.minimum(seg(u,a,b)[0]*1.25,seg(u,b,c)[0]) for k,(a,b,c) in A.items()};near=np.array([D[k] for k in A]).argmin(0)
for i,(k,(a,b,c)) in enumerate(A.items()):
    s=1 if y[0]*0+a[1]>0 else -1;q=(near==i)&(y*s>.165)&(D[k]<.10)&(z>.40)&((hd<.5)|(y*s>.225)&(z<.86)&(x>-.12));q&=~((np.linalg.norm(u-np.array([-.0,s*.185,.85]),axis=1)<.115)&(D[k]>.045)) if k in('UL','UR') else True
    if k=='ML':q&=~((x>.0)&(y>-.24)&(z<.50))
    ar=sm(cl((y*s-.165)/.05));el=sm(cl((seg(u,b,c)[1]*1+(y*s>abs(b[1]))*.12)/.16));w[q]*=(1-ar[q])[:,None];w[q,ix['Arm_'+k]]+=(ar*(1-el))[q];w[q,ix['For_'+k]]+=(ar*el)[q];print(k,q.sum(),end=' ')
Am=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();Am=diags(1/np.maximum(np.asarray(Am.sum(1)).ravel(),1))@Am
for _ in range(8):w=.45*w+.55*(Am@w)
w[w<.02]=0;o=np.sort(w,1)[:,-4][:,None];w[w<o]=0;w/=w.sum(1,keepdims=True)
ad=bpy.data.armatures.new('Rig');ar=bpy.data.objects.new('Rig',ad);bpy.context.scene.collection.objects.link(ar);full=w[inv]
for k in names:
    g=me.vertex_groups.new(name=k);c=full[:,ix[k]]
    for i in np.where(c>0)[0]:g.add([int(i)],float(c[i]),'REPLACE')
bpy.context.view_layer.objects.active=ar;bpy.ops.object.mode_set(mode='EDIT')
for k,(p,h,t) in J.items():
    b=ad.edit_bones.new(k);b.head=h;b.tail=t;b.roll=0
    if p:b.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT');me.parent=ar;mo=me.modifiers.new('Rig','ARMATURE');mo.object=ar
FPS=24;s1=lambda t,k=1,p=0:math.sin(2*math.pi*(t*k+p));ax=lambda a,d:Q(a,math.radians(d));R=lambda p=0,y=0,r=0:ax((0,0,1),y)@ax((0,1,0),p)@ax((1,0,0),r)
rest={b.name:b.matrix_local.to_quaternion() for b in ad.bones};last={}
for b in ar.pose.bones:b.rotation_mode='QUATERNION'
def pose(f,q,drop=(0,0,0)):
    w_={'Root':Q()}
    for k,(p,_,_) in J.items():
        if p:w_[k]=w_[p]@q.get(k,Q())
    for b in ar.pose.bones:
        k=b.name;p=J[k][0];rq=rest[k];l=(w_[p].inverted()@w_[k]) if p else Q();x=rq.inverted()@l@rq
        if k in last and last[k].dot(x)<0:x.negate()
        last[k]=x.copy();b.rotation_quaternion=x;b.keyframe_insert('rotation_quaternion',frame=f)
        if k=='Spine':b.location=rq.inverted()@V(drop);b.keyframe_insert('location',frame=f)
def clip(name,T,fn):
    last.clear();act=bpy.data.actions.new(name);ar.animation_data_create();ar.animation_data.action=act;N=round(T*FPS)
    for i in range(N+1):fn(i/N,i/FPS,i+1)
    act.use_fake_user=True;tr=ar.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,1,act);tr.mute=True;ar.animation_data.action=None;print('clip',name,N)
SG={'UL':-1,'ML':-1,'UR':1,'MR':1,'LR':1};PH={'UL':0,'UR':.5,'ML':.25,'MR':.75,'LR':.1}
def arms(q,u,k,am):
    for a in A:s=SG[a];w1=s1(u,k,PH[a]);q['Arm_'+a]=R(0,0,s*am*.5*w1);q['For_'+a]=R(4*w1,-s*5*w1,s*am*s1(u,k,PH[a]+.06))
def juggle(u,t,f):q={'Spine':R(1.5*s1(u,2),4*s1(u),2.5*s1(u,1,.2)),'Head':R(-4+3*s1(u,2,.2),7*s1(u,1,.1),7*s1(u,1,.4))};arms(q,u,4,15);pose(f,q,(0,0,.004*s1(u,4)))
def talk(u,t,f):q={'Spine':R(5+2*s1(u,2),3*s1(u),0),'Head':R(3+6*s1(u,5),8*s1(u,2),9*s1(u,3,.3))};arms(q,u,2,9);pose(f,q,(0,0,.003*s1(u,5)))
clip('Juggle',4,juggle);clip('Talk',3,talk)
bpy.ops.wm.save_as_mainfile(filepath='rig.blend');bpy.ops.export_scene.gltf(filepath='/home/claude/tent/src/juggler.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_image_format='AUTO')
