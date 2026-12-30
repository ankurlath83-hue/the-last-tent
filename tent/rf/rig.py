import bpy,numpy as np,math
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
bpy.ops.wm.open_mainfile(filepath='turned.blend');me=[o for o in bpy.data.objects if o.type=='MESH'][0]
for o in list(bpy.data.objects):
    if o is not me:bpy.data.objects.remove(o)
me.name='Reflection';me.data.materials[0].name='S_reflection'
P=np.array([v.co for v in me.data.vertices])
J={'Root':(None,(0,0,0),(0,0,.1)),'Hips':('Root',(-.12,-.04,.93),(-.30,.01,.86)),'Chest':('Root',(-.12,-.04,.93),(.10,-.08,.88)),'Neck':('Chest',(.13,-.07,.82),(.17,-.06,.71)),'Head':('Neck',(.17,-.05,.71),(.21,0,.50)),'Jaw':('Head',(.17,-.03,.675),(.30,.03,.73)),'Hair':('Head',(.16,-.03,.52),(.17,-.03,.30))}
def limb(par,ns,p):
    for i,n in enumerate(ns):J[n]=(par if i==0 else ns[i-1],p[i],p[i+1])
limb('Chest',('UpA_R','LoA_R','Hnd_R'),((.18,-.21,.81),(.45,-.21,.595),(.455,-.12,.29),(.53,-.08,.08)))
limb('Chest',('UpA_L','LoA_L','Hnd_L'),((.05,.06,.80),(.0,.185,.54),(.11,.13,.20),(.21,.18,.04)))
limb('Hips',('Thi_R','Shi_R','Fot_R'),((-.32,-.05,.83),(-.535,-.035,.61),(-.39,-.125,.26),(-.50,-.13,.13)))
limb('Hips',('Thi_L','Shi_L','Fot_L'),((-.29,.09,.80),(-.40,.175,.57),(-.295,.125,.20),(-.40,.21,.06)))
u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.reshape(-1);n=len(u);E=inv[np.array([e.vertices for e in me.data.edges])];E=E[E[:,0]!=E[:,1]];L=np.linalg.norm(u[E[:,0]]-u[E[:,1]],axis=1)+1e-6
e=E;l=L;wheel=np.zeros(n,bool)
G=coo_matrix((np.r_[l,l],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr()
def seg(p,a,b):
    a,b=np.array(a),np.array(b);t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1),t
limbs={'AR':['UpA_R','LoA_R','Hnd_R'],'AL':['UpA_L','LoA_L','Hnd_L'],'LR':['Thi_R','Shi_R','Fot_R'],'LL':['Thi_L','Shi_L','Fot_L'],'T':['Hips','Chest'],'H':['Neck','Head','Jaw','Hair']};D=[]
def tors(p):
    d1,_=seg(p,*J['Hips'][1:]);d2,_=seg(p,*J['Chest'][1:]);return np.minimum(d1,d2)
for k,bs in limbs.items():
    s=np.zeros(n,bool)
    if k=='T':s=tors(u)<.13;s&=(u[:,2]>.74)
    elif k=='H':
        c=np.array([.17,-.02,.60]);s=(np.linalg.norm((u-c)/np.array([.15,.105,.13]),axis=1)<1);dd=np.minimum(seg(u,*J['UpA_L'][1:])[0],seg(u,*J['LoA_L'][1:])[0]);s&=dd>.07;s&=seg(u,*J['UpA_R'][1:])[0]>.07
    else:
        for i,b in enumerate(bs):
            d,t=seg(u,*J[b][1:]);s|=(d<(.045 if i==0 else .035))&(t>=(.35 if i==0 else 0))
    print(k,s.sum(),end=' ');D.append(dijkstra(G,indices=np.where(s)[0],min_only=True))
D=np.array(D);bad=~np.isfinite(D.min(0))&~wheel;lab=D.argmin(0);print('\nloose',bad.sum(),'wheel',wheel.sum())
gd=~bad&~wheel
if bad.any():lab[bad]=lab[gd][cKDTree(u[gd]).query(u[bad])[1]]
names=[b for b in J if b!='Root'];ix={b:i for i,b in enumerate(names)};w=np.zeros((n,len(names)));sm=lambda x:x*x*(3-2*x);cl=lambda x:np.clip(x,0,1)
for li,(k,bs) in enumerate(limbs.items()):
    I=np.where((lab==li)&~wheel)[0];p=u[I];z=p[:,2]
    if k=='T':
        a=sm(cl((p[:,0]+.20)/.16));w[I,ix['Hips']]=1-a;w[I,ix['Chest']]=a
    elif k=='H':
        nk=sm(cl((z-.69)/.06))*np.where(p[:,0]>.215,0,1);hr=sm(cl((.50-z)/.12))+sm(cl((.10-p[:,0])/.06));hr=np.clip(hr,0,1)*(p[:,0]<.235);jw=sm(cl((z-.672-(p[:,0]-.17)*.10)/.012))*sm(cl((p[:,0]-.20)/.03));nk*=1-jw
        w[I,ix['Neck']]=nk;r_=1-nk;w[I,ix['Jaw']]=r_*jw;w[I,ix['Hair']]=r_*(1-jw)*hr;w[I,ix['Head']]=r_*(1-jw)*(1-hr)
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
bpy.ops.object.mode_set(mode='OBJECT');full=w[inv]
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

LIM={'R':(1,),'L':(0,)}
def fore(q,s,ph,am,lift,u,k=1):
    c=math.cos(2*math.pi*(u*k+ph));up=max(0,math.sin(2*math.pi*(u*k+ph)));sg=1 if s=='R' else -1
    q['UpA_'+s]=R(-am*c-lift*.5*up,0,0);q['LoA_'+s]=R(-am*.25*c-lift*up);q['Hnd_'+s]=R(am*.6*c+lift*1.4*up)
def hind(q,s,ph,am,lift,u,k=1):
    c=math.cos(2*math.pi*(u*k+ph));up=max(0,math.sin(2*math.pi*(u*k+ph)))
    q['Thi_'+s]=R(-am*c-lift*.3*up);q['Shi_'+s]=R(-am*.2*c+lift*up);q['Fot_'+s]=R(am*.7*c-lift*.6*up)
def idle(u,t,f):  # breathes, then the head turns too far
    b=s1(u,2);tw=key(u,((0,0),(.42,0),(.47,1),(.62,1),(.68,0),(1,0)));j=math.sin(t*53)*tw
    q={'Chest':R(1.5*b),'Hips':R(-1.2*b),'Neck':R(4*b,8*s1(u)),'Head':R(3*b+2*j,-24+14*s1(u,1,.1)+62*tw,10*s1(u,1,.3)+3*j),'Jaw':R(-5-6*b-12*tw),'Hair':R(6*s1(u,1,.4),0,9*s1(u,2,.2)),'Hnd_R':R(6*s1(u,3)),'Hnd_L':R(5*s1(u,2,.4)),'LoA_R':R(2*b),'LoA_L':R(-2*b)};pose(f,q,R(0,0,1.2*s1(u)),(0,0,.004*b))
def crawl(u,t,f):
    q={'Chest':R(3*s1(u,2),7*s1(u),5*s1(u,1,.25)),'Hips':R(-3*s1(u,2),7*s1(u),-5*s1(u,1,.25)),'Neck':R(-10+4*s1(u,2),-6*s1(u)),'Head':R(-6,-24+12*s1(u,1,.2),16*s1(u,1,.4)),'Jaw':R(-12-6*s1(u,2)),'Hair':R(16+9*s1(u,2,.3),0,12*s1(u,1,.1))}
    fore(q,'R',0,20,24,u);fore(q,'L',.5,20,24,u);hind(q,'L',.12,17,20,u);hind(q,'R',.62,17,20,u);pose(f,q,R(0,0,2*s1(u)),(0,0,-.02+.012*s1(u,2)))
def run(u,t,f):
    q={'Chest':R(9*s1(u,1,.1),5*s1(u)),'Hips':R(-12*s1(u,1,.1),5*s1(u)),'Neck':R(-24+6*s1(u,1,.3)),'Head':R(-20+5*s1(u,2),-24+10*s1(u),20*s1(u,1,.2)),'Jaw':R(-26-8*s1(u,2)),'Hair':R(34+12*s1(u,1,.4),0,10*s1(u))}
    fore(q,'R',0,31,34,u);fore(q,'L',.42,31,34,u);hind(q,'L',.18,27,28,u);hind(q,'R',.60,27,28,u);pose(f,q,R(5*s1(u,1,.05),0,3*s1(u)),(0,0,-.03+.03*s1(u,1,.2)))
def out(u,t,f):  # pulls itself through the glass, hand over hand
    a=key(t,((0,0),(.35,1),(.8,.2),(1.2,0),(3,0)));b=key(t,((0,0),(.7,0),(1.1,1),(1.6,.2),(2,0),(3,0)));c=key(t,((0,1),(1.6,.8),(2.5,0),(3,0)));h=key(t,((0,0),(1.3,.3),(1.9,1),(2.5,1),(3,.2)));sh=math.sin(t*41)*2*h
    q={'Chest':R(14*c,8*(a-b)),'Hips':R(-22*c),'UpA_R':R(-52*a-6*c),'LoA_R':R(-46*a),'Hnd_R':R(58*a),'UpA_L':R(-52*b-6*c),'LoA_L':R(-40*b),'Hnd_L':R(52*b),'Thi_R':R(36*c),'Shi_R':R(20*c),'Thi_L':R(30*c),'Shi_L':R(24*c),'Neck':R(-26*h,14*(a-b)),'Head':R(-16*h+sh,-24+110*key(t,((0,0),(1.7,0),(2.1,1),(2.6,1),(3,0))),sh*2),'Jaw':R(-8-30*h),'Hair':R(20*c+10*s1(u,3))};pose(f,q,R(6*c),(0,0,-.10*c))
def attack(u,t,f):
    r=key(t,((0,0),(.2,1),(.44,-.1),(.6,0),(1.8,0)));l=key(t,((0,0),(.2,0),(.44,1),(1.8,1)));sh=l*(math.sin(t*49)*2.4+math.sin(t*33)*2)
    q={'Chest':R(10*r-7*l,sh*.3),'Hips':R(-6*r+5*l),'Neck':R(24*r-30*l+sh*.4,-6*l+sh*.4),'Head':R(8*r+30*l+sh,sh-28,sh*2),'Jaw':R(-10-20*r-34*l-5*math.sin(t*26)*l),'Hair':R(24*l+sh*2),'UpA_R':R(-14*r-52*l,-10*l,-8*l),'LoA_R':R(-10*r-34*l),'Hnd_R':R(34*l+sh*2),'UpA_L':R(-14*r-50*l,8*l,10*l),'LoA_L':R(-10*r-34*l),'Hnd_L':R(30*l+sh*2),'Thi_R':R(6*l),'Thi_L':R(6*l)};pose(f,q,R(6*r-9*l),(-.05*r+.05*l,0,.03*l))
for a in (('Idle',5,idle),('Crawl',1.0,crawl),('Run',.62,run),('Out',3,out),('Attack',1.8,attack)):clip(*a)
bpy.ops.wm.save_as_mainfile(filepath='rig.blend');bpy.ops.export_scene.gltf(filepath='/home/claude/tent/src/reflection.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_image_format='AUTO')
