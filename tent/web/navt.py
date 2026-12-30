import bpy,json,numpy as np
from scipy import ndimage as nd
src=open('world.py').read();a=src.index("# ---- join and bake");s=src[:a].replace("Image.fromarray","#").replace("np.save('nav.npy',grid)","np.save('nav_t.npy',grid)").replace("(hi>.2)&(lo<1.65)","(hi>1.35)&(lo<1.6)").replace("(p[:,2]>.2)&(p[:,2]<1.65)","(p[:,2]>1.35)&(p[:,2]<1.6)");exec(s);np.save('nav_t.npy',grid)
g=np.load('nav.npy');t=np.load('nav_t.npy')
d=nd.distance_transform_edt(~g)*.1-nd.distance_transform_edt(g)*.1;open('a/walk.bin','wb').write(np.clip(d/.02+50,0,255).astype('uint8').tobytes());open('a/sight.bin','wb').write(np.packbits(t.ravel()).tobytes());print(g.mean(),t.mean(),d.max(),g.shape)
I=dict(L);del I['tris'],I['place'],I['walls'],I['doors'];json.dump(I,open('a/level.json','w'))
