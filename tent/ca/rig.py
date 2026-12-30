import bpy,numpy as np,math
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];W=me.matrix_world.copy();me.parent=None;me.data.transform(W);me.matrix_world=M()
for o in list(bpy.data.objects):
    if o is not me:bpy.data.objects.remove(o)
me.name='Carousel';me.data.materials[0].name='S_carousel'
P=np.array([v.co for v in me.data.vertices])
# heads: name,(base of neck),(skull centre),(nose)
H=[('1',(.14,-.055,.36),(.335,-.135,.61),(.41,-.155,.59)),('2',(.13,.07,.36),(.315,.155,.56),(.385,.185,.545)),('3',(.02,-.17,.36),(.145,-.245,.50),(.21,-.28,.485)),('4',(.02,.17,.36),(.14,.255,.48),(.21,.29,.455)),('5',(-.14,-.27,.35),(-.085,-.44,.51),(-.05,-.47,.515)),('6',(-.14,.27,.35),(-.085,.455,.505),(-.05,.49,.48))]
J={'Root':(None,(0,0,0),(0,0,.1))}
for n,b,c,o in H:
    b,c,o=V(b),V(c),V(o);k=c-(c-b).normalized()*.07;J['Neck_'+n]=('Root',tuple(b),tuple(k));J['Head_'+n]=('Neck_'+n,tuple(k),tuple(o))
for s,sg in(('R',-1),('L',1)):J['Arm_'+s]=('Root',(.27,sg*.27,.26),(.35,sg*.335,.215));J['Hnd_'+s]=('Arm_'+s,(.35,sg*.335,.215),(.45,sg*.39,.10))
u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.reshape(-1);n=len(u);E=inv[np.array([e.vertices for e in me.data.edges])];E=E[E[:,0]!=E[:,1]];L=np.linalg.norm(u[E[:,0]]-u[E[:,1]],axis=1)+1e-6
def seg(p,a,b):
    a,b=np.array(a),np.array(b);t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1),t
G=coo_matrix((np.r_[L,L],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr()
names=[b for b in J];ix={b:i for i,b in enumerate(names)};w=np.zeros((n,len(names)));w[:,0]=1;sm=lambda x:x*x*(3-2*x);cl=lambda x:np.clip(x,0,1)
# thin brass poles run through some necks: keep them still
pole=np.zeros(n,bool)
for a in((.335,0),(-.335,0),(.04,.345),(.035,-.345),(-.285,.16),(-.285,-.16),(.27,-.16),(.27,.155),(-.14,.30),(-.14,-.275),(.145,.125),(.14,-.25),(.14,.265)):pole|=np.hypot(u[:,0]-a[0],u[:,1]-a[1])<.0165
seeds=[u[:,2]<.285,u[:,2]>.70,(np.hypot(u[:,0],u[:,1])<.10)&(u[:,2]>.3)];rd=dijkstra(G,indices=np.where(seeds[0]|seeds[1]|seeds[2])[0],min_only=True)
for nme,b,c,o in H:
    _,hb,ht=J['Head_'+nme];ch=np.array(c);d=np.linalg.norm((u-ch)/np.array([1,1,1.12]),axis=1);s=d<.055;dg=dijkstra(G,indices=np.where(s)[0],min_only=True)
    ds,t=seg(u,J['Neck_'+nme][1],J['Neck_'+nme][2]);near=(np.minimum(ds,d*.55)<.085)&(u[:,2]>.325)&(np.isfinite(dg))&(dg<.42)&(u[:,2]<.70)&(dg<rd*2.2)&~pole
    lowk=sm(cl((u[:,2]-.325)/.10));hk=sm(cl((dg*-1+.17)/.06));skull=(d<.125)&(u[:,2]<.70)&(u[:,2]>.40)&(dg<.30)&~pole;near|=skull;k=near*lowk;hk=np.maximum(hk,sm(cl((.125-d)/.03))*skull);w[near,0]=1-k[near];w[near,ix['Neck_'+nme]]=(k*(1-hk))[near];w[near,ix['Head_'+nme]]=(k*hk)[near];print(nme,near.sum(),end=' ')
for s,sg in(('R',-1),('L',1)):
    r=np.hypot(u[:,0],u[:,1]);d,t=seg(u,*J['Hnd_'+s][1:]);da,ta=seg(u,*J['Arm_'+s][1:]);q=(np.minimum(d,da)<.085)&(r>.405)&(u[:,1]*sg>.2)&(u[:,0]>.24)&(u[:,2]<.29)|(r>.462)&(d<.16)&(u[:,1]*sg>.2)&(u[:,2]<.29)&(u[:,0]>.2)
    a=sm(cl((r-.405)/.03));h=sm(cl((r-.46)/.03));w[q,0]=1-a[q];w[q,ix['Arm_'+s]]=(a*(1-h))[q];w[q,ix['Hnd_'+s]]=(a*h)[q];print(s,q.sum(),end=' ')
A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for _ in range(10):w=.45*w+.55*(A@w)
w[pole]=0;w[pole,0]=1;w[w<.02]=0;o=np.sort(w,1)[:,-4][:,None];w[w<o]=0;w/=np.maximum(w.sum(1,keepdims=True),1e-9)
# eyes that open: two glowing beads on every head
GP={'5':'1','6':'1','3':'2','4':'2','1':'3','2':'3'};nv0=len(me.data.vertices);EY=[];objs=[]
for nme,b,c,o in H:
    c,o=V(c),V(o);f=(o-c);f.z=0;f.normalize();sd=V((-f.y,f.x,0));no=V(o)
    for e in(-1,1):
        p=no-f*.030+sd*e*.026+V((0,0,.030));best=u[np.argmin(np.linalg.norm(u-np.array(p),axis=1))]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=.0085,location=p);q=bpy.context.object;bpy.ops.object.transform_apply();q.data.materials.append(bpy.data.materials.get('S_eye'+GP[nme]) or bpy.data.materials.new('S_eye'+GP[nme]));EY.append((len(q.data.vertices),'Head_'+nme));objs.append(q)
bpy.ops.object.select_all(action='DESELECT');[q.select_set(True) for q in objs];me.select_set(True);bpy.context.view_layer.objects.active=me
ad=bpy.data.armatures.new('Rig');ar=bpy.data.objects.new('Rig',ad);bpy.context.scene.collection.objects.link(ar);full=w[inv]
for k in names:
    g=me.vertex_groups.new(name=k);c=full[:,ix[k]]
    for i in np.where(c>0)[0]:g.add([int(i)],float(c[i]),'REPLACE')
for q,(c,b) in zip(objs,EY):q.vertex_groups.new(name=b).add(list(range(c)),1.,'REPLACE')
bpy.ops.object.join()
bpy.context.view_layer.objects.active=ar;bpy.ops.object.mode_set(mode='EDIT')
for k,(p,h,t) in J.items():
    b=ad.edit_bones.new(k);b.head=h;b.tail=t;b.roll=0
    if p:b.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT');me.parent=ar;mo=me.modifiers.new('Rig','ARMATURE');mo.object=ar
FPS=24;s1=lambda t,k=1,p=0:math.sin(2*math.pi*(t*k+p));ss=lambda x:0 if x<0 else 1 if x>1 else x*x*(3-2*x)
rest={b.name:b.matrix_local.to_quaternion() for b in ad.bones};last={}
for b in ar.pose.bones:b.rotation_mode='QUATERNION'
def key(t,ks):
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b:return x+(y-x)*ss((t-a)/(b-a))
    return ks[-1][1]
az={n:math.atan2(c[1]-b[1],c[0]-b[0]) for n,b,c,o in H}
def loc(a,pit,yaw=0,roll=0):  # pitch: lean outward along the neck's own direction
    ax=V((-math.sin(a),math.cos(a),0));f=V((math.cos(a),math.sin(a),0));return Q((0,0,1),math.radians(yaw))@Q(ax,math.radians(pit))@Q(f,math.radians(roll))
def pose(f,q,sc={}):
    w_={'Root':Q()}
    for k,(p,_,_) in J.items():
        if p:w_[k]=w_[p]@q.get(k,Q())
    for b in ar.pose.bones:
        k=b.name;p=J[k][0];rq=rest[k];l=(w_[p].inverted()@w_[k]) if p else Q();x=rq.inverted()@l@rq
        if k in last and last[k].dot(x)<0:x.negate()
        last[k]=x.copy();b.rotation_quaternion=x;b.keyframe_insert('rotation_quaternion',frame=f)
        if k[:3] in('Nec','Arm'):b.scale=(1,sc.get(k,1),1);b.keyframe_insert('scale',frame=f)
def clip(name,T,fn):
    last.clear();act=bpy.data.actions.new(name);ar.animation_data_create();ar.animation_data.action=act;N=round(T*FPS)
    for i in range(N+1):fn(i/N,i/FPS,i+1)
    act.use_fake_user=True;tr=ar.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,1,act);tr.mute=True;ar.animation_data.action=None;print('clip',name,N)
aA={'R':math.atan2(-.335,.35),'L':math.atan2(.335,.35)}
def spin(u,t,f):
    q={}
    for i,(n,*_) in enumerate(H):q['Neck_'+n]=loc(az[n],6*s1(u,1,i*.17),5*s1(u,1,i*.3));q['Head_'+n]=loc(az[n],9*s1(u,2,i*.21),8*s1(u,1,i*.13),12*s1(u,1,i*.37))
    for s,sg in(('R',-1),('L',1)):q['Arm_'+s]=loc(aA[s],-26+7*s1(u,2,.2+.25*sg),sg*12*s1(u,1,.1));q['Hnd_'+s]=loc(aA[s],-24+12*s1(u,2,.3*sg))
    pose(f,q,{'Arm_R':2.5,'Arm_L':2.5})
def stare(u,t,f):  # everything holds still. the heads strain forward
    q={}
    for i,(n,*_) in enumerate(H):q['Neck_'+n]=loc(az[n],9+1.2*s1(u,3,i*.2),-math.degrees(az[n])*.22);q['Head_'+n]=loc(az[n],4+1.5*s1(u,5,i*.3),-math.degrees(az[n])*.35)
    for s,sg in(('R',-1),('L',1)):q['Arm_'+s]=loc(aA[s],2);q['Hnd_'+s]=loc(aA[s],4*s1(u,4,.2*sg))
    pose(f,q)
def attack(u,t,f):
    r=key(t,((0,0),(.18,1),(.40,0),(1.8,0)));l=key(t,((0,0),(.18,0),(.40,1),(1.8,1)));sh=l*(math.sin(t*47)*3+math.sin(t*31)*2);q={};sc={}
    for i,(n,*_) in enumerate(H):
        m=1 if n in'12' else .5;q['Neck_'+n]=loc(az[n],-22*r+(17 if n in '12' else 10)*l+sh*.3,-math.degrees(az[n])*.8*l*m);q['Head_'+n]=loc(az[n],-10*r-(12 if n in '12' else 5)*l+sh,-math.degrees(az[n])*.2*l,sh*2);sc['Neck_'+n]=1+l*(.38 if n in '12' else .15)
    for s,sg in(('R',-1),('L',1)):q['Arm_'+s]=loc(aA[s],-40*r-30*l,-sg*28*l);q['Hnd_'+s]=loc(aA[s],-30*r+30*l+sh*2);sc['Arm_'+s]=1+1.2*l
    pose(f,q,sc)
def die(u,t,f):
    q={};d=ss(t/2.2);sh=(1-d)*math.sin(t*43)*7
    for i,(n,*_) in enumerate(H):q['Neck_'+n]=loc(az[n],24*ss((t-.2*i)/1.4)+sh,sh);q['Head_'+n]=loc(az[n],46*ss((t-.2*i-.3)/1.2)+sh,0,20*d)
    for s,sg in(('R',-1),('L',1)):q['Arm_'+s]=loc(aA[s],30*d+sh);q['Hnd_'+s]=loc(aA[s],30*d)
    pose(f,q)
for a in (('Spin',4,spin),('Stare',4,stare),('Attack',1.8,attack),('Die',3.5,die)):clip(*a)
bpy.ops.wm.save_as_mainfile(filepath='rig.blend');bpy.ops.export_scene.gltf(filepath='/home/claude/tent/src/carousel_boss.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_image_format='AUTO')
