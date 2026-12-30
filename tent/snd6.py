src=open('/home/claude/tent/snd.py').read();exec(src[:src.index("T=t(25)")])
import numpy as np
R_=np.random.default_rng(4);tau=2*np.pi
E=lambda u,a,b:np.minimum(1,u/a)*np.exp(-np.maximum(0,u-a)/b)
def at(x,y,s):
    i=int(s*SR);n=min(len(y),len(x)-i)
    if n>0:x[i:i+n]+=y[:n]
# wooden feet and joints: two quick scrapes and a knock
def knock(fr,L=.16):u=t(L);return sum(k*np.sin(tau*q*fr*u)*np.exp(-u*d) for q,k,d in((1,1,38),(2.42,.6,60),(3.9,.35,85)))+.5*f(nz(L),800,4200)*np.exp(-u*110)
def scrape(L):
    u=t(L);j=np.cumsum(np.maximum(0,R_.normal(1,.7,len(u))))*(150/SR);return f((np.sin(tau*j)>.93).astype(float),300,3600)*np.sin(np.pi*u/L)**.7
x=np.zeros(int(.95*SR));at(x,1.6*scrape(.34),0);at(x,knock(240),.30);at(x,1.3*scrape(.22),.42);at(x,.9*knock(205),.62);save('wood',rev(x,.8,.3),.7)
# a bicycle horn that is far too big
u=t(1.25);en=np.where(u<.34,1,0)*np.minimum(1,u/.02)+np.where((u>.46)&(u<1.12),1,0)*np.minimum(1,np.maximum(0,u-.46)/.02);en=f(en,None,60)
fr=np.where(u<.4,196,146*(1-.10*np.maximum(0,u-.8)));p=ph(fr*(1+.012*np.sin(tau*23*u)));x=np.sign(np.sin(p))*.5+np.sin(p*1.006)*.6+.5*np.sin(p*.5);x=f(np.tanh(2.6*x),160,2600)+.25*f(nz(1.25),900,3200);save('horn',rev(x*en,1.6,.45),.9)
# iron wheel on a rail
L=4.;u=t(L);x=f(nz(L),30,190)*1.5+.5*f(nz(L),300,900)*(.5+.5*np.sin(tau*2.5*u))**3
for k in range(int(L*7.5)):at(x,.35*knock(330+40*(k%3),.12),k/7.5)
q=1450+130*np.sin(tau*2.5*u);x+=.10*np.sin(ph(q))*(.5+.5*np.sin(tau*2.5*u+1))**6;save('wheel',loop(x,.5),.8)
# fairground organ, a little out of tune: my own tune in 3/4
B=.36;mel=[(69,2),(72,1),(76,2),(75,1),(74,1),(72,1),(71,1),(72,3),(69,2),(72,1),(77,2),(76,1),(74,1),(76,1),(74,1),(71,3),(68,2),(71,1),(74,2),(72,1),(71,1),(69,1),(68,1),(69,3),(76,1),(75,1),(76,1),(72,1),(71,1),(72,1),(68,2),(71,1),(69,3)]
ba=[45,45,40,45,45,41,50,40,40,40,52,45,45,45,40,45];ch={45:(57,60,64),40:(56,59,64),41:(57,60,65),50:(57,62,65),52:(56,62,64)}
T_=48*B;x=np.zeros(int((T_+1)*SR));m=lambda n:440*2**((n-69)/12)
def pipe(n,L,k):u=t(L);w=1+.004*np.sin(tau*5.3*u+n)+.007*np.sin(n*2.3);p=ph(m(n)*w);return k*(np.sin(p)+.45*np.sin(2*p+.3)+.28*np.sin(3*p)+.12*np.sin(5*p)+.04*f(nz(L),1500,5000))*np.minimum(1,u/.018)*np.minimum(1,(L-u)/.05)
s=0
for n,d in mel:at(x,pipe(n,d*B*.92,.5),s);at(x,pipe(n+12,d*B*.92,.16),s);s+=d*B
for i,n in enumerate(ba):
    at(x,pipe(n,B*.8,.55),i*3*B)
    for j in(1,2):[at(x,pipe(c,B*.45,.14),(i*3+j)*B) for c in ch[n]]
print('melody beats',sum(d for _,d in mel));x=x[:int(T_*SR)];x=f(x,140,4200);x[-900:]*=np.linspace(1,0,900);x[:300]*=np.linspace(0,1,300);save('organ',x,.7)
# lights fail
u=t(.7);x=f(np.sign(np.sin(tau*100*u))*(R_.random(len(u))<.9),90,3800)*(np.repeat(R_.random(35)>.35,len(u)//35+1)[:len(u)])*np.exp(-u*2.5);save('buzz',x,.4)
# bubble bursts
u=t(1.);x=np.sin(ph(500+2600*np.exp(-u*24)))*np.exp(-u*18)+.8*f(nz(1.),1500,9000)*np.exp(-u*30)+.35*sum(np.sin(tau*q*u)*np.exp(-u*7)*(u>d) for q,d in((1320,.05),(1760,.1),(2217,.16),(2637,.22)));save('pop',rev(x,1.2,.4),.8)
# the big switch
u=t(1.8);x=1.3*np.sin(ph(80*np.exp(-u*9)+40))*np.exp(-u*9)+f(nz(1.8),200,5000)*np.exp(-u*60);at(x,.8*knock(150,.3),.09);x+=.35*np.minimum(1,u/.5)*np.exp(-np.maximum(0,u-.9)*4)*f(np.sign(np.sin(ph(50+50*np.minimum(1,u/.7)))),80,1500);save('switch',rev(x,1.,.3),.9)
# ghost train: whistle, then wheels
L=7.;u=t(L);w=sum(np.sin(ph(q*(1-.03*np.exp(-u*3)))) for q in(311,370,466))*np.minimum(1,u/.12)*np.where(u<1.7,1,np.exp(-(u-1.7)*4))*(1+.2*f(nz(L),200,2000));x=.4*w;sp=0;k=.9
while sp<6.6:at(x,1.1*f(nz(.22),60,900)*np.exp(-t(.22)*18)+.5*knock(120,.22),sp+.3);sp+=k;k=max(.22,k*.87)
save('train',rev(x,1.8,.4),.85)
