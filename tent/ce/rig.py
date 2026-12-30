import bpy,numpy as np,math
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];W=me.matrix_world.copy();me.parent=None;me.data.transform(W);me.matrix_world=M()
for o in list(bpy.data.objects):
    if o is not me:bpy.data.objects.remove(o)
me.name='Centipede';me.data.materials[0].name='S_centi'
import bmesh
P=np.array([v.co for v in me.data.vertices]);T0=np.array((-.15,.06,0.));ar=None
Z=np.load('part.npz');S=np.array([(-.33,.05,.075),(-.27,.10,.10),(-.2,.125,.12),(-.1,.13,.125),(0,.10,.125),(.1,.03,.125),(.17,-.05,.13),(.215,-.09,.19),(.21,-.095,.28),(.18,-.085,.37),(.12,-.05,.47),(.06,-.03,.56),(.02,-.03,.65)])
def copy(name):
    o=me.copy();o.data=me.data.copy();o.name=name;o.data.name=name;bpy.context.scene.collection.objects.link(o);return o
def cutp(o,co,no,keep_above):  # slice with a plane
    b=bmesh.new();b.from_mesh(o.data);bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=co,plane_no=no,clear_inner=keep_above,clear_outer=not keep_above);b.to_mesh(o.data);b.free()
d0=(S[3]-S[4]);d0/=np.linalg.norm(d0);C0=S[4]+(S[3]-S[4])*.10;C1=S[2]
inv0=np.unique(np.round(P,5),axis=0,return_inverse=True)[1].reshape(-1);lab0=np.where(Z['out'][inv0],Z['l'][inv0],-1);D0=Z['d'][inv0]
LEGC=[43140,42010,40331,39113,37697,41439,29446,30056,15164,8872]
def onlylabel(o,keep=None,drop=None,m=-.012):
    b=bmesh.new();b.from_mesh(o.data);b.verts.ensure_lookup_table();kill=[]
    if keep is not None:
        q=np.array([v.co for v in b.verts]);c=cKDTree(P[lab0==keep]);near=c.query(q)[0]<.02;kill=[v for v,a,e,l in zip(b.verts,near,D0,lab0) if not(l==keep or (a and e>m))]
    else:kill=[v for v,l,e in zip(b.verts,lab0,D0) if (l>=0 and e>.010 and v.co.x<.02 and v.co.z<.115) or v.co.z>.26]
    bmesh.ops.delete(b,geom=kill,context='VERTS');b.to_mesh(o.data);b.free()
# ---- one tail segment, its legs, and the tail tip
seg_=copy('Segment');onlylabel(seg_,drop=1);tip_=copy('TailTip');onlylabel(tip_,drop=1)
A_,B_=np.array((-.035,.113,.125)),np.array((-.195,.126,.12));ax_=(A_-B_);LEN=float(np.linalg.norm(ax_));ax_/=LEN
cutp(seg_,A_+ax_*.018,ax_,False);cutp(seg_,B_-ax_*.018,ax_,True);cutp(tip_,B_-ax_*.0+ax_*.018,ax_,False)
yaw=math.atan2(ax_[1],ax_[0]);mid=(A_+B_)/2
def norm(o,c):o.data.transform(M.Rotation(-yaw,4,'Z')@M.Translation(-V((c[0],c[1],0))))
norm(seg_,mid);norm(tip_,B_)
lg=copy('leg');onlylabel(lg,keep=8872);q=np.array([v.co for v in lg.data.vertices]);print('leg',len(q),q.min(0).round(3),q.max(0).round(3));rt=q[q[:,2]>.105].mean(0) if (q[:,2]>.105).any() else q[q[:,2].argmax()]
tp=q[q[:,2].argmin()];a_=math.atan2(tp[1]-rt[1],tp[0]-rt[0]);lg.data.transform(M.Rotation(math.pi/2-a_,4,'Z')@M.Translation(-V(rt)));lg.data.transform(M.Diagonal((1.35,2.1,1.0,1)))
q=np.array([v.co for v in lg.data.vertices]);print('leg size',q.min(0).round(3),q.max(0).round(3));ROOTZ=float(-q[:,2].min())
legs=[]
for n_,x_,sy in (('LA_l',.045,1),('LA_r',.045,-1),('LB_l',-.04,1),('LB_r',-.04,-1)):
    o=lg.copy();o.data=lg.data.copy();bpy.context.scene.collection.objects.link(o);o.data.transform(M.Translation((x_,sy*.062,ROOTZ))@M.Diagonal((1,sy,1,1)))
    if sy<0:o.data.flip_normals()
    g=o.vertex_groups.new(name=n_);g.add(list(range(len(o.data.vertices))),1.,'REPLACE');legs.append((n_,o,(x_,sy*.062,ROOTZ),(x_,sy*.18,.0)))
bpy.data.objects.remove(lg);g=seg_.vertex_groups.new(name='Body');g.add(list(range(len(seg_.data.vertices))),1.,'REPLACE')
print('segment length',LEN,'verts',len(seg_.data.vertices),'tip',len(tip_.data.vertices),np.array([v.co for v in tip_.data.vertices]).min(0).round(3),'attach front',(C0+T0).round(4),'A',(A_+T0).round(4),'yaw',math.degrees(yaw))
# ---- the front: cut its tail off
b=bmesh.new();b.from_mesh(me.data);b.free();cutp(me,A_-ax_*.012,ax_,True)
P=np.array([v.co for v in me.data.vertices])
def dep(y,z,near=None,r=.016):  # depth of a limb seen from the front
    s=np.sort(P[(abs(P[:,1]-y)<r)&(abs(P[:,2]-z)<r)][:,0])
    if not len(s):return near or 0
    g=np.split(s,np.where(np.diff(s)>.03)[0]+1);c=[(a[0]+a[-1])/2 for a in g if len(a)>4] or [s.mean()]
    return min(c,key=lambda x:abs(x-(near if near is not None else 0)))
j=lambda y,z,n=None:(float(dep(y,z,n)),y,z)

J={'Root':(None,(.15,-.06,0),(.15,-.06,.1)),'TB':('Root',(.13,-.0,.125),(0,.10,.125)),'Hips':('Root',(.19,-.06,.13),(.215,-.09,.20)),'S1':('Hips',(.215,-.09,.20),(.20,-.092,.32)),'S2':('S1',(.20,-.092,.32),(.135,-.055,.45)),'Chest':('S2',(.135,-.055,.45),(.05,-.03,.62)),'Neck':('Chest',(.05,-.03,.62),(.06,-.025,.73)),'Head':('Neck',(.07,-.025,.74),(.12,-.02,.92)),'Jaw':('Head',(.13,-.02,.735),(.21,-.02,.665)),'PinL':('Head',(.18,.085,.80),(.26,.10,.70)),'PinR':('Head',(.18,-.125,.80),(.26,-.14,.70))}
def arm(n,sh,el,wr,ha):J['UpA_'+n]=('Chest',sh,el);J['LoA_'+n]=('UpA_'+n,el,wr);J['Hnd_'+n]=('LoA_'+n,wr,ha)
arm('A',(.07,-.115,.60),j(-.205,.55,.09),j(-.255,.63,.14),j(-.275,.69,.18));arm('B',(.07,.095,.60),j(.20,.55,.09),j(.235,.655,.14),j(.26,.70,.18))
arm('C',(.08,-.115,.52),j(-.195,.485,.12),j(-.25,.525,.2),j(-.29,.45,.3));arm('D',(.08,.085,.53),j(.145,.46,.12),j(.21,.515,.2),j(.275,.44,.3))
uz=Z['u'];LEG={};LN=[]
for i_,c in enumerate(LEGC):
    p=uz[(Z['l']==c)&Z['out']];dd=Z['d'][(Z['l']==c)&Z['out']]
    if p[:,0].mean()<.0:continue
    J[f'Leg{i_}']=('S1' if p[:,2].mean()>.2 else 'Hips' if p[:,0].mean()>.17 else 'TB',tuple(p[dd<.012].mean(0)),tuple(p[dd.argmax()]));LN.append((f'Leg{i_}',c))
for b_,v in J.items():print(b_,[tuple(round(float(x),3) for x in y) for y in v[1:]])
u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.reshape(-1);n=len(u);E=inv[np.array([e.vertices for e in me.data.edges])];E=E[E[:,0]!=E[:,1]];L=np.linalg.norm(u[E[:,0]]-u[E[:,1]],axis=1)+1e-6
G=coo_matrix((np.r_[L,L],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();G.data=np.minimum(G.data,.05)
def seg(p,a,b):
    a,b=np.array(a),np.array(b);t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1),t
sm=lambda x:x*x*(3-2*x);cl=lambda x:np.clip(x,0,1);kd=cKDTree(uz);near=kd.query(u)[1];ul=np.where(Z['out'][near],Z['l'][near],-1);ud=Z['d'][near]
plane=u[:,2]-(.745-.607*u[:,0]);isH=plane>.018
limbs={**{k:['UpA_'+k,'LoA_'+k,'Hnd_'+k] for k in 'ABCD'},'T':[],'H':[]};D=[]
for k,bs in limbs.items():
    s=np.zeros(n,bool)
    if k=='T':
        s=(ud<-.004)&(u[:,2]<.62)|(plane<.012)&(u[:,2]>.60)&(np.abs(u[:,1]+.02)<.17)&(ud<.09)&~((np.abs(u[:,1]+.02)>.14)&(u[:,2]<.62))|(u[:,0]>.17)&(u[:,2]>.38)&(u[:,2]<.50)&(np.abs(u[:,1]+.075)<.07)|(u[:,1]>.04)&(u[:,1]<.105)&(u[:,2]>.38)&(u[:,2]<.445)
    elif k=='H':s=isH&(np.abs(u[:,1]+.02)<.10)
    else:
        for i,b in enumerate(bs):
            d,t=seg(u,*J[b][1:]);s|=(d<(.024 if i<2 else .035))&(t>=(.5 if i==0 else .05 if i==2 else 0))
        s&=(u[:,1]<-.13) if k in 'AC' else (u[:,1]>.10)
    print(k,s.sum(),end=' ');D.append(dijkstra(G,indices=np.where(s)[0],min_only=True))
D=np.array(D);bad=~np.isfinite(D.min(0));lab=D.argmin(0);print('\nloose points',bad.sum());lk=list(limbs)
if bad.any():lab[bad]=lab[~bad][cKDTree(u[~bad]).query(u[bad])[1]]
arms_=np.isin(lab,[lk.index(k) for k in 'ABCD']);lab[~arms_&isH]=lk.index('H');lab[~arms_&~isH]=lk.index('T')
BALL=np.array((float(np.max(P[(abs(P[:,1]+.02)<.012)&(abs(P[:,2]-.805)<.012)][:,0]))-.024,-.02,.805));print('ball',BALL)
names=[b for b in J if b!='Root'];ix={b:i for i,b in enumerate(names)};w=np.zeros((n,len(names)))
# body: how far along the spine
sp=['TB','Hips','S1','S2','Chest','Neck'];SPL=[S[4],S[5],S[6],S[7],S[8],S[9],S[10],S[11],S[12],np.array((.05,-.025,.74))];cum=[0]
for a,b in zip(SPL,SPL[1:]):cum.append(cum[-1]+np.linalg.norm(b-a))
bd=np.full(n,9.);bs_=np.zeros(n)
for a,b,c0,c1 in zip(SPL,SPL[1:],cum,cum[1:]):
    d,t=seg(u,a,b);q=d<bd;bd[q]=d[q];bs_[q]=(c0+t*(c1-c0))[q]
def at(p):
    best=9
    for a,b,c0,c1 in zip(SPL,SPL[1:],cum,cum[1:]):
        d,t=seg(np.array([p]),a,b)
        if d[0]<best:best=d[0];r=c0+t[0]*(c1-c0)
    return r
cuts=[at(np.array(J[b][1])) for b in sp[1:]];print('cuts',np.round(cuts,3))
st=[sm(cl((bs_-c+.045)/.09)) for c in cuts];body=np.zeros((n,len(sp)));rem=np.ones(n)
for i in range(len(sp)-1):body[:,i]=rem*(1-st[i]);rem=rem*st[i]
body[:,-1]=rem
for li,(k,bs) in enumerate(limbs.items()):
    I=np.where(lab==li)[0];p=u[I]
    if k=='T':
        for i,b in enumerate(sp):w[I,ix[b]]=body[I,i]
    elif k=='H':
        a=sm(cl((plane[I]-.018)/.045));a=np.where(p[:,0]>.13,1,a);y=p[:,1]+.02;f=cl((np.linalg.norm(p-BALL,axis=1)-.03)/.01)
        jw=sm(cl((.722-p[:,2])/.035))*sm(cl((p[:,0]-.10)/.05))*sm(cl((.085-np.abs(y))/.03))*f
        pn=sm(cl((np.abs(y)-.078)/.025))*sm(cl((p[:,0]-.165)/.03))*sm(cl((.835-p[:,2])/.03))
        w[I,ix['Neck']]=1-a;w[I,ix['Jaw']]=a*jw*(1-pn);w[I,ix['PinL']]=a*pn*(y>0);w[I,ix['PinR']]=a*pn*(y<0);w[I,ix['Head']]=a*(1-pn)*(1-jw)
    else:
        ds=np.array([seg(p,*J[b][1:])[0] for b in bs]);q=1/np.maximum(ds,.006)**5;q/=q.sum(0)
        for b,r in zip(bs,q):w[I,ix[b]]=r
for b,c in LN:
    I=np.where((ul==c)&(cKDTree(uz[(Z['l']==c)&Z['out']]).query(u)[0]<.004))[0];a=sm(cl(ud[I]/.022));w[I]*=(1-a)[:,None];w[I,ix[b]]+=a
A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for _ in range(8):w=.4*w+.6*(A@w)
bm=np.linalg.norm(u-BALL,axis=1)<.031;w[bm]=0;w[bm,ix['Head']]=1;w[w<.02]=0;o=np.sort(w,1)[:,-4][:,None];w[w<o]=0;w/=np.maximum(w.sum(1,keepdims=True),1e-9)
LEG={}
# move so the coils it stands on are at the origin
me.data.transform(M.Translation(V(T0)));J={k:(p,tuple(np.array(a)+T0),tuple(np.array(b)+T0)) for k,(p,a,b) in J.items()}
ad=bpy.data.armatures.new('Rig');ar=bpy.data.objects.new('Rig',ad);bpy.context.scene.collection.objects.link(ar);bpy.context.view_layer.objects.active=ar;bpy.ops.object.mode_set(mode='EDIT')
for k,(p,h,t) in J.items():
    e=ad.edit_bones.new(k);e.head=h;e.tail=t;e.roll=0
    if p:e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT');full=w[inv]
for k in names:
    g=me.vertex_groups.new(name=k);c=full[:,ix[k]]
    for i in np.where(c>0)[0]:g.add([int(i)],float(c[i]),'REPLACE')
me.parent=ar;mo=me.modifiers.new('Rig','ARMATURE');mo.object=ar
# ================= movements =================
FPS=30;ax=lambda a,d:Q(a,math.radians(d));R=lambda p=0,y=0,r=0:ax((0,0,1),y)@ax((0,1,0),p)@ax((1,0,0),r)
rest={b.name:b.matrix_local.to_quaternion() for b in ad.bones};hd={k:V(v[1]) for k,v in J.items()};last={}
for b in ar.pose.bones:b.rotation_mode='QUATERNION'
def fr(d,nn):
    d=d.normalized();nn=(nn-d*nn.dot(d)).normalized();return M((d,nn,d.cross(nn))).transposed()
def turn(d0,n0,d1,n1):return (fr(d1,n1)@fr(d0,n0).transposed()).to_quaternion()
def pose(f,q,drop=(0,0,0),tips=None,root=None,lift=0):
    w_={'Root':Q()}
    for k,(p,_,_) in J.items():
        if p:w_[k]=w_[p]@q.get(k,Q())
    for k,(a,b,c,d) in LEG.items():
        a,b,c,d=map(V,(a,b,c,d));h0=hd['Hips'];o_=a-h0;o_.rotate(w_['Hips']);a1=o_+h0+V(drop);tx,ty,tz=(tips or {}).get(k,(0,0,0));t=d+V((tx,ty,tz));c1=t+(c-d)
        l1,l2=(b-a).length,(c-b).length;v=c1-a1;l=min(max(v.length,abs(l1-l2)+.01),(l1+l2)*.997);dr=v.normalized();c1=a1+dr*l;up=V((0,0,1));up=(up-dr*up.dot(dr)).normalized();ca=(l1*l1+l*l-l2*l2)/(2*l1*l);sa=math.sqrt(max(0,1-ca*ca));b1=a1+dr*(l1*ca)+up*(l1*sa)
        nr=(b-a).cross(c-b);n1=(b1-a1).cross(c1-b1)
        w_['L1_'+k]=turn(b-a,nr,b1-a1,n1);w_['L2_'+k]=turn(c-b,nr,c1-b1,n1);w_['L3_'+k]=turn(d-c,V((0,1,0)),t-c1,V((0,1,0)))
    for b in ar.pose.bones:
        k=b.name;p=J[k][0];rq=rest[k];loc=(w_[p].inverted()@w_[k]) if p else (root or Q());x=rq.inverted()@loc@rq
        if k in last and last[k].dot(x)<0:x.negate()
        last[k]=x.copy();b.rotation_quaternion=x;b.keyframe_insert('rotation_quaternion',frame=f)
        if k=='Hips':b.location=rq.inverted()@V(drop);b.keyframe_insert('location',frame=f)
        if k=='Root':b.location=rq.inverted()@V((0,0,lift));b.keyframe_insert('location',frame=f)
def clip(name,T,fn):
    last.clear();act=bpy.data.actions.new(name);ar.animation_data_create();ar.animation_data.action=act;N=round(T*FPS)
    for i in range(N+1):fn(i/N,i/FPS,i+1)
    act.use_fake_user=True;tr=ar.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,1,act);tr.mute=True;ar.animation_data.action=None;print('clip',name,N)
s1=lambda t,k=1,p=0:math.sin(2*math.pi*(t*k+p));ss=lambda x:0 if x<0 else 1 if x>1 else x*x*(3-2*x);mix=lambda a,b,k:a+(b-a)*k
def key(t,ks):
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b:return x+(y-x)*ss((t-a)/(b-a))
    return ks[-1][1]

def base(u,k=1,am=1,up=0,fw=0,yw=0):
    q={}
    for n_,sg,ph in (('A',1,0),('B',-1,.5),('C',1,.5),('D',-1,0)):
        q['UpA_'+n_]=R(-fw*.4+14*am*s1(u,k,ph),(yw+16*am*s1(u,k,ph+.1))*sg,(up+4*am*s1(u,k,ph+.2))*sg);q['LoA_'+n_]=R(-fw*.2+14*am*s1(u,k,ph+.2),(yw*.45+8*am*s1(u,k,ph))*sg);q['Hnd_'+n_]=R(20*am*s1(u,k,ph+.35),0,8*am*s1(u,k,ph+.4))
    return q
def legs_(q,u,k,amp):
    for i,(b,c) in enumerate(LN):
        a,t=V(J[b][1]),V(J[b][2]);sd=1 if t.y>a.y else -1;ph=i*.27+(0 if sd>0 else .5);q[b]=R(-amp*.5*max(0,s1(u,k,ph+.25)),amp*s1(u,k,ph)*sd,-amp*.7*max(0,s1(u,k,ph+.25))*-sd)
    return q
def roar(u,t,f):
    r=key(t,((0,0),(.22,1),(1.15,1),(1.5,.35)));sh=r*math.sin(t*55)*2.4;q=legs_(base(u,3,.5,26*r,18*r,-14*r),u,5,16);q.update({'S1':R(-5*r),'S2':R(-8*r,0,3*r),'Chest':R(-7*r+sh*.4),'Neck':R(6*r,sh),'Head':R(6*r+sh,sh,9*r*s1(u,1.5)),'Jaw':R(20*r+5*math.sin(t*30)*r),'PinL':R(0,26*r+sh*2),'PinR':R(0,-26*r-sh*2)});pose(f,q,(0,0,.01*r))
def run(u,t,f):
    a=s1(u);q=legs_(base(u,1,1.5,8,30,42),u,1,34);q.update({'TB':R(0,-3*s1(u,1,-.25)),'Hips':R(6,5*a,3*a),'S1':R(13,-8*s1(u,1,.1),6*s1(u,1,.1)),'S2':R(15+3*s1(u,2),9*s1(u,1,.25),-7*s1(u,1,.2)),'Chest':R(13,-9*s1(u,1,.35),6*s1(u,1,.35)),'Neck':R(-10,5*a),'Head':R(-24+4*s1(u,2,.2),4*s1(u,1,.4),7*s1(u,1,.55)),'Jaw':R(12+9*s1(u,2)),'PinL':R(0,14+15*s1(u,2,.1)),'PinR':R(0,-14-15*s1(u,2,.1))});pose(f,q,(0,.018*a,.006*s1(u,2)))
def attack(u,t,f):
    r=key(t,((0,0),(.24,1),(.46,-.05),(.7,0),(1.8,0)));l=key(t,((0,0),(.24,0),(.46,1),(1.8,1)));sh=l*(math.sin(t*49)*2+math.sin(t*33)*1.6);q=legs_(base(u,4,.5,24*r,20*r+24*l,-16*r+46*l),u,6,16)
    q.update({'S1':R(-7*r+5*l),'S2':R(-9*r+7*l),'Chest':R(-8*r+6*l+sh*.3),'Neck':R(4*r-2*l),'Head':R(4*r-8*l+sh,sh,5*l+sh*.6),'Jaw':R(8+16*r+16*l+5*math.sin(t*24)*l),'PinL':R(0,28*r+(10+22*math.sin(t*19))*l),'PinR':R(0,-28*r-(10+22*math.sin(t*19))*l)});pose(f,q,(-.02*r+.03*l,0,.01*r))
for a in (('Roar',1.5,roar),('Run',.55,run),('Attack',1.8,attack)):clip(*a)
import os
def export(path,objs,anim=True):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_animations=anim,export_animation_mode='NLA_TRACKS',export_image_format='JPEG',export_image_quality=92,export_yup=True,export_def_bones=False,export_optimize_animation_size=False);print('out',path,os.path.getsize(path)//1024,'KB')
export('/home/claude/tent/src/clown_centipede.glb',[ar,me])
# ---- tail segment with walking legs: same skin, so no pictures inside
pl=bpy.data.materials.new('S_cseg')
FR,FM=ar,me;ad=bpy.data.armatures.new('SegRig');sr=bpy.data.objects.new('SegRig',ad);bpy.context.scene.collection.objects.link(sr);bpy.context.view_layer.objects.active=sr;bpy.ops.object.mode_set(mode='EDIT')
e=ad.edit_bones.new('Root');e.head=(0,0,0);e.tail=(0,0,.05);b=ad.edit_bones.new('Body');b.head=(0,0,.10);b.tail=(.05,0,.10);b.parent=e
for n_,o,h,t in legs:l_=ad.edit_bones.new(n_);l_.head=h;l_.tail=t;l_.parent=b
bpy.ops.object.mode_set(mode='OBJECT');bpy.ops.object.select_all(action='DESELECT')
for o in [seg_]+[l[1] for l in legs]:o.select_set(True)
bpy.context.view_layer.objects.active=seg_;bpy.ops.object.join();mo=seg_.modifiers.new('Rig','ARMATURE');mo.object=sr;seg_.parent=sr
for o in (seg_,tip_):o.data.materials.clear();o.data.materials.append(pl)
rs={b.name:b.matrix_local.to_quaternion() for b in ad.bones};act=bpy.data.actions.new('Walk');sr.animation_data_create();sr.animation_data.action=act;N=16
for b in sr.pose.bones:b.rotation_mode='QUATERNION'
for i in range(N+1):
    u_=i/N
    for n_,ph in (('LA_l',0),('LA_r',.5),('LB_l',.35),('LB_r',.85)):
        sd=1 if n_[-1]=='l' else -1;lift=max(0,s1(u_,1,ph+.25));x=R(0,-30*s1(u_,1,ph)*sd,20*lift*sd);b=sr.pose.bones[n_];b.rotation_quaternion=rs[n_].inverted()@x@rs[n_];b.keyframe_insert('rotation_quaternion',frame=i+1)
    b=sr.pose.bones['Body'];b.rotation_quaternion=rs['Body'].inverted()@R(0,0,3*s1(u_))@rs['Body'];b.keyframe_insert('rotation_quaternion',frame=i+1)
tr=sr.animation_data.nla_tracks.new();tr.name='Walk';tr.strips.new('Walk',1,act);tr.mute=True;sr.animation_data.action=None
print('segment tris',sum(len(p.vertices)-2 for p in seg_.data.polygons));export('/home/claude/tent/src/clown_cseg.glb',[sr,seg_]);export('/home/claude/tent/src/ctail.glb',[tip_],False)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/tent/ce/rig.blend')
