from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import numpy as np,json,glob
F={}
for n in('rye','ewert','sancreek'):
    p=[x for x in glob.glob(f'node_modules/@fontsource/{n}/files/*latin-400-normal.woff2') if 'ext' not in x][0];t=TTFont(p);t.flavor=None;t.save(n+'.ttf');F[n]=n+'.ttf'
rng=np.random.default_rng(3)
def grunge(w,h,s=1):  # worn paint
    o=np.zeros((h,w))
    for k,a in((3,.5),(9,.7),(26,1.),(70,.8)):
        g=rng.random((h//k+2,w//k+2));o+=a*np.array(Image.fromarray((g*255).astype('uint8')).resize((w,h),3))/255
    o=(o-o.min())/(o.max()-o.min());return np.clip((o-.30)*7*s,0,1)
# ---- logo
W,H=2048,1024;big=Image.new('L',(W,H),0);d=ImageDraw.Draw(big)
f1=ImageFont.truetype(F['rye'],150);f2=ImageFont.truetype(F['rye'],330)
def ctext(d,s,f,y,sp=0):
    w=sum(d.textlength(c,font=f)+sp for c in s)-sp;x=(W-w)/2
    for c in s:d.text((x,y),c,font=f,fill=255);x+=d.textlength(c,font=f)+sp
ctext(d,'THE LAST',f1,90,26);ctext(d,'TENT',f2,270,20)
# arch the big word a little
a=np.array(big).astype(float);Y,X=np.mgrid[0:H,0:W];sh=(60*((X-W/2)/(W/2))**2*4).astype(int);a=a[np.clip(Y-sh,0,H-1),X]*(Y-sh>=0)
m=Image.fromarray(a.astype('uint8'));g=grunge(W,H)
face=np.array(m)/255*(.25+.75*g)
out=np.array(m.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1)))/255;glow=np.array(m.filter(ImageFilter.GaussianBlur(26)))/255
stripe=((X//34)%2)[...,None];col=np.where(Y[...,None]<285,np.array([232,212,170.]),np.where(stripe,np.array([186,22,16.]),np.array([224,200,158.])))
shade=np.where(Y<290,np.clip(1.1-(Y-90)/600,.6,1.1),np.clip(1.12-(Y-290)/1000,.6,1.1))[...,None]
rgb=col*shade*face[...,None]+np.array([16,4,4.])*(1-face[...,None]);al=np.clip(np.maximum(out,glow*.55),0,1)
# drips under the big word
im=Image.fromarray(np.dstack([rgb,al*255]).clip(0,255).astype('uint8'),'RGBA');dd=ImageDraw.Draw(im);mm=np.array(m)>120
for _ in range(24):
    x=int(rng.integers(330,W-330));c=np.where(mm[560:,x])[0]
    if len(c):
        y=560+c.max();L=int(rng.integers(25,120));r=int(rng.integers(3,7));dd.line([(x,y-6),(x,y+L)],fill=(150,14,10,255),width=r);dd.ellipse([x-r,y+L-r,x+r,y+L+r*1.6],fill=(160,16,12,255))
nose=(W//2,206)
im.crop((180,40,W-180,H-60)).resize((1024,563),3).save('t_ui_logo.png')
# ---- words
words=['PLAY','DIFFICULTY','EASY','NORMAL','HARD','SETTINGS','QUIT','BRIGHTNESS','SOUND','MOUSE SPEED','HEAD MOVEMENT','ON','OFF','BACK','RESUME','START AGAIN','QUIT TO MENU','PAUSED','YOU GOT OUT','THE SHOW GOES ON','TRY AGAIN','MAIN MENU','PLAY AGAIN']
fs=ImageFont.truetype(F['rye'],78);A=Image.new('RGBA',(2048,1024),(255,255,255,0));x=8;y=8;M={}
for s in words:
    b=fs.getbbox(s);w=b[2]+20;h=100
    if x+w>2040:x=8;y+=h+8
    t=Image.new('L',(w,h),0);ImageDraw.Draw(t).text((10,4),s,font=fs,fill=255);v=np.array(t)/255*(.42+.58*grunge(w,h,.8));A.paste(Image.merge('RGBA',[Image.new('L',(w,h),255)]*3+[Image.fromarray((v*255).astype('uint8'))]),(x,y));M[s]=[x/2048,y/1024,w/2048,h/1024,w/h];x+=w+8
A.save('t_ui_words.png');json.dump(M,open('ui.json','w'));print(y)
# ---- shade: dark on the left, clear on the right; and a soft round nose pointer
X=np.linspace(0,1,256);s=np.clip(1-(X-.28)/.42,0,1)**1.4*.93+.10;S=np.zeros((64,256,4),'uint8');S[...,3]=(np.clip(s,0,1)*255);Image.fromarray(S,'RGBA').save('t_ui_shade.png')
n=128;Y,X=np.mgrid[0:n,0:n];r=np.hypot(X-63.5,Y-63.5)/52;hl=np.exp(-((X-44)**2+(Y-42)**2)/130.);al=np.clip((1-r)*14,0,1);c=np.dstack([np.clip(215*(1-.55*r**2)+255*hl,0,255),np.clip(20*(1-r)+235*hl,0,255),np.clip(16*(1-r)+225*hl,0,255),al*255]);Image.fromarray(c.clip(0,255).astype('uint8'),'RGBA').save('t_ui_nose.png')
bg=Image.new('RGBA',(1400,1000),(26,30,28,255));l=Image.open('t_ui_logo.png');bg.alpha_composite(l,(180,0));bg.alpha_composite(A.resize((1024,512)),(180,480));bg.alpha_composite(Image.open('t_ui_nose.png'),(20,20));bg.convert('RGB').save('v.jpg')
