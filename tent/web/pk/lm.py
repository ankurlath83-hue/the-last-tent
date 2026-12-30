import numpy as np
from PIL import Image
from scipy import ndimage as nd
for w,out in(('base','light'),('on','light2')):
    a=np.load(f'pk/lm_{w}.npy').astype(np.float32);m=(a[...,3]>0).astype(np.float32);K=dict(base=1.0,on=1.6)[w];c=np.minimum(a[...,:3],K*2)
    med=np.stack([nd.median_filter(c[...,i],3) for i in range(3)],-1);c=np.where((c.sum(-1)>med.sum(-1)*2.2+.02)[...,None],med,c)
    def g(s):
        q=nd.gaussian_filter(m,s)+1e-6;return np.stack([nd.gaussian_filter(c[...,i]*m,s) for i in range(3)],-1)/q[...,None]
    f=g(.8);big=g(2.2);f=np.where((m>0)[...,None],f*.65+big*.35,g(3.));e=np.clip(f/K,0,1);print(w,'covered',m.mean(),'clipped',(f>K).mean());s=np.where(e<=.0031308,e*12.92,1.055*e**(1/2.4)-.055)
    im=Image.fromarray((np.flipud(s)*255+np.random.default_rng(1).random(s.shape)*.9).clip(0,255).astype('uint8'));im.save(f'a/park/{out}.webp',quality=88)
