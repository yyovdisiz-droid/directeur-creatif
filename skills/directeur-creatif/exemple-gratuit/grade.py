import numpy as np, OpenEXR, sys
from scipy.ndimage import gaussian_filter, zoom
from PIL import Image
def load(p):
    f=OpenEXR.File(p); ch={}
    for part in f.parts:
        for k,c in part.channels.items(): ch[(part.header.get('name',''),k)]=c.pixels
    rgb=mist=None
    for (pn,k),a in ch.items():
        full=(pn+'.'+k)
        if 'Combined' in full or k in('RGB','RGBA'):
            if a.ndim==3: rgb=a[...,:3]
        if 'Mist' in full: mist=a if a.ndim==2 else a[...,0]
    if rgb is None:
        g={k[-1]:a for (pn,k),a in ch.items() if 'Combined' in pn+k}; rgb=np.stack([g['R'],g['G'],g['B']],-1)
    return np.nan_to_num(rgb.astype(np.float32)),(np.zeros(rgb.shape[:2],np.float32) if mist is None else mist.astype(np.float32))
def blur(a,s):
    k=max(1,int(s//3)); 
    b=a[:a.shape[0]//k*k,:a.shape[1]//k*k].reshape(a.shape[0]//k,k,a.shape[1]//k,k,3).mean((1,3)) if k>1 else a
    b=np.stack([gaussian_filter(b[...,i],s/k,mode='constant') for i in range(3)],-1)
    if k>1: b=np.stack([zoom(b[...,i],(a.shape[0]/b.shape[0],a.shape[1]/b.shape[1]),order=1) for i in range(3)],-1)
    return b
def aces(x):
    return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
def grade(rgb,mist,g,seed=0):
    x=rgb*g.get('exp',1.)
    if g.get('fog'):
        m=np.clip(mist,0,1)[...,None]**g.get('fogp',1.); x=x*(1-m*g.get('foga',1.))+np.array(g['fog'],np.float32)*m
    s=x.shape[1]/1280
    hi=np.minimum(x,12); b=blur(hi,4*s)*.45+blur(hi,14*s)*.3+blur(hi,48*s)*.25
    k=g.get('bloom',.16); x=x*(1-k)+b*k
    an=g.get('anam',0.)
    if an:
        h=np.clip(x-1.,0,8); st=np.stack([gaussian_filter(h[...,i],(1*s,90*s)) for i in range(3)],-1); x=x+st*np.array([.35,.6,1.])*an*6
    x=aces(x*.8)
    x=x**(1/2.2)
    lum=x.mean(-1,keepdims=True); sh=np.array(g.get('sh',(-.006,.0,.012))); hl=np.array(g.get('hl',(.012,.003,-.012)))
    x=x+sh*(1-lum)**2*(lum>.004)+hl*lum
    x=lum+(x-lum)*g.get('sat',1.05)
    h,w=x.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; r=((xx/w-.5)**2+((yy/h-.5)*h/w*1.3)**2)
    x=x*(1-g.get('vig',.9)*r[...,None])
    n=np.random.RandomState(seed).normal(0,1,(h,w)); n=gaussian_filter(n,.6)*1.6
    x=x+n[...,None]*g.get('grain',.016)*(.35+lum*(1-lum)*2.6)
    return (np.clip(x,0,1)*255+.5).astype(np.uint8)
