from common import *
RANGE=(0,100)
FULL="C'est gratuit ?"
STEP=.085
def screen(body):
    s=reset(8,3); world((0,0,0),0)
    m=M('txt'); tc=m.n('ShaderNodeNewGeometry'); sp=m.n('ShaderNodeSeparateXYZ'); m.l(tc.outputs['Position'],sp.inputs[0])
    P=260.
    def fr(x): return m.math('FRACT',m.math('MULTIPLY',x,P))
    fx,fz=fr(sp.outputs[0]),fr(sp.outputs[2])
    def band(a,b): return m.math('MULTIPLY',m.math('GREATER_THAN',fx,a),m.math('LESS_THAN',fx,b))
    c=m.n('ShaderNodeCombineColor'); m.l(band(.04,.34),c.inputs[0]); m.l(band(.36,.66),c.inputs[1]); m.l(band(.68,.98),c.inputs[2])
    mx=m.n('ShaderNodeVectorMath',operation='SCALE'); m.l(c.outputs[0],mx.inputs[0]); m.l(m.math('MULTIPLY',m.math('GREATER_THAN',fz,.09),3.),mx.inputs[3])
    m.set((0,0,0),0,1,mx.outputs[0],1.6,0).nomis()
    glass=M('glass'); nt=glass.n('ShaderNodeTexNoise'); nt.inputs['Scale'].default_value=9; nt.inputs['Detail'].default_value=8
    glass.set((.004,.005,.007),0,glass.math('ADD',glass.math('MULTIPLY',nt.outputs[0],.35),.08),spec=.5)
    mesh('sc',[(-3,.004,-2),(4,.004,-2),(4,.004,2),(-3,.004,2)],[(0,1,2,3)],glass.m)
    area((-1.5,-1.6,1.4),(0.5,0,0),1.2,3.2,(.35,.55,1)); area((2.6,-.8,-.9),(.8,0,0),.5,1.1,(1,.55,.25))
    # poussiere
    r=np.random.RandomState(4); n=420; C=np.c_[r.uniform(-.4,2.,n),-r.uniform(.001,.5,n)**1.5,r.uniform(-.35,.5,n)]
    S=np.repeat(r.uniform(.0006,.0022,n)[:,None],3,1); boxes('dust',C,S,simple('d',(.6,.65,.7),0,.8))
    t=text(body,.2,m.m)
    cur=boxes('cur',[(0,0,.07)],[(.014,.0005,.2)],None)
    cm=m.m.copy(); cur.data.materials.append(cm); 
    return t,cur
def widths(t,full):
    out=[]
    for i in range(len(full)+1):
        t.data.body=full[:i]+'|'; bpy.context.view_layer.update(); a=t.dimensions.x
        out.append(a)
    t.data.body='|'; bpy.context.view_layer.update(); return [w-out[0] for w in out]
def build():
    t,cur=screen(FULL); w=widths(t,FULL); N=RANGE[1]
    on=[14+int(round(k*2.7+ (3 if k>5 else 0)+(2 if k>13 else 0))) for k in range(len(FULL))]
    def cx(f): return w[sum(f>=o for o in on)]+(.012 if f<on[-1] else .03)
    end=w[-1]+.03
    xs=np.array([cx(f) for f in range(-1,N+1+1)]); from scipy.ndimage import gaussian_filter1d
    xsm=gaussian_filter1d(xs,5,mode='nearest'); f=np.arange(-1,N+2)
    xsm=np.where(f>60,np.maximum(xsm,0),xsm)
    k0=ss(36,66,f); k=ss(68,99,f); mid=end*.52
    X=lerp(lerp(xsm-.2,mid-.1,k0),end,k); AX=lerp(lerp(xsm-.05,mid,k0),end,k)
    pos=np.c_[X,-np.exp(lerp(lerp(np.log(.36),np.log(1.75),k0),np.log(.085),k)),lerp(lerp(-.03,.02,k0),.07,k)]
    camera(pos,np.c_[AX,0*f,0*f+.07],lerp(40,46,k),lerp(2,2,k)[0],None,shake=.0022)
    def upd(fr):
        n=sum(fr>=o for o in on); t.data.body=FULL[:n]; t.hide_render=(n==0); cur.location.x=cx(fr)
        last=on[-1]; vis=(fr<14 and (fr//7)%2==0) or 14<=fr<last+8 or fr>last+16
        cur.hide_render=not vis
    return upd
