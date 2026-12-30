src=open('/home/claude/tent/snd.py').read();exec(src[:src.index("T=t(25)")])
u=t(3.0);v=np.minimum(1,u/.18)*np.exp(-np.maximum(0,u-1.5)*2.2);o=np.zeros(len(u))
for k,m0 in enumerate((1,1.335,.5,.749)):q=m0*(92+46*np.clip(u*2.5,0,1)-24*u)*(1+.05*np.sin(u*(27+k*4)));o+=np.sign(np.sin(ph(q)))*.6+np.sin(ph(q*2.02)+3*np.sin(ph(q*.5)))
s=np.tanh(1.5*(o*(.7+.3*np.sin(u*74))+1.2*f(nz(3.0),300,3800)*(.5+.5*np.sin(u*61))));s=f(s,55,3600)+.35*np.sin(ph(46-6*u))*v;save('centiroar',rev(s*v,3.0,.55),1.)
L=.5;u=t(L);x=np.zeros(len(u));R=np.random.default_rng(4)
for k in range(13):
    a=int((k/13+R.uniform(0,.02))*L*len(u)/L);n=min(len(u)-a,1500);w=np.arange(n)/48000
    x[a:a+n]+=(np.sin(2*np.pi*R.uniform(900,2300)*w)*np.exp(-w*190)+.8*R.normal(size=n)*np.exp(-w*420)+.7*np.sin(2*np.pi*R.uniform(120,190)*w)*np.exp(-w*70))*R.uniform(.5,1)
save('clatter',x,.8)
T_=12.;u=t(T_);b=60/152;x=np.zeros(len(u));N=int(round(T_/b))
b=T_/N
for k in range(N*2):
    a=int(k*b/2*48000);n=min(len(u)-a,int(.45*48000));w=np.arange(n)/48000;g=1. if k%2==0 else .42 if k%8 in(3,6,7) else 0
    if g:x[a:a+n]+=g*np.sin(2*np.pi*(46*w+22*(1-np.exp(-w*28))/28*2))*np.exp(-w*8)*1.2+g*.22*R.normal(size=n)*np.exp(-w*60)
    if k%4==2:x[a:a+n]+=.28*R.normal(size=n)*np.exp(-w*24)
d=2*np.pi*u;x+=.16*np.sign(np.sin(d*55))*(.6+.4*np.sin(d/T_*8))+.13*np.sin(d*(110*1.0595)+2*np.sin(d*6/1))+.10*np.sin(d*233+3*np.sin(d*5))*(.5+.5*np.sin(d/T_*4))
save('chase',f(np.tanh(x),32,5200),.8)
