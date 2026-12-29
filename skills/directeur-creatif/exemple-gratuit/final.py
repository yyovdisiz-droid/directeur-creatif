import sys,os,glob; from grade import *; from looks import L; from multiprocessing import Pool
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('png',exist_ok=True)
CUT=[100,262,385,583,643]
def up(a,W=1920,H=816): return np.stack([np.asarray(Image.fromarray(a[...,i]).resize((W,H),Image.BICUBIC)) for i in range(a.shape[-1])],-1)
def one(p):
    n,f=os.path.basename(p)[:-4].split('_'); f=int(f); o=f'png/{f:04d}.jpg'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(p): return
    r,m=load(p); r=np.maximum(up(np.log1p(np.maximum(r,0))),0); m=up(m[...,None])[...,0]
    r=r+.45*(r-np.stack([gaussian_filter(r[...,i],1.3) for i in range(3)],-1)); r=np.expm1(np.maximum(r,0))
    g=dict(L[n]); e=g.get('exp',1.)
    for c in (262,385): 
        if 0<=f-c<7: e*=1+.7*np.exp(-(f-c)/2.)
    if f>727: e*=max(0,(742-f)/15)**1.5
    g['exp']=e; g['grain']=.017
    im=grade(r,m,g,f); F=np.zeros((1080,1920,3),np.uint8); F[132:948]=im
    Image.fromarray(F).save(o,quality=96,subsampling=0)
if __name__=='__main__':
    with Pool(int(sys.argv[1]) if len(sys.argv)>1 else 2) as P: P.map(one,sorted(p for p in glob.glob('exr/*.exr') if 'tmp' not in p),chunksize=4)
