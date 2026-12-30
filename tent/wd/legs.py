import bpy,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from scipy.cluster.hierarchy import fcluster,linkage
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];P=np.array([me.matrix_world@v.co for v in me.data.vertices])
u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.reshape(-1);n=len(u);E=inv[np.array([e.vertices for e in me.data.edges])];E=E[E[:,0]!=E[:,1]];L=np.linalg.norm(u[E[:,0]]-u[E[:,1]],axis=1)+1e-6
G=coo_matrix((np.r_[L,L],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();c,l=connected_components(G);print('parts',c,sorted(np.bincount(l))[::-1][:8])
low=np.where(u[:,2]<.06)[0];k=fcluster(linkage(u[low],'single'),.02,'distance')
pel=np.argmin(np.linalg.norm(u-np.array([-.04,0,.33]),axis=1));dp=dijkstra(G,indices=pel)
for j in range(1,k.max()+1):
    q=low[k==j]
    if len(q)<8:continue
    tip=q[np.argmin(u[q,2])];d=dijkstra(G,indices=tip,limit=.75);print('tip',u[tip].round(3),'n',len(q),'to pelvis',round(float(dp[tip]),2),end=' | ')
    for r in(.12,.22,.30,.36,.42,.50,.58):
        s=(abs(d-r)<.012)
        if s.any():print(r,u[s].mean(0).round(2),int(s.sum()),end=' ; ')
    print()
