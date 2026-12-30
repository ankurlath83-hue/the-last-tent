import bpy,numpy as np,math
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];W=me.matrix_world.copy();me.parent=None;me.data.transform(W);me.matrix_world=M()
for o in list(bpy.data.objects):
    if o is not me:bpy.data.objects.remove(o)
me.name='Puppeteer';me.data.materials[0].name='S_pup'
P=np.array([v.co for v in me.data.vertices])
def dep(y,z,near=None,r=.016):  # depth of a limb seen from the front
    s=np.sort(P[(abs(P[:,1]-y)<r)&(abs(P[:,2]-z)<r)][:,0])
    if not len(s):return near or 0
    g=np.split(s,np.where(np.diff(s)>.03)[0]+1);c=[(a[0]+a[-1])/2 for a in g if len(a)>4] or [s.mean()]
    return min(c,key=lambda x:abs(x-(near if near is not None else 0)))
j=lambda y,z,n=None:(float(dep(y,z,n)),y,z)
J={'Root':(None,(0,0,0),(0,0,.1)),'Hips':('Root',(.0,0,.20),(.0,0,.35)),'Waist':('Hips',(.0,0,.35),(.01,0,.43)),'Chest':('Waist',(.01,0,.43),(.01,0,.57)),'Neck':('Chest',(.01,0,.57),(.0,0,.66)),'Head':('Neck',(.0,0,.66),(.02,0,.92)),'Jaw':('Head',(.07,-.02,.755),(.19,-.02,.63))}
def arm(n,sh,el,wr,ha):
    J['UpA_'+n]=('Chest',sh,el);J['LoA_'+n]=('UpA_'+n,el,wr);J['Hnd_'+n]=('LoA_'+n,wr,ha)
arm('A',(.03,-.105,.545),j(-.20,.502,.03),j(-.285,.572,.06),j(-.342,.62,.08));arm('B',(.03,.105,.54),j(.160,.488,.03),j(.245,.56,.06),j(.293,.62,.08))
arm('C',(.03,-.10,.50),j(-.183,.433,.04),j(-.281,.427,.08),j(-.335,.37,.12));arm('D',(.03,.095,.49),j(.128,.433,.04),j(.232,.445,.08),j(.285,.40,.12))
arm('E',(.02,.08,.47),j(.11,.378,.04),j(.171,.335,.08),j(.20,.285,.10));arm('F',(.05,-.085,.48),j(-.165,.42,.08),j(-.08,.412,.14),(.195,-.045,.365))
J['Box']=('Hnd_F',(.195,-.03,.355),(.20,-.03,.25));NT=10
for i in range(NT):
    a_=i*2*math.pi/NT;c_,s_=math.cos(a_),math.sin(a_);J[f'Ta{i}']=('Hips',(.075*c_,.075*s_,.20),(.165*c_,.18*s_,.035));J[f'Tb{i}']=(f'Ta{i}',(.165*c_,.18*s_,.035),(.27*c_,.34*s_,.012))
u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.reshape(-1);n=len(u);E=inv[np.array([e.vertices for e in me.data.edges])];E=E[E[:,0]!=E[:,1]];L=np.linalg.norm(u[E[:,0]]-u[E[:,1]],axis=1)+1e-6
G=coo_matrix((np.r_[L,L],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();G.data=np.minimum(G.data,.05)
def seg(p,a,b):
    a,b=np.array(a),np.array(b);t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1),t
limbs={**{k:['UpA_'+k,'LoA_'+k,'Hnd_'+k] for k in 'ABCDEF'},'X':['Box'],'T':['Hips','Waist','Chest'],'H':['Neck','Head']};LEG={};D=[]
for k,bs in limbs.items():
    s=np.zeros(n,bool)
    if k=='T':s=(np.abs(u[:,1])<.055)&(u[:,2]>.41)&(u[:,2]<.55)|(u[:,2]<.33)&(u[:,0]<.115)
    elif k=='X':s=(u[:,0]>.15)&(u[:,2]>.235)&(u[:,2]<.345)&(np.abs(u[:,1]+.03)<.07)
    elif k=='H':s=(u[:,2]>.66)&((np.abs(u[:,1])<.21))
    else:
        for i,b in enumerate(bs):
            d,t=seg(u,*J[b][1:]);s|=(d<(.032 if k in LEG else .026 if i<2 else .035))&(t>=(.45 if i==0 and k not in LEG else .12 if i==0 else 0))
        s&=(u[:,1]<-.02) if k in 'ACF' else (u[:,1]>.03)
        if k=='F':s&=u[:,0]>.03
        if k in 'AB':s&=~((u[:,2]>.62)&(np.abs(u[:,1])<.22))
    print(k,s.sum(),end=' ');D.append(dijkstra(G,indices=np.where(s)[0],min_only=True))
D=np.array(D);bad=~np.isfinite(D.min(0));lab=D.argmin(0);print('\nloose points',bad.sum())
if bad.any():lab[bad]=lab[~bad][cKDTree(u[~bad]).query(u[bad])[1]]
BALL=np.array((float(np.max(P[(abs(P[:,1]+.018)<.012)&(abs(P[:,2]-.755)<.012)][:,0]))-.03,-.018,.755));print('ball',BALL);names=[b for b in J if b!='Root'];ix={b:i for i,b in enumerate(names)};w=np.zeros((n,len(names)));sm=lambda x:x*x*(3-2*x);cl=lambda x:np.clip(x,0,1)
for li,(k,bs) in enumerate(limbs.items()):
    I=np.where(lab==li)[0];p=u[I];z=p[:,2]
    if k=='X':w[I,ix['Box']]=1
    elif k=='T':
        a=sm(cl((z-.335)/.05));b=sm(cl((z-.405)/.06));w[I,ix['Hips']]=1-a;w[I,ix['Waist']]=a*(1-b);w[I,ix['Chest']]=a*b
        rr=np.hypot(p[:,0]/.27,p[:,1]/.34);tk=sm(cl((.21-z)/.14));tb=sm(cl((rr-.52)/.25))*sm(cl((.09-z)/.05));an=(np.arctan2(p[:,1],p[:,0])%(2*np.pi))/(2*np.pi)*NT;lo=np.floor(an).astype(int)%NT;fr_=an-np.floor(an);low=z<.21
        hh=w[I,ix['Hips']].copy();w[I[low],ix['Hips']]=hh[low]*(1-tk[low])
        for kk,wt in((lo,1-fr_),((lo+1)%NT,fr_)):
            for q in range(NT):
                h_=low&(kk==q);w[I[h_],ix[f'Ta{q}']]+=(tk*wt*(1-tb))[h_];w[I[h_],ix[f'Tb{q}']]+=(tk*wt*tb)[h_]
    elif k=='H':
        a=sm(cl((z-.60)/.06));a=np.where(p[:,0]>.07,1,a);a=np.where(np.abs(p[:,1])>.10,1,a);w[I,ix['Neck']]=1-a
        cz=.775-.0*p[:,1];q_=sm(cl((.728-z)/.03))*sm(cl((p[:,0]-.045)/.04))*sm(cl((.15-np.abs(p[:,1]+.02))/.04))*cl((np.linalg.norm(p-BALL,axis=1)-.034)/.01);w[I,ix['Head']]=a*(1-q_);w[I,ix['Jaw']]=a*q_
    else:
        ds=np.array([seg(p,*J[b][1:])[0] for b in bs]);q=1/np.maximum(ds,.006)**5;q/=q.sum(0)
        for b,r in zip(bs,q):w[I,ix[b]]=r
A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for _ in range(12):w=.4*w+.6*(A@w)
bm=np.linalg.norm(u-BALL,axis=1)<.036;w[bm]=0;w[bm,ix['Head']]=1;w[w<.02]=0;o=np.sort(w,1)[:,-4][:,None];w[w<o]=0;w/=np.maximum(w.sum(1,keepdims=True),1e-9)
nv=len(me.data.vertices)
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
def base(u,c=0,k=1,am=1):
    q={}
    for n_,sg,ph in (('A',1,0),('B',-1,.35),('C',1,.6),('D',-1,.15),('E',-1,.8)):
        q['UpA_'+n_]=R((-12*c if n_ in 'AB' else -26*c)+5*am*s1(u,k,ph),0,(3*c+3*am*s1(u,k,ph+.2))*sg);q['LoA_'+n_]=R(-14*c+8*am*s1(u,k,ph+.3),6*am*s1(u,k,ph)*sg);q['Hnd_'+n_]=R(16*am*s1(u,2*k,ph),10*am*s1(u,k,ph+.1),8*am*s1(u,2*k,ph+.4))
    q['Box']=R(6*s1(u,k,.4),0,5*s1(u,k,.1));return q
def tents(q,u,k,amp,trail=0,lift=0):
    for i in range(NT):
        a_=i*360/NT;c_=math.cos(math.radians(a_));w1=s1(u,k,-i*.31+.1*c_);w2=s1(u,k,-i*.31-.28)
        # swing each tentacle up and down in its own direction, and sideways
        ax_=V((-math.sin(math.radians(a_)),math.cos(math.radians(a_)),0));up=max(0,w1)*amp+lift
        q[f'Ta{i}']=ax((0,0,1),5*w2*amp/8+trail*math.sin(math.radians(a_))*-1)@Q(ax_,math.radians(-up*.55));q[f'Tb{i}']=ax((0,0,1),13*w2*amp/8)@Q(ax_,math.radians(-up*.9+max(0,w2)*amp*.8))
    return q
def idle(u,t,f):
    b=s1(u,2);q=tents(base(u,0,1,1.3),u,1,7);q.update({'Waist':R(2*b,5*s1(u),2*s1(u,1,.2)),'Chest':R(2+2*b,-3*s1(u),0),'Neck':R(0,6*s1(u,1,.1)),'Head':R(2*b,7*s1(u,1,.2),9*s1(u,1,.35)),'Jaw':R(3+4*b)});pose(f,q,(0,.008*s1(u),.004*b))
def alarm(u,t,f):
    r=key(t,((0,0),(.18,1),(.95,1),(1.3,.25)));sh=r*math.sin(t*52)*2.6;q=tents(base(u,.3*r,3,1),u,3,9,0,10*r);q.update({'Waist':R(-9*r),'Chest':R(-10*r+sh*.4),'Neck':R(-4*r,sh),'Head':R(-13*r+sh,sh,7*r),'Jaw':R(4+24*r)})
    for n_,sg in (('A',1),('B',-1),('C',1),('D',-1),('E',-1)):q['UpA_'+n_]=R((-20 if n_ in 'AB' else -34)*r,0,26*r*sg);q['LoA_'+n_]=R(-24*r+sh,0,12*r*sg);q['Hnd_'+n_]=R(-14*r+sh*2)
    pose(f,q,(-.02*r,0,.035*r))
def glide(u,t,f):
    q=tents(base(u,.9,1,1),u,2,13,10);q.update({'Hips':R(5,0,2*s1(u)),'Waist':R(9,4*s1(u),0),'Chest':R(10+2*s1(u,2),-6*s1(u),0),'Neck':R(-6),'Head':R(-13+3*s1(u,2,.2),5*s1(u),8*s1(u,1,.3)),'Jaw':R(9+7*s1(u,2))});pose(f,q,(.0,.010*s1(u),.008*s1(u,2)))
def feel(u,t,f):
    y=key(u,((0,0),(.2,34),(.45,30),(.65,-36),(.88,-30),(1,0)));q=tents(base(u,.75,2,1.8),u,2,11);q.update({'Waist':R(12,y*.35),'Chest':R(14,y*.35),'Neck':R(-4,y*.2),'Head':R(-8+3*s1(u,4),y*.25,13*s1(u,1,.1)),'Jaw':R(6+4*s1(u,4))});pose(f,q,(0,0,-.012))
def attack(u,t,f):
    r=key(t,((0,0),(.26,1),(.5,-.1),(.7,0),(1.8,0)));l=key(t,((0,0),(.26,0),(.5,1),(1.8,1)));sh=l*(math.sin(t*49)*2+math.sin(t*33)*1.8);q=tents(base(u,.2,3,1),u,3,10,0,14*r+8*l)
    q.update({'Waist':R(-10*r+6*l),'Chest':R(-12*r+8*l+sh*.3),'Neck':R(-6*r+3*l),'Head':R(-12*r-12*l+sh,sh,5*l+sh*.6),'Jaw':R(6+20*r+22*l+4*math.sin(t*24)*l)})
    for n_,sg in (('A',1),('B',-1),('C',1),('D',-1),('E',-1)):q['UpA_'+n_]=R((-24*r-52*l) if n_ in 'AB' else (-36*r-70*l),20*l*sg,(26*r-4*l)*sg);q['LoA_'+n_]=R(-20*r-16*l+sh,24*l*sg);q['Hnd_'+n_]=R(-14*r+18*l+sh*2,14*l*sg)
    pose(f,q,(-.02*r+.03*l,0,.03*r))
for a in (('Idle',4,idle),('Alarm',1.3,alarm),('Glide',1.6,glide),('Feel',3,feel),('Attack',1.8,attack)):clip(*a)
bpy.ops.wm.save_as_mainfile(filepath='rig.blend');bpy.ops.export_scene.gltf(filepath='/home/claude/tent/src/clown_puppeteer.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_image_format='AUTO')
