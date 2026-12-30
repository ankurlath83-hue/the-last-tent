import numpy as np
from PIL import Image
from scipy import ndimage as nd
a=np.load('lm2048.npy').astype(np.float32);m=(a[...,3]>0).astype(np.float32);print('covered',m.mean());c=np.minimum(a[...,:3],6)
med=np.stack([nd.median_filter(c[...,i],5) for i in range(3)],-1);c=np.where((c.sum(-1)>med.sum(-1)*2.5+.03)[...,None],med,c)
def g(s):
    w=nd.gaussian_filter(m,s)+1e-6;return np.stack([nd.gaussian_filter(c[...,i]*m,s) for i in range(3)],-1)/w[...,None]
f=g(1.1);big=g(3.0);f=np.where((m>0)[...,None],f*.6+big*.4,g(4.))
f[int(2048*0):int(2048*.131),int(2048*.186):int(2048*.316)]*=np.array([2.6,2.7,2.8]);K=1.6;e=np.clip(f/K,0,1);print('clipped',(f>K).mean());s=np.where(e<=.0031308,e*12.92,1.055*e**(1/2.4)-.055)
im=Image.fromarray((np.flipud(s)*255+np.random.default_rng(1).random(s.shape)*.9).clip(0,255).astype('uint8'));im.save('lm.png');im.save('a/light.webp',quality=88);im.resize((1000,1000)).save('v.jpg')
