src9=open('/home/claude/tent/snd9.py').read();exec(src9[:src9.index("# fingernail")]);rg=np.random.default_rng(29)
x=np.zeros(int(.5*SR))
for s in(0,.11):at(x,ring(2600,.3,40,.5)+f(nz(.3),2500,9000)[:len(t(.3))]*np.exp(-t(.3)*60)*.8,s)
save('snip',x,.75)
u=t(2.2);x=np.sin(ph(74*(1-.25*u/2.2)))*np.exp(-u*2.4)+.7*np.sin(ph(148*(1-.25*u/2.2)))*np.exp(-u*3.4)+.4*np.sin(tau*223*u)*np.exp(-u*5);x+=f(nz(2.2),200,3000)[:len(u)]*np.exp(-u*18);save('ropecut',rev(np.tanh(1.8*x),1.5,.4),.9)
x=np.zeros(int(1.0*SR))
for i in range(11):at(x,.6*knock(900+30*i,.05)+.3*f(nz(.05),2000,8000)[:len(t(.05))]*np.exp(-t(.05)*120),.03+.078*i)
save('windup',x,.6)
def murmur(L):
    x=np.zeros(int(L*SR));
    for i in range(7):
        q=95*1.23**rg.integers(0,5);u=t(L);v=np.tanh(2*np.sin(ph(q*(1+.03*np.sin(tau*rg.uniform(.1,.4)*u+i)))));x[:len(v)]+=f(v,260+90*i,900+130*i)[:len(x)]*np.clip(np.sin(tau*rg.uniform(.09,.23)*u+rg.random()*6),0,1)**1.5
    return x
save('murmur',loop(rev(murmur(9),2.2,.6)[:int(9*SR)],1.),.5)
def jug(tx):
    y=say_(tx,pitch=62,rate=126,rng_=70);n=len(y);u=np.arange(n)/SR;y=y*(1+.35*np.sin(tau*27*u));return rev(np.tanh(1.7*y/np.max(abs(y))),.9,.25)
save('jug1',jug("Ha! A guest who is not on a string. Shh. She is blind, but every thread is her finger. Take the scissors. Bring me the four pieces of her music box."),.85)
save('jug2',jug("All four! Listen. When it plays, she sleeps. Cut her five ropes, and be quick. It never plays for long."),.85)
