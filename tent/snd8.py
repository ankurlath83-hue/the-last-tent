import ctypes,os,espeakng_loader
exec(open('/home/claude/tent/sndlib.py').read());rg=np.random.default_rng(27)
from scipy.signal import resample_poly
lib=ctypes.CDLL(espeakng_loader.get_library_path());sr=lib.espeak_Initialize(1,500,os.path.dirname(espeakng_loader.get_data_path()).encode(),0) or 22050
CB=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.POINTER(ctypes.c_short),ctypes.c_int,ctypes.c_void_p);out=[]
cb=CB(lambda w,n,e:(out.append(np.ctypeslib.as_array(w,shape=(n,)).copy()) if n>0 and w else None,0)[1]);lib.espeak_SetSynthCallback(cb)
def say_(tx,voice=b'en-gb',rate=135,pitch=38,rng_=30):
    out.clear();lib.espeak_SetVoiceByName(voice);[lib.espeak_SetParameter(k,v,0) for k,v in((1,rate),(3,pitch),(4,rng_),(2,100))];b=tx.encode();lib.espeak_Synth(b,len(b)+1,0,1,0,1,None,None);lib.espeak_Synchronize();y=np.concatenate(out).astype(float)/32768;return resample_poly(y,SR,sr)
def tape(y,wow=.006,gap=.35):
    n=len(y);u=np.arange(n)/SR;pos=np.cumsum(1+wow*np.sin(tau*.9*u)+wow*.6*np.sin(tau*5.3*u+1));pos=pos*(n-1)/pos[-1];y=np.interp(pos,np.arange(n),y);y=f(np.tanh(3.2*y/np.max(abs(y))),380,2900);y*=1-gap*np.clip(f(nz(n/SR)[:n],None,3)*90,0,1)
    x=np.zeros(n+int(1.2*SR));x[int(.5*SR):int(.5*SR)+n]=y;h=f(nz(len(x)/SR+.01)[:len(x)],900,6000)*.045+f(nz(len(x)/SR+.01)[:len(x)],40,120)*.05;x+=h;at(x,knock(420,.1)*.5,.02);at(x,knock(360,.1)*.5,len(x)/SR-.2);return x
save('tape1',tape(say_("It's me. If you found this phone, I am still inside. They kept everyone.",pitch=46)) if 0 else tape(np.concatenate([say_("It's me. I am still inside. They kept everyone.",pitch=46,rate=140),np.zeros(int(.5*SR)),say_("Please. Don't let them finish the show.",pitch=48,rate=120)])),.8)
save('tape2',tape(np.concatenate([say_("The balloon man hunts with his eyes. Put out your light, and stay low.",pitch=30,rate=128),np.zeros(int(.5*SR)),say_("The one in the roof hates the light. If you hear her bells, look up.",pitch=30,rate=122)]),.009),.8)
y=say_("Ladies and gentlemen. Our last guest has arrived.",pitch=8,rate=95,rng_=45);u=np.arange(len(y))/SR;lo=np.interp(np.arange(0,len(y),.74),np.arange(len(y)),y);m_=max(len(lo),len(y));z=np.zeros(m_);z[:len(lo)]+=lo;z=np.tanh(2*z/np.max(abs(z)));save('ringmaster',rev(f(z,70,3800),2.6,.7),.9)
def wh(tx,s):
    y=say_(tx,pitch=60,rate=110);n=len(y);e=f(abs(y),None,30);return f(nz(n/SR+.01)[:n],1200,7000)*np.clip(e,0,1)*6
x=np.zeros(int(3.2*SR));at(x,wh("behind you",0),0);at(x,.8*wh("we saved you a seat",1),1.1);save('whisper',rev(x,1.2,.4),.6)
# weather
L=8.;x=f(nz(L),500,9000)*.5+f(nz(L),90,500)*.35;x*=1+.18*np.sin(tau*t(L)/L*2)
for i in range(260):d=rg.uniform(.004,.02);at(x,rg.uniform(.2,.9)*f(nz(d+.01),1500,8000)*np.exp(-t(d+.01)*260),rg.uniform(0,L-.1))
save('rain',loop(x,1.),.55)
L=7.;u=t(L);x=f(nz(L),22,170)*(np.exp(-u*.7)*(1+.8*np.sin(tau*1.1*u)*np.exp(-u*.5)))*2.4;at(x,f(nz(1.),200,4200)*np.exp(-t(1.)*9)*.8,.02);at(x,1.2*f(nz(3.),30,240)*np.exp(-t(3.)*1.6),.9);save('thunder',rev(x,2.8,.5),.95)
u=t(.42);x=f(nz(.42),90,1100)*np.exp(-u*16)*np.minimum(1,u/.02);at(x,.55*np.sin(ph(210+500*t(.12)/.12))*np.exp(-t(.12)*22),.16);save('squelch',x,.55)
# her bells
def bell(q,k):u=t(1.6);return k*sum(a*np.sin(tau*q*m_*u)*np.exp(-u*d) for m_,a,d in((1,1,3),(2.01,.6,5),(2.74,.5,7),(5.2,.3,12)))
x=np.zeros(int(2.6*SR))
for s_,q,k in((0,1180,.9),(.09,1395,.6),(.31,1180,.5),(.42,1560,.35),(.8,1395,.25)):at(x,bell(q,k),s_)
save('bells',rev(x,1.8,.45),.6)
u=t(.9);x=f(nz(.9),200,9000)*np.exp(-u*30)*1.4+.8*np.sin(ph(130*np.exp(-u*14)+45))*np.exp(-u*12)+.35*f(nz(.9),300,1800)*np.exp(-u*6)*(rg.random(len(u))>.5);save('burst',rev(x,1.,.35),.95)
# an audience that claps as one
x=np.zeros(int(9.6*SR));s=.2;g_=.95
while s<8.6:
    for i in range(46):at(x,rg.uniform(.2,.6)*f(nz(.07),700,rg.uniform(2200,5200))*np.exp(-t(.07)*70),s+abs(rg.normal(0,.016)))
    s+=g_;g_=max(.34,g_*.93)
save('clap',rev(x,1.8,.6),.8)
u=t(1.1);x=np.sin(ph(np.where(u<.12,60,0)+1))*0+f(nz(1.1),60,600)*np.exp(-u*7)*.6
for i in range(5):at(x,.6*knock(170+20*i,.2),.05+.13*i)
save('winch',rev(x,.9,.3),.8)
