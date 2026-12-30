import bpy,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0]
P=np.array([me.matrix_world@v.co for v in me.data.vertices])
q=np.round(P,5);u,inv=np.unique(q,axis=0,return_inverse=True);E=inv.reshape(-1)[np.array([e.vertices for e in me.data.edges])]
n,l=connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(u),)*2));c=np.bincount(l);print('merged',len(u),'parts',n,sorted(c)[::-1][:12])
J=dict(Ru_sh=(-.085,.655),Ru_el=(-.185,.580),Ru_wr=(-.200,.705),Ru_ha=(-.205,.75),Lu_sh=(.088,.657),Lu_el=(.195,.590),Lu_wr=(.205,.700),Lu_ha=(.213,.75),Rl_sh=(-.09,.60),Rl_el=(-.170,.523),Rl_wr=(-.085,.450),Rl_ha=(-.06,.40),Ll_sh=(.098,.60),Ll_el=(.165,.515),Ll_wr=(.235,.462),Ll_ha=(.255,.41),neck=(0,.72),head=(0,.80),jaw=(0,.70),chest=(0,.62),waist=(0,.52),R_hip=(-.055,.48),R_kn=(-.08,.33),R_an=(-.075,.12),L_hip=(.055,.48),L_kn=(.08,.33),L_an=(.075,.12),R_hock=(-.07,.2),R_toe=(-.1,.02))
for k,(y,z) in J.items():
    s=P[(abs(P[:,1]-y)<.018)&(abs(P[:,2]-z)<.014)];x=np.sort(s[:,0])
    if not len(x):print(k,'none');continue
    g=np.split(x,np.where(np.diff(x)>.022)[0]+1);print(k,(y,z),[(round(a[0],3),round(a[-1],3),len(a)) for a in g if len(a)>3])
np.save('P.npy',P)
