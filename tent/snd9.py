src8=open('/home/claude/tent/snd8.py').read();exec(src8[:src8.index("save('tape1'")]);rg=np.random.default_rng(28)
def ring(q,L,d,k=1):u=t(L);return k*sum(a*np.sin(tau*q*m*u+i)*np.exp(-u*d*(1+i*.6)) for i,(m,a) in enumerate(((1,1),(2.32,.6),(4.25,.4),(6.63,.25))))
# fingernail on glass, three times
x=np.zeros(int(1.6*SR))
for i,s in enumerate((0,.24,.56)):at(x,ring(1450+40*i,.25,34,.7)+.6*f(nz(.25),1800,7000)[:len(t(.25))]*np.exp(-t(.25)*190),s)
save('glass',rev(x,1.1,.35),.75)
# glass bending and cracking as something comes through
L=3.2;u=t(L);x=.30*np.sin(ph(260+170*u/L+26*np.sin(tau*3.1*u)))*np.sin(np.pi*u/L)*(.5+.5*np.sin(tau*17*u))
for i in range(70):s=L*rg.random()**.6*.92;at(x,ring(rg.uniform(1700,5200),.12,60,rg.uniform(.05,.4)),s)
for i in range(16):at(x,f(nz(.09),900,8000)*np.exp(-t(.09)*70)*rg.uniform(.3,.9),L*rg.random()*.9)
save('crackg',rev(x,1.2,.35),.9)
u=t(.8);x=f(nz(.8),200,3000)*np.exp(-((u-.16)/.12)**2)*.9+f(nz(.8),60,300)*np.exp(-((u-.40)/.05)**2)*1.6;save('cloth',x,.7)
u=t(1.5);j=np.cumsum(180+40*np.sin(tau*2*u))/SR;x=f(np.sign(np.sin(tau*j))*.4+nz(1.5)*.12,250,2100)*np.sin(np.pi*np.minimum(1,u/1.3))**.5*.5;at(x,knock(140,.25),1.2);save('turnm',rev(x,.9,.3),.6)
u=t(3.);x=sum(a*np.sin(tau*q*u)*np.minimum(1,u/.5)*np.exp(-u*.9) for q,a in((330,.5),(495,.4),(660,.3),(990,.2),(1320,.12)));save('beam',rev(x,2.,.5),.6)
# the carousel screams: six throats at once
L=3.0;u=t(L);x=np.zeros(len(u))
for q in(172,205,243,287,331,402):
    e=np.minimum(1,u/.12)*np.exp(-np.maximum(0,u-1.6)*2.2);v=ph(q*(1+.35*np.exp(-u*3)+.05*np.sin(tau*rg.uniform(5,9)*u+rg.random()*6)-.18*u/L));x+=np.tanh(2.6*np.sin(v)+1.1*np.sin(2.01*v)+.7*f(nz(L)[:len(u)],600,3000))*e*rg.uniform(.6,1)
save('wail',rev(f(x,140,5200),1.8,.45),.95)
u=t(.7);n_=nz(.7);x=f(n_,120,900)*np.exp(-((u-.32)/.13)**2)*1.5+f(n_,900,3200)*np.exp(-((u-.32)/.09)**2)*.5;save('whoosh',x,.8)
L=2.4;u=t(L);w=np.cumsum(38*np.exp(-u*1.1)+3)/SR;x=f((np.sin(tau*w)>.8).astype(float)-.1,90,2400)*1.1*np.minimum(1,(L-u)/.3)+.5*np.sin(ph(900*np.exp(-u*.9)+90))*np.exp(-u*1.2)*.5;save('grind',rev(x,1.2,.35),.85)
u=t(1.5);x=ring(210,1.5,5,.8)+ring(97,1.5,4,.9)+f(nz(1.5),200,7000)*np.exp(-u*9)*.9
for i in range(24):at(x,f(nz(.03),2500,9000)*np.exp(-t(.03)*160)*rg.uniform(.2,.8),.1+.9*rg.random())
save('brake',rev(x,1.4,.4),.95)
save('tape3',tape(np.concatenate([say_("You found me.",pitch=44,rate=120),np.zeros(int(.6*SR)),say_("Do not sit down. Whatever they say. Do not sit down.",pitch=46,rate=130)])),.8)
