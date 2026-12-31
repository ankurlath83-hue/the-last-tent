src9=open('/home/claude/tent/snd9.py').read();exec(src9[:src9.index("# fingernail")]);rg=np.random.default_rng(31)
import subprocess,wave
from scipy.signal import resample_poly,stft,istft
def ld(n):
    d=np.frombuffer(wave.open(f'/home/claude/work/priya/{n}.wav').readframes(10**9),'<i2').astype(float)/32768
    from math import gcd;g=gcd(44100,SR);return resample_poly(d,SR//g,44100//g)
A,B_,C=ld('Priya'),ld('Priya_2'),ld('Priya_3');cut=lambda x,a,b:fade_(x[int(a*SR):int(b*SR)])
def fade_(x,a=.02,b=.06):x=x.copy();n=int(a*SR);x[:n]*=np.linspace(0,1,n);n=int(b*SR);x[-n:]*=np.linspace(1,0,n);x=f(x,90,9000);return x/(np.sqrt(np.mean(x**2))*6+1e-9)
long_=[cut(A,1.05,2.55),cut(A,3.62,4.8),cut(A,5.68,7.25)];short=[cut(B_,.58,1.0),cut(B_,1.5,1.98),cut(B_,2.38,2.8),cut(B_,3.22,3.7)];croak=[cut(C,.2,2.15),cut(C,2.85,4.3)]
def speed(x,k,warp=0,wr=1.):   # tape: lower and slower together, throat gets bigger too
    n=int(len(x)/k);u=np.arange(n)/SR;p=np.cumsum(k*(1+warp*np.sin(tau*wr*u+rg.random()*6)+warp*.5*np.sin(tau*wr*2.7*u)));return np.interp(p,np.arange(len(x)),x,right=0)
def stretch(x,k,N=2048):       # longer, same pitch
    _,_,Z=stft(x,SR,nperseg=N,noverlap=N*3//4);m=np.arange(0,Z.shape[1]-1.01,1/k);ph_=np.angle(Z[:,0]);out=[];w=2*np.pi*(N//4)*np.arange(Z.shape[0])/N
    for t_ in m:
        i=int(t_);a=t_-i;out.append(((1-a)*abs(Z[:,i])+a*abs(Z[:,i+1]))*np.exp(1j*ph_));d=np.angle(Z[:,i+1])-np.angle(Z[:,i])-w;ph_=ph_+w+d-2*np.pi*np.round(d/2/np.pi)
    return istft(np.array(out).T,SR,nperseg=N,noverlap=N*3//4)[1]
def whisper(x):                # throw the voice away, keep the mouth
    _,_,Z=stft(x,SR,nperseg=512,noverlap=384);r=np.exp(2j*np.pi*rg.random(Z.shape));return f(istft(Z*r,SR,nperseg=512,noverlap=384)[1],500,9500)
def mixn(*a):
    n=max(len(x) for x in a);o=np.zeros(n)
    for x in a:o[:len(x)]+=x
    return o
def growl(x,q=31):u=np.arange(len(x))/SR;return x*(.45+.55*(np.sin(tau*(q+7*np.sin(tau*1.7*u))*u)>-.1))
pad=lambda x,a,b=0:np.r_[np.zeros(int(a*SR)),x,np.zeros(int(b*SR))]
swell=lambda x,L:rev(x[::-1],L,.95)[::-1]    # an echo that arrives before the voice
# far away, down a long corridor
for i,(x,k,s) in enumerate(((long_[0],.80,1.25),(long_[1],.74,1.5),(long_[2],.86,1.3))):
    y=stretch(speed(x,k,.012,.9),s);y=mixn(y,.5*pad(speed(y,.985),.05));save(f'pr_far{i+1}',rev(f(np.tanh(1.3*y),130,2600),3.6,.62),.8)
# close behind you
for i,(a,b) in enumerate(((0,1),(2,3))):
    y=mixn(speed(short[a],.72,.02,3),pad(speed(short[b],.62,.02,3),.62));y=mixn(y,.7*growl(speed(y,.5))[:len(y)],.45*whisper(y));save(f'pr_near{i+1}',rev(np.tanh(1.9*y),.7,.18),.9)
# breathed into the ear
for i,x in enumerate((croak[1],long_[1])):
    w=whisper(stretch(x,1.25));w=mixn(w,.6*pad(whisper(speed(x,.9)),.17),.12*speed(x,.6));save(f'pr_whis{i+1}',mixn(.5*swell(w,1.2)[-len(w):],rev(w*1.4,.5,.12)),.75)
# the hunt: it has seen you
for i,x in enumerate(croak):
    y=mixn(speed(x,.60,.03,5),.8*growl(speed(x,.44,.03,4),27),.5*growl(speed(x,.90),44));y=np.tanh(3.2*y);y+=.35*f(nz(len(y)/SR+.1)[:len(y)],200,2400)*np.minimum(1,abs(y)*2);save(f'pr_hunt{i+1}',rev(f(y,55,6500),1.3,.3),.97)
# a child that is not a child
y=mixn(speed(long_[0],1.42,.01,4),.55*pad(speed(long_[0],1.36,.02,3),.11),.35*pad(speed(long_[2],.71),.2));save('pr_child',rev(f(y,220,8000),2.6,.5),.75)
# everybody, all at once
pool=long_+short+croak;y=np.zeros(int(5.2*SR))
for i in range(34):
    k=rg.choice([.5,.62,.74,.86,1,1.2,1.45]);x=speed(pool[rg.integers(len(pool))],k,.02,2);x=whisper(x) if rg.random()<.35 else x;s=4.0*(i/34)**.62;at(y,x*(.16+.5*i/34),s)
y=y[:int(4.6*SR)];y[-int(.04*SR):]*=np.linspace(1,0,int(.04*SR));save('pr_many',np.r_[np.tanh(1.5*y),np.zeros(int(.5*SR))],.95)
