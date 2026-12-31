src=open('/home/claude/tent/snd11.py').read();exec(src[:src.index("# far away, down")]);rg=np.random.default_rng(77)
T=lambda s:np.arange(int(s*SR))/SR
def cluster(s,f0,n=14,up=0.):
    t=T(s);y=np.zeros(len(t))
    for i in range(n):
        q=f0*2**(rg.uniform(0,2.6))*(1+up*t+.006*np.sin(tau*rg.uniform(5,9)*t+rg.random()*6));p=np.cumsum(q)/SR;y+=(2*((p+rg.random())%1)-1)
    return f(y/n*2.2,180,7500)
# the face in front of you
s=cluster(1.5,420);e=np.exp(-T(1.5)*2.2);n_=nz(1.5)[:len(e)];v=mixn(speed(croak[0],1.15,.05,6),growl(speed(croak[1],.7,.04,5),38));v=np.tanh(4*v)[:len(e)];v=np.r_[v,np.zeros(len(e)-len(v))]
b=np.sin(tau*(38*T(1.5)+9*(1-np.exp(-T(1.5)*14))))*np.exp(-T(1.5)*3.2)
save('sc_stab',rev(np.tanh(1.8*(s*e+.35*n_*np.exp(-T(1.5)*9)+.55*v*np.exp(-T(1.5)*1.2)+1.1*b)),1.6,.25),.97)
# it has you
tt=T(1.9);v=np.zeros(len(tt))
for k,d in((1.5,0),(1.18,.03),(.82,.0),(.55,.05)):
    x=pad(growl(speed(np.r_[croak[0],croak[1]],k,.06,7),29+k*20),d)[:len(tt)];v[:len(x)]+=x
w=cluster(1.9,520,16,.25);y=np.tanh(3.4*v)+.75*w*np.minimum(1,tt*9)+.9*np.sin(tau*(34*tt+10*(1-np.exp(-tt*10))))*np.exp(-tt*2)
y*=np.where(tt>1.72,np.maximum(0,1-(tt-1.72)/.1),1);save('sc_scream',np.tanh(1.7*y),.98)
# slow dread, a loop: very low beating, and somebody humming one note in another room
L=9.;tt=T(L);y=.8*np.sin(tau*36*tt)*(1+np.sin(tau*(4/9)*tt-1.5))/2+.55*np.sin(tau*41*tt+.8*np.sin(tau*(2/9)*tt))+.3*np.sin(tau*(110+1/9)*tt+2.2*np.sin(tau*(3/9)*tt))*(.5+.5*np.sin(tau*(1/9)*tt))**2
a=f(nz(L+1)[:len(tt)+SR],60,260);c=a[:len(tt)].copy();k=np.linspace(0,1,SR);c[:SR]=c[:SR]*k+a[len(tt):len(tt)+SR]*(1-k);save('sc_dread',y+.5*c,.8)
# it was never there
x=rev(mixn(whisper(croak[1]),.5*speed(short[1],.6)),1.4,.8)[:int(1.1*SR)][::-1]*np.linspace(0,1,int(1.1*SR))**2;th=np.sin(tau*(42*T(.7)+5*(1-np.exp(-T(.7)*18))))*np.exp(-T(.7)*7);save('sc_gone',np.r_[x*1.2,th],.85)
