from common import *
from scipy.ndimage import gaussian_filter
RANGE=(262,385); N=123
W0,ST,R0,LMAX=.36,.19,.56,15.6
def molten(m,scale,T,coord='Position'):
    g=m.n('ShaderNodeNewGeometry'); 
    def noi(s,d,dist,w):
        x=m.n('ShaderNodeTexNoise',noise_dimensions='4D'); x.inputs['Scale'].default_value=s; x.inputs['Detail'].default_value=d; x.inputs['Distortion'].default_value=dist; m.l(g.outputs['Position'],x.inputs['Vector']); m.l(m.math('MULTIPLY',T,w),x.inputs['W']); return x.outputs[0]
    a=noi(scale,7,1.6,.5); b=noi(scale*3.1,6,.8,.8)
    ridge=m.math('ABSOLUTE',m.math('SUBTRACT',a,.5)); v=m.math('SUBTRACT',1.,m.math('MULTIPLY',ridge,6.5)); v=m.math('ADD',m.math('MULTIPLY',v,.72),m.math('MULTIPLY',b,.42),clamp=True)
    col=m.ramp(v,[(0,(.10,.004,.0)),(.38,(.55,.035,.0)),(.62,(1,.22,.012)),(.82,(1,.55,.09)),(1,(1,.86,.42))])
    st=m.ramp(v,[(0,(.05,)*3),(.4,(.22,)*3),(.75,(.62,)*3),(1,(1,1,1))])
    return col,st
def build():
    s=reset(8,3); s.render.resolution_percentage=88; s.render.motion_blur_shutter=.4; world((.10,.14,.24),.55); mist(2,14)
    rs=np.random.RandomState(3); nt,nr=1100,620
    th=np.linspace(0,2*np.pi,nt+1); r=np.r_[np.linspace(R0-.02,R0+W0*LMAX,520),np.linspace(R0+W0*LMAX+.02,17,100)]
    TH,RR=np.meshgrid(th,r,indexing='ij')
    def noise(sig,seed):
        a=np.random.RandomState(seed).normal(size=(nt,nr)); a=gaussian_filter(a,sig,mode=('wrap','nearest')); a/=a.std(); return np.r_[a,a[:1]]
    wob=noise((26,14),1)*.10+noise((9,6),2)*.045
    L=(RR-R0)/W0+wob*ss(0,1.2,(RR-R0)/W0); th_=TH/(2*np.pi)
    Ls=L+th_; fl=np.floor(Ls); fr=Ls-fl; ramp=ss(.60,.94,fr); 
    lev=np.maximum(fl+ramp-th_,0)
    top=LMAX-1.2; lev=np.where(lev>top,top+(lev-top)*.12,lev); z=ST*lev
    cliff=((fr>.6)&(fr<.95))*(L<top)
    z+=ss(.1,1.6,L)*cliff*(noise((2.2,1.2),5)*.012+noise((5,7),6)*.022)+noise((1.6,1.6),7)*.0025+noise((7,5),8)*.004
    out=ss(top,top+3,L); z+=out*(noise((40,16),9)*.10+noise((14,7),10)*.035)
    v=np.c_[(RR*np.cos(TH)).ravel(),(RR*np.sin(TH)).ravel(),z.ravel()]
    i=np.arange(nt)[:,None]; j=np.arange(nr-1)[None]; a=(i*nr+j); q=np.stack([a,a+1,a+nr+1,a+nr],-1).reshape(-1,4)[:,::-1]
    g=M('roche'); cl=g.attr('cliff').outputs['Fac']; zz=g.attr('h').outputs['Fac']; o_=g.attr('dehors').outputs['Fac']
    nz=g.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=12; geo=g.n('ShaderNodeNewGeometry'); g.l(geo.outputs['Position'],nz.inputs[0])
    strata=g.math('FRACT',g.math('ADD',g.math('MULTIPLY',zz,3.4),g.math('MULTIPLY',nz.outputs[0],1.1)))
    c1=g.ramp(strata,[(0,(.16,.055,.022)),(.3,(.30,.115,.04)),(.5,(.09,.036,.02)),(.72,(.36,.19,.085)),(1,(.16,.055,.022))]); c2=g.ramp(nz.outputs[0],[(.3,(.17,.10,.06)),(.7,(.33,.22,.135))]); c3=g.ramp(nz.outputs[0],[(.35,(.035,.026,.02)),(.65,(.10,.07,.048))])
    def mix(f,a,b): x=g.n('ShaderNodeMix',data_type='RGBA'); g.l(f,x.inputs[0]); g.l(a,x.inputs[6]); g.l(b,x.inputs[7]); return x.outputs[2]
    g.set(mix(o_,mix(cl,c2,c1),c3),0,.92,spec=.15)
    mesh('mine',v,q,g.m,{'cliff':gaussian_filter(cliff.astype(float),(1,1.2)).ravel(),'h':z.ravel(),'dehors':out.ravel()},smooth=True)
    f=np.arange(-1,N+2)
    # metal en fusion
    m=M('fusion'); T=m.val('T'); P=m.val('P'); col,st=molten(m,3.2,T); m.set((0,0,0),0,1,col,m.math('MULTIPLY',st,P))
    t=np.linspace(0,2*np.pi,97)[:-1]; mesh('bain',np.r_[[(0,0,.045)],np.c_[(R0+.05)*np.cos(t),(R0+.05)*np.sin(t),0*t+.045]],[(0,1+k,1+(k+1)%96) for k in range(96)],m.m)
    keyval(m.m,'T',f/24); keyval(m.m,'P',lerp(.10,2.6,ss(4,72,f)))
    # camions
    y=simple('camion',(.75,.36,.03),.1,.5); hl=simple('phare',(0,0,0),0,1,(1,.82,.5),60,mis=False); rl=simple('feu',(0,0,0),0,1,(1,.05,.01),20,mis=False)
    for k in range(46):
        a0=rs.uniform(0,2*np.pi); kk=rs.randint(1,14); sp=rs.choice([-1,1])*rs.uniform(.10,.16)
        e=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(e)
        for o in (boxes('c',[(0,0,.024),(.03,0,.045)],[(.10,.05,.035),(.028,.045,.03)],y),boxes('p',[(.053,-.016,.02),(.053,.016,.02)],[(.004,.009,.009)]*2,hl),boxes('l',[(.10,0,.004)],[(.07,.03,.001)],simple('lx',(0,0,0),0,1,(1,.7,.35),1.6,mis=False)),boxes('f',[(-.053,0,.026)],[(.004,.04,.006)],rl)): o.parent=e
        for i,ff in enumerate(f):
            # rayon du chemin
            rr=R0+W0*max(kk,1)+0.; an=a0
            for _ in range(2): an=a0+sp*ff/24/rr*1.6; tt=(an/(2*np.pi))%1; rr=R0+W0*(kk+.30-tt)
            if rr<R0+.15: rr=R0+.15
            ir=np.searchsorted(r,rr); it=int(tt*nt); e.location=(rr*np.cos(an),rr*np.sin(an),z[it,min(ir,nr-1)]+.004)
            e.rotation_euler=(0,0,(an%(2*np.pi))+(np.pi/2 if sp>0 else -np.pi/2)); e.keyframe_insert('location',frame=ff); 
            e.rotation_mode='XYZ'; e.keyframe_insert('rotation_euler',frame=ff)
    sun=bpy.data.lights.new('soleil','SUN'); sun.energy=5.2; sun.color=(1,.60,.32); sun.angle=.02; so=bpy.data.objects.new('soleil',sun); bpy.context.collection.objects.link(so); so.rotation_euler=(math.radians(66),0,math.radians(38))
    # braises
    n=260; C=np.c_[rs.normal(0,.28,n),rs.normal(0,.28,n),rs.uniform(.05,2.2,n)]; em=boxes('braises',C,np.repeat(rs.uniform(.003,.008,n)[:,None],3,1),simple('br',(0,0,0),0,1,(1,.3,.04),30,mis=False))
    for ff in (-1,N+1): em.location=(0,0,.35*(ff+1)/24); em.keyframe_insert('location',frame=int(ff))
    d=np.exp(curve([(0,np.log(12.5)),(30,np.log(10.4)),(80,np.log(4.2)),(112,np.log(1.15)),(123,np.log(.62))],N)[:,0])
    off=curve([(0,0,0),(35,.22,.05),(75,.34,-.12),(108,.08,0),(123,0,0)],N)
    pos=np.c_[off[:,0]*d,off[:,1]*d,d]; aim=np.c_[0*d,0*d,0*d]
    roll=np.cumsum(curve([(0,2.2),(30,.9),(80,.55),(123,.5)],N)[:,0])/24
    camera(pos,aim,24,4.,d,roll=roll,up=(0,1,0),shake=.003,seed=5)
