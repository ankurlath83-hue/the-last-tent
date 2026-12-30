src=open('/home/claude/tent/snd.py').read();exec(src[:src.index("T=t(25)")])
u=t(1.4);x=f(nz(1.4),40,1400)*np.exp(-u*16)+1.3*np.sin(ph(58*np.exp(-u*3)+34))*np.exp(-u*5)
for q in(212,341,467,733):x+=.35*np.sin(2*np.pi*q*u+q)*np.exp(-u*7)
save('slam',rev(np.tanh(1.6*x),1.8,.5),.95)
