import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;rng=np.random.default_rng(4);S='/home/claude/tent/src/s_'
t=lambda d:np.arange(int(SR*d))/SR
nz=lambda d:rng.standard_normal(int(SR*d))
def f(x,lo=None,hi=None,o=2):
    if lo:x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
def ph(fr):return 2*np.pi*np.cumsum(fr)/SR
def rev(x,d=1.4,m=.35):
    ir=f(nz(d)*np.exp(-t(d)*5/d),200,4500);ir/=np.sqrt((ir**2).sum());w=fftconvolve(x,ir);y=np.zeros(len(w));y[:len(x)]=x;return y+m*w
def loop(x,fd=1.):
    n=int(SR*fd);k=np.linspace(0,1,n);y=x[:-n].copy();y[:n]=y[:n]*np.sqrt(k)+x[-n:]*np.sqrt(1-k);return y
def save(n,x,pk=.8):
    x=x-np.mean(x);x=x/np.max(np.abs(x))*pk;wavfile.write(S+n+'.wav',SR,(x*32767).astype(np.int16));print(n,round(len(x)/SR,2))
env=lambda n,a,d:np.minimum(1,np.arange(n)/SR/a)*np.exp(-np.maximum(0,np.arange(n)/SR-a)/d)
T=t(25);d=sum(np.sin(2*np.pi*q*T+3*np.sin(T*w))*(.6+.4*np.sin(T*w*1.7+i)) for i,(q,w) in enumerate(((41,.13),(43.3,.21),(61.7,.17),(82.9,.11))));d+=.7*f(nz(25),60,240)*(1+.6*np.sin(T*.5));d+=.25*f(nz(25),900,2500)*np.clip(np.sin(T*.33),0,1)**3
save('drone',loop(d,3),.6)
notes=[76,79,83,81,79,76,74,75,76,79,84,83,79,78,74,71];x=np.zeros(int(SR*16));p=0
for i,n in enumerate(notes*2):
    L=2.2;q=440*2**((n-69-(.35 if i%5==3 else 0))/12);u=t(L);y=(np.sin(2*np.pi*q*u)+.4*np.sin(2*np.pi*q*2.76*u)*np.exp(-u*6)+.2*np.sin(2*np.pi*q*5.4*u)*np.exp(-u*14))*np.exp(-u*2.6);a=int(SR*(p+rng.uniform(-.02,.04)));a=max(0,a);y=y[:len(x)-a];x[a:a+len(y)]+=y*(.8 if i%4 else 1);p+=.44 if i%4!=3 else .56
save('musicbox',rev(x,1.8,.5)[:len(x)],.6)
def laugh():
    o=np.zeros(int(SR*3));p=0
    for i in range(9):
        L=.2;u=t(L);q=250-i*13+(i%2)*45;src=np.sign(np.sin(ph(q*(1.25-u*2.2)*np.ones_like(u))))*.4+np.sin(ph(q*(1.25-u*2.2)))+.8*f(nz(L),900);v=sum(f(src,c*.85,c*1.15)*g for c,g in((720,1),(1180,.8),(2500,.5)));v*=env(len(v),.012,.075);a=int(SR*p);o[a:a+len(v)]+=v*(1-.05*i);p+=.19+.012*i
    return rev(o,1.6,.5)
save('laugh',laugh())
def step(lo,hi,L=.3,k=1):u=t(L);return f(nz(L),lo,hi)*env(len(u),.004,.035)+k*np.sin(ph(95*np.exp(-u*18)+38))*env(len(u),.003,.05)
save('step',step(300,2600,k=.5),.5);save('cstep',np.concatenate([step(120,1200,.3,2.2)])+0,.9)
u=t(4.0);br=f(nz(4),500,2600)*(np.clip(np.sin(2*np.pi*u/2),0,1)**1.5*.6+np.clip(-np.sin(2*np.pi*u/2-.5),0,1)**1.5);save('breath',br,.4)
u=t(1);h=np.zeros(len(u))
for a,g in((0.02,1),(.27,.7)):v=u-a;h+=g*(v>0)*np.sin(2*np.pi*52*np.maximum(v,0)+4*np.exp(-np.maximum(v,0)*30))*np.exp(-np.maximum(v,0)*14)
save('heart',h,.9)
u=t(3.2);s=sum(np.sin(ph(q*(1+.09*np.exp(-u*3)+.012*np.sin(u*37+i)))) for i,q in enumerate((311,329,466,494,698,740,987)))*env(len(u),.01,.9)+2*f(nz(3.2),2000)*env(len(u),.004,.12)+3*np.sin(ph(60*np.exp(-u*1.2)+30))*env(len(u),.005,.7);save('sting',rev(s,2),.95)
u=t(2.2);q=520+260*np.sin(u*9)*np.exp(-u)+500*np.clip(u*3,0,1)-250*u;src=np.sin(ph(q)+4*np.sin(ph(q*.503)))+.9*f(nz(2.2),800,6000);s=np.tanh(2.5*src)*env(len(u),.02,.9)+3*np.sin(ph(70*np.exp(-u*2)+30))*env(len(u),.003,.5);save('caught',rev(s,1.5,.4),.98)
u=t(1.1);q=700+500*np.sin(u*5)+90*np.sign(np.sin(u*120));save('squeak',rev(f(np.sign(np.sin(ph(q)))*(.5+.5*np.sign(np.sin(2*np.pi*46*u*(1+.4*u)))),500,5000)*np.sin(np.pi*u/1.1)**.5,.8,.3),.5)
u=t(5);r=np.clip(u/3.5,0,1);q=8+38*r**1.5+ (u<1.8)*4*np.sin(u*14);e=(np.sin(ph(q))>.2)*f(nz(5),60,900)*2+np.sin(ph(q*2))+.6*np.sin(ph(q*4));save('genstart',np.tanh(e)*(.4+.6*r),.85)
u=t(5);q=46+.6*np.sin(2*np.pi*u*.8);e=np.tanh(1.5*((np.sin(ph(q))>.2)*f(nz(5),60,900)+np.sin(ph(q*2))+.6*np.sin(ph(q*4))));save('genloop',loop(e,.8),.6)
u=t(.7);save('pick',sum(np.sin(2*np.pi*q*u)*np.exp(-u*k) for q,k in((1870,9),(2790,13),(4410,20)))+.6*f(nz(.7),3000)*np.exp(-u*60),.5)
u=t(3.4);q=140+60*np.sin(u*2.1)+30*np.sin(u*7.7);save('gate',rev(f(np.sign(np.sin(ph(q)))*(rng.random(len(u))*.6+.5),250,3000)*np.sin(np.pi*u/3.4)**.4+1.6*f(nz(3.4),80,500)*np.exp(-np.abs(u-3.1)*16),1.5,.4),.8)
u=t(.9);q=310+120*np.sin(u*6);save('creak',rev(f(np.sign(np.sin(ph(q)))*(np.sin(ph(q*.11))>0),300,2600)*np.sin(np.pi*u/.9),.6,.25),.45)
u=t(.12);save('click',f(nz(.12),1500)*np.exp(-u*90),.35)
