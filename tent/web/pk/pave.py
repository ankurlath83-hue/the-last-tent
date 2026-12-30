import numpy as np
from scipy import ndimage as nd
from PIL import Image
N=1024;r=np.random.default_rng(8);g=lambda s:(lambda x:(x-x.mean())/x.std())(nd.gaussian_filter(r.standard_normal((N,N)),s,mode='wrap'))
fine,med,big=g(.8),g(5),g(60)
P=r.random((34,2))*N;yy,xx=np.mgrid[:N,:N];wx=xx+9*g(14)+4*g(4);wy=yy+9*g(14)+4*g(4);D=[]
for px,py in P:
    dx=np.abs(wx-px)%N;dx=np.minimum(dx,N-dx);dy=np.abs(wy-py)%N;dy=np.minimum(dy,N-dy);D.append(np.hypot(dx,dy))
D=np.sort(np.array(D),0);cr=np.exp(-((D[1]-D[0])/2.6)**2)*(big+g(40)>-.2)
pud=1/(1+np.exp(-(g(75)+.25*g(20)-1.0)*9))
st=nd.gaussian_filter((r.random((N,N))>.985).astype(float),1.0,mode='wrap')*5
h=.35*fine+.5*med*.4+st*1.2-3.2*cr+.5*big*.3;h=h*(1-pud*.92)-pud*1.0
v=.225+.018*fine+.022*med+.05*st+.03*big;v=v*(1-.6*cr)*(1-.5*pud);leaf=nd.gaussian_filter((r.random((N,N))>.99985).astype(float),2.6,mode='wrap');leaf=np.clip(leaf*46-.4,0,1)
c=np.stack([v*1.02,v,v*.97],-1);c=c*(1-leaf[...,None])+leaf[...,None]*np.array([.23,.13,.05])
gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);n=np.stack([-gx*.55,gy*.55,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
ro=np.clip(.86+.05*fine-.1*st,0,1)*(1-pud)+pud*.10
S=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
s=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.clip(x,0,1)**(1/2.4)-.055)
S(c).save('pk/pave_c.png');S(n*.5+.5).save('pk/pave_n.png');S(np.stack([ro]*3,-1)).save('pk/pave_r.png')
for k,q in(('c',86),('n',88),('r',82)):Image.open(f'pk/pave_{k}.png').save(f'a/t/pave_{k}.webp',quality=q)
o=Image.new('RGB',(1536,512));[o.paste(Image.open(f'pk/pave_{k}.png').resize((512,512)),(512*i,0)) for i,k in enumerate('cnr')];o.save('pk/pv.jpg')
