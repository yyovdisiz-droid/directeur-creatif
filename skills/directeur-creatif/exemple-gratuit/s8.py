from common import *
from s4 import molten
RANGE=(643,743); N=100
def build():
    s=reset(9,3); s.render.resolution_percentage=92; world((0,0,0),0); f=np.arange(-1,N+2)
    m=M('acier'); nz=m.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=7; nz.inputs['Detail'].default_value=10; g=m.n('ShaderNodeNewGeometry'); m.l(g.outputs['Position'],nz.inputs[0])
    m.set((.62,.64,.68),1,m.ramp(nz.outputs[0],[(.3,(.16,)*3),(.7,(.42,)*3)]))
    t=text('GRATUIT',1.,m.m,font=os.environ.get('POLICE_TITRE','/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'),ext=.09,bevel=.012,align='CENTER',spacing=1.22)
    bpy.context.view_layer.update(); wd=t.dimensions.x; cz=.30
    fl=M('sol'); nn=fl.n('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=2; nn.inputs['Detail'].default_value=8; fl.set((.006,.007,.009),0,fl.ramp(nn.outputs[0],[(.3,(.08,)*3),(.7,(.34,)*3)]),spec=.8)
    mesh('sol',[(-20,-10,-.02),(20,-10,-.02),(20,12,-.02),(-20,12,-.02)],[(0,1,2,3)],fl.m)
    # balayage de lumiere
    a=area((-5,-2.2,1.9),(-1,0,.4),.35,70,(.55,.75,1),sy=3.); 
    for i,x in enumerate(curve([(0,-6),(48,3.6),(100,5.)],N)[:,0]): a.location.x=x; a.keyframe_insert('location',frame=i-1)
    p=a.data; 
    for i,x in enumerate(curve([(0,0),(10,60),(60,150),(100,120)],N)[:,0]): p.energy=x; p.keyframe_insert('energy',frame=i-1)
    b=area((0,3.2,2.6),(0,0,.3),6,55,(.35,.5,.9),sy=.5)
    ff_=area((-.6,-11,3.2),(0,0,.35),9,300,(.72,.84,1),sy=2.2)
    for i,x in enumerate(curve([(0,0),(22,40),(46,420),(100,520)],N)[:,0]): ff_.data.energy=x; ff_.data.keyframe_insert('energy',frame=i-1)
    # la rature de metal en fusion
    M_=M('rature'); T=M_.val('T'); W=M_.val('W'); X=M_.attr('d').outputs['Fac']; col,st=molten(M_,2.6,W); beh=M_.math('SUBTRACT',T,X); onn=M_.math('GREATER_THAN',beh,0)
    hot=M_.math('MULTIPLY',M_.math('POWER',2.718,M_.math('MULTIPLY',beh,-1.1)),5.); M_.set((0,0,0),0,1,col,M_.math('MULTIPLY',M_.math('MULTIPLY',onn,st),M_.math('ADD',hot,2.4)))
    tr=M_.n('ShaderNodeBsdfTransparent'); mx=M_.n('ShaderNodeMixShader'); M_.l(onn,mx.inputs[0]); M_.l(tr.outputs[0],mx.inputs[1]); M_.l(M_.b.outputs[0],mx.inputs[2]); M_.l(mx.outputs[0],[n for n in M_.N if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
    xs=np.linspace(-wd/2-.35,wd/2+.35,220); hh=.021+.005*np.sin(xs*7)+.004*np.sin(xs*17); zc=cz+.05*xs/wd*2
    V=[];F=[]
    for x,h,z in zip(xs,hh,zc): V+=[(x,-.16,z-h),(x,-.185,z),(x,-.16,z+h)]
    for i in range(219):
        for j in range(2): F.append((i*3+j,(i+1)*3+j,(i+1)*3+j+1,i*3+j+1))
    mesh('rature',V,F,M_.m,{'d':np.repeat(xs,3)}); T0,T1=46,60
    tip=curve([(0,-9),(T0,-wd/2-.4),(T1,wd/2+.5),(100,wd/2+.6)],N)[:,0]; tip=np.where(f<T0,-99,tip); keyval(M_.m,'T',tip); keyval(M_.m,'W',f/24)
    # etincelles
    rs=np.random.RandomState(2); sp=simple('et',(0,0,0),0,1,(1,.42,.08),60,mis=False); n=170
    o=[boxes('e',[(0,0,0)],[(1,1,1)],sp) for _ in range(n)]
    st_=rs.uniform(T0,T1,n); x0=np.interp(st_,f,np.maximum(tip,-wd/2-.4)); v=np.c_[rs.normal(.9,1.3,n),-rs.uniform(.2,2.2,n),rs.uniform(-.3,2.6,n)]; sz=rs.uniform(.005,.013,n); lf=rs.uniform(.4,1.5,n)
    for q,k in zip(o,range(n)):
        for ff in range(T0-1,N+2):
            a_=(ff-st_[k])/24; z=cz+v[k,2]*a_-4.9*a_*a_
            sc=0 if a_<0 or a_>lf[k] or z<0 else sz[k]*(1-a_/lf[k])
            q.location=(x0[k]+v[k,0]*a_,-.2+v[k,1]*a_,max(z,0)) if a_>=0 else (x0[k],-.2,cz); q.scale=(sc,)*3; q.keyframe_insert('location',frame=ff); q.keyframe_insert('scale',frame=ff)
    k=f/100.; pos=np.c_[lerp(-.55,.12,k),lerp(-6.5,-5.7,k),lerp(.42,.47,k)]; camera(pos,np.c_[0*f,0*f,0*f+.33],38,2.8,None,shake=.0022,seed=8)
