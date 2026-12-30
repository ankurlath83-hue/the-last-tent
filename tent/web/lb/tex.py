import numpy as np
from scipy import ndimage as nd
from PIL import Image
N=1024;r=np.random.default_rng(21);g=lambda s:(lambda x:(x-x.mean())/x.std())(nd.gaussian_filter(r.standard_normal((N,N)),s,mode='wrap'))
S=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
def out(n,c,h,ro,k=.6):
    gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);m=np.stack([-gx*k,gy*k,np.ones_like(h)],-1);m/=np.linalg.norm(m,axis=-1,keepdims=True)
    for a,s,q in((c,'c',86),(m*.5+.5,'n',88),(np.stack([ro]*3,-1),'r',82)):S(a).save(f'../a/t/{n}_{s}.webp',quality=q);S(a).save(f'{n}_{s}.png')
yy,xx=np.mgrid[:N,:N]
# wall tiles, 10 x 10
T=N/10;fx,fy=(xx%T)/T,(yy%T)/T;ix,iy=(xx//T).astype(int),(yy//T).astype(int);e=np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy));gr=np.clip(1-(e-.012)/.016,0,1);bev=np.clip((e-.02)/.05,0,1)
j=r.random((10,10));tone=j[iy,ix];miss=(r.random((10,10))>.955)[iy,ix]&(e>.03)
drip=nd.gaussian_filter(r.standard_normal((N,N)),(60,3),mode='wrap');drip=np.clip(drip/drip.std()-.6,0,2)*np.clip(g(70)*.6+.5,0,1);grime=np.clip(g(45)*.5+.35*g(12)+.1,0,1.4)
crk=np.zeros((N,N))
for _ in range(9):
    x,y,a=r.random()*N,r.random()*N,r.random()*6.28
    for i in range(int(r.integers(60,190))):
        a+=r.normal(0,.22);x=(x+np.cos(a)*1.5)%N;y=(y+np.sin(a)*1.5)%N;crk[int(y),int(x)]=1
crk=np.clip(nd.gaussian_filter(crk,.8,mode='wrap')*3.2,0,1)
v=.50+.05*(tone-.5)+.012*g(1.2);c=np.stack([v*.95,v*1.02,v*.97],-1);c*=(1-.62*gr)[...,None];mud=np.array([.17,.12,.06]);w=np.clip(.42*grime+.5*drip*.6,0,.86)[...,None];c=c*(1-w)+mud*w;c*=(1-.75*crk)[...,None];c=np.where(miss[...,None],np.stack([.20+.03*g(3)]*3,-1)*np.array([1,.94,.86]),c)
h=2.2*bev-2.6*crk-1.8*miss+.05*g(1.5)+.3*(tone-.5)*bev;ro=np.clip(.20+.55*gr+.45*w[...,0]+.5*crk+.6*miss+.05*tone,0,1);out('tile',c,h,ro,.55)
# wet concrete, slabs
f,m,b=g(.8),g(6),g(70);sl=np.minimum(np.minimum(xx%512,512-xx%512),np.minimum(yy%512,512-yy%512));jn=np.exp(-(sl/2.2)**2);pud=1/(1+np.exp(-(g(62)+.3*g(16)-.55)*8));st=np.clip(g(30)*.5,0,1)
v=.27+.016*f+.03*m+.035*b;v=v*(1-.6*jn)*(1-.45*pud);c=np.stack([v*1.0,v*1.01,v*.96],-1);c=c*(1-.35*st[...,None])+np.array([.16,.10,.05])*.35*st[...,None]
cr2=np.roll(crk,300,1);c*=(1-.7*cr2)[...,None];h=(.3*f+.35*m-2.5*jn-2.2*cr2)*(1-pud*.93)-pud*.6;ro=np.clip(.80+.06*f+.1*st,0,1)*(1-pud)+pud*.07;out('conc',c,h,ro,.5)
o=Image.new('RGB',(1536,1024))
for i,n in enumerate(('tile','conc')):[o.paste(Image.open(f'{n}_{k}.png').resize((512,512)),(512*q,512*i)) for q,k in enumerate('cnr')]
o.save('pv.jpg')
