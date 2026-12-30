exec(open('/home/claude/tent/sndlib.py').read());rg=np.random.default_rng(12)
def ting(q,L,k):u=t(L);return k*sum(a*np.sin(tau*q*m_*u)*np.exp(-u*d) for m_,a,d in((1,1,14),(1.83,.6,22),(2.71,.5,30),(4.1,.3,44)))
x=np.zeros(int(1.4*SR));at(x,1.5*f(nz(.25),900,11000)*np.exp(-t(.25)*26),0)
for i in range(38):at(x,ting(rg.uniform(1900,6200),.3,rg.uniform(.1,.5)),.01+rg.exponential(.16))
save('smash',rev(x,1.5,.45),.95)
x=np.zeros(int(.5*SR))
for i in range(16):at(x,ting(rg.uniform(2400,7000),.12,rg.uniform(.1,.45))+.4*f(nz(.12),1500,9000)*np.exp(-t(.12)*60),rg.uniform(0,.22))
save('crunch',rev(x,.6,.2),.8)
u=t(.55);x=f(nz(.55),250,2600)*np.minimum(1,u/.03)*np.exp(-u*9)
for i in range(9):q=rg.uniform(350,1100);v=t(.1);at(x,.5*np.sin(ph(q*(1+v*6)))*np.exp(-v*34),rg.uniform(.02,.3))
save('splash',rev(x,.9,.3),.7)
# the crawler feels for you with clicks
x=np.zeros(int(1.5*SR));s=0;g_=.15
while s<1.1:v=t(.05);at(x,np.sin(ph(1900*np.exp(-v*30)+500))*np.exp(-v*120)+.4*f(nz(.05),2000,7000)*np.exp(-v*160),s);s+=g_;g_=max(.028,g_*.86)
save('listen',rev(x,1.5,.6),.85)
L=5.;x=np.zeros(int(L*SR))
for i in range(70):q=rg.uniform(170,560);d=rg.uniform(.05,.16);v=t(d);at(x,rg.uniform(.15,.7)*np.sin(ph(q*(1+v*5)))*np.sin(np.pi*v/d),rg.uniform(0,L-.2))
x+=.12*np.sin(tau*50*t(L))+.08*np.sin(tau*100*t(L));save('tank',loop(x,.5),.5)
L=4.;u=t(L);x=.7*f(np.sign(np.sin(tau*47*u)),40,420)+.5*f(nz(L),60,500)+.25*np.sin(tau*188*u)*(1+.4*np.sin(tau*3*u))
for i in range(8):at(x,.5*knock(260,.12),i*.5+.05)
save('motor',loop(x,.5),.8)
u=t(3.);x=sum(k*np.sin(tau*q*u)*np.exp(-u*d) for q,k,d in((988,1,1.6),(1976,.4,2.6),(2964,.2,4)));at(x,sum(k*np.sin(tau*q*t(2.3))*np.exp(-t(2.3)*d) for q,k,d in((784,1,1.6),(1568,.4,2.6))),.55);save('ding',rev(x,1.4,.35),.7)
L=2.;u=t(L);x=f(np.sign(np.sin(ph(np.where(u%1<.5,392,311)))),200,1800)*(.5+.5*np.minimum(1,((u%.5)/.02)));save('alarm',loop(rev(x,1.,.4)[:int(L*SR)],.05),.5)
u=t(1.6);x=f(nz(1.6),1800,9500)*np.minimum(1,u/.04)*np.exp(-u*2.2);save('hiss',rev(x,.9,.3),.5)
# a slow, kind waltz on an accordion: my own tune
B=.52;mel=[(67,2),(71,1),(74,2),(71,1),(72,2),(69,1),(71,3),(67,2),(69,1),(71,2),(74,1),(72,1),(71,1),(69,1),(67,3),(64,2),(67,1),(69,2),(67,1),(66,2),(69,1),(74,3),(72,2),(71,1),(69,2),(66,1),(67,3),(67,3)]
ch=[(55,(59,62)),(55,(59,62)),(57,(60,64)),(55,(59,62)),(52,(59,64)),(55,(59,62)),(50,(57,60)),(55,(59,62)),(52,(59,64)),(57,(60,64)),(50,(57,60)),(50,(57,60)),(57,(60,64)),(50,(57,60)),(55,(59,62)),(55,(59,62))]
m=lambda n:440*2**((n-69)/12);T_=48*B;x=np.zeros(int((T_+1)*SR))
def reed(n,L,k):
    u=t(L);o=0
    for dt_ in(-1.,1.6):p=ph(m(n)*(1+dt_*.0022)*np.ones(len(u)));o=o+sum(np.sin(p*h)/h**.9*(1 if h%2 else .55) for h in range(1,9))
    return k*o*np.minimum(1,u/.05)*np.minimum(1,(L-u)/.09)*(.86+.14*np.sin(np.pi*u/L))
s=0;print(sum(d for _,d in mel))
for n,d in mel:at(x,reed(n,d*B*.97,.30),s);s+=d*B
for i,(n,c) in enumerate(ch):
    at(x,reed(n-12,B*.8,.26),i*3*B);[at(x,reed(q,B*.42,.10),(i*3+j)*B) for j in(1,2) for q in c]
x=x[:int(T_*SR)];x=f(x,120,3400);x=x+.35*rev(x,1.6,.5)[:len(x)];x[-1500:]*=np.linspace(1,0,1500);save('accordion',x,.7)
