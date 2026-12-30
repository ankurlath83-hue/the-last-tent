import bpy,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];me.data.transform(me.matrix_world)
P=np.array([v.co for v in me.data.vertices]);u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.reshape(-1);E=inv[np.array([e.vertices for e in me.data.edges])]
S=np.array([(-.33,.05,.075),(-.27,.10,.10),(-.2,.125,.12),(-.1,.13,.125),(0,.10,.125),(.1,.03,.125),(.17,-.05,.13),(.215,-.09,.19),(.21,-.095,.28),(.18,-.085,.37),(.12,-.05,.47),(.06,-.03,.56),(.02,-.03,.65)])
R=np.array([.04,.062,.078,.085,.09,.095,.10,.10,.092,.088,.088,.098,.11])
# refine the spine: cross-section centres measured from the model
d=np.full(len(u),9.);rr=np.zeros(len(u))
for a,b,ra,rb in zip(S,S[1:],R,R[1:]):
    t=np.clip((u-a)@(b-a)/((b-a)@(b-a)),0,1);q=np.linalg.norm(u-(a+t[:,None]*(b-a)),axis=1)-(ra+t*(rb-ra));d=np.minimum(d,q)
out=(d>0)&(u[:,2]<.62);k=out[E].all(1);n,l=connected_components(coo_matrix((np.ones(k.sum()),E[k].T),shape=(len(u),)*2),directed=False)
for c in np.argsort(-np.bincount(l[out],minlength=n))[:34]:
    p=u[(l==c)&out]
    if len(p)<60:break
    dd=d[(l==c)&out];print(c,len(p),'lo',p.min(0).round(2),'hi',p.max(0).round(2),'tip',p[dd.argmax()].round(3),'root',p[dd<.012].mean(0).round(3),'far',dd.max().round(3))
np.savez('part.npz',u=u,l=l,out=out,d=d)
