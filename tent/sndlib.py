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
