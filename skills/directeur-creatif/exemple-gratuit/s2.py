from common import *
RANGE=(100,262); N=162; L=34.; K=162/190
_c=curve
def curve(k,n): return _c([(a[0]*K,)+tuple(a[1:]) for a in k],n)
def build():
    s=reset(8,3); s.render.resolution_percentage=85; s.render.motion_blur_shutter=.36; world((.02,.05,.10),.25); mist(1,42)
    r=np.random.RandomState(7)
    metal=M('rack'); g=metal.n('ShaderNodeNewGeometry'); sp=metal.n('ShaderNodeSeparateXYZ'); metal.l(g.outputs['Position'],sp.inputs[0])
    a=metal.attr('rnd').outputs['Fac']
    hx=metal.math('FRACT',metal.math('MULTIPLY',sp.outputs[1],55.)); hz=metal.math('FRACT',metal.math('MULTIPLY',sp.outputs[2],55.))
    hole=metal.math('MULTIPLY',metal.math('GREATER_THAN',hx,.35),metal.math('GREATER_THAN',hz,.35))
    hole=metal.math('MULTIPLY',hole,metal.math('GREATER_THAN',a,.45))
    col=metal.ramp(hole,[(0,(.05,.055,.065)),(1,(.004,.004,.005))]); metal.set(col,.85,metal.math('ADD',metal.math('MULTIPLY',a,.2),.28))
    C=[];S=[];A=[]; LC=[];LS=[];LA=[];LH=[]
    ys=np.arange(.9,31,.62)
    for sd in (-1,1):
        for y in ys:
            C.append((sd*1.62,y,1.2)); S.append((.9,.60,2.4)); A.append(.1)
            z=.14
            while z<2.28:
                h=r.choice([.05,.095,.095,.14]); dep=r.uniform(0,.03); q=r.rand()
                C.append((sd*(1.165-dep/2),y,z+h/2)); S.append((.03+dep,.53,h-.008)); A.append(q)
                fx=sd*(1.165-dep/2)-sd*((.03+dep)/2+.002)
                k=r.randint(1,7)
                for j in range(k):
                    LC.append((fx,y-.235+j*.016,z+h*.5)); LS.append((.003,.009,.009)); LA.append(r.rand()); LH.append(r.rand())
                if r.rand()<.22: LC.append((fx,y+.1,z+h*.5)); LS.append((.003,.2,.006)); LA.append(1.5); LH.append(r.rand()*.4)
                z+=h
            for dy in (-.285,.285): C.append((sd*1.13,y+dy,1.2)); S.append((.05,.03,2.4)); A.append(.2)
    boxes('racks',C,S,metal.m,{'rnd':A})
    led=M('led'); T=led.val('T'); a=led.attr('rnd').outputs['Fac']; h=led.attr('hue').outputs['Fac']
    wn=led.n('ShaderNodeTexWhiteNoise',noise_dimensions='2D'); cx=led.n('ShaderNodeCombineXYZ'); led.l(led.math('MULTIPLY',a,977.),cx.inputs[0]); led.l(led.math('FLOOR',led.math('ADD',led.math('MULTIPLY',T,9.),led.math('MULTIPLY',a,40.))),cx.inputs[1]); led.l(cx.outputs[0],wn.inputs[0])
    on=led.math('MAXIMUM',led.math('GREATER_THAN',wn.outputs[0],.4),led.math('GREATER_THAN',a,1.2))
    led.set((0,0,0),0,1,led.ramp(h,[(0,(.1,.45,1)),(.62,(.25,.85,1)),(.82,(.2,1,.45)),(.93,(1,.45,.08))],'CONSTANT'),led.math('MULTIPLY',on,26.)).nomis()
    boxes('leds',LC,LS,led.m,{'rnd':LA,'hue':LH}); keyval(led.m,'T',np.arange(-1,N+2)/24)
    # sol, plafond
    fl=M('sol'); g=fl.n('ShaderNodeNewGeometry'); nz=fl.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.7; nz.inputs['Detail'].default_value=7; fl.l(g.outputs['Position'],nz.inputs[0])
    fl.set((.012,.014,.018),.0,fl.ramp(nz.outputs[0],[(.35,(.05,)*3),(.7,(.3,)*3)]),spec=.9)
    tiles=[(x,y,-.02) for x in (-.9,-.3,.3,.9) for y in np.arange(-3,L+1,.6)]
    boxes('sol',tiles,[(.594,.594,.04)]*len(tiles),fl.m); boxes('sous',[(0,16,-.06)],[(4,44,.02)],simple('n',(0,0,0)))
    dk=simple('plafond',(.02,.022,.026),.6,.45)
    boxes('plaf',[(0,16,2.75)],[(4.4,34,.1)],dk)
    pc=[];ps=[]
    for x in (-.75,-.5,.55,.8): pc.append((x,16,2.5+.05*abs(x))); ps.append((.07,33,.07))
    for y in np.arange(.6,31,1.24): pc.append((0,y,2.62)); ps.append((2.2,.05,.09))
    boxes('tubes',pc,ps,dk)
    # rampes de lumiere qui s'allument
    lm=M('neon'); T=lm.val('T'); d=lm.attr('d').outputs['Fac']; lm.set((0,0,0),0,1,(.62,.82,1.),lm.math('MULTIPLY',lm.math('GREATER_THAN',T,d),13.))
    ly=np.arange(1.2,31,1.24); boxes('neon',[(0,y,2.52) for y in ly],[(.10,.95,.03)]*len(ly),lm.m,{'d':ly})
    f=np.arange(-1,N+2)/K; keyval(lm.m,'T',curve([(0,6),(18,9),(55,34),(400,34)],N)[:,0]+(f>58)*9)
    bar=simple('bar',(0,0,0),0,1,(.12,.4,1),9.)
    bc=[(sd*1.125,y+.31,1.2) for sd in (-1,1) for y in ys[1::4]]; boxes('bar',bc,[(.012,.012,2.1)]*len(bc),bar)
    # portes
    dm=M('porte'); nz=dm.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3; nz.inputs['Detail'].default_value=8; dm.set((.03,.032,.036),.9,dm.math('ADD',dm.math('MULTIPLY',nz.outputs[0],.35),.2))
    gap=curve([(0,.335),(9,.35),(34,1.25),(60,1.5),(300,1.5)],N)[:,0]
    for sd in (-1,1):
        o=boxes('p',[(sd*1.5,0,1.35),(sd*.06,-.06,1.35),(sd*1.5,-.07,.6),(sd*1.5,-.07,2.1)],[(3,.1,3.2),(.12,.06,3.2),(2.4,.04,.05),(2.4,.04,.05)],dm.m)
        for i,gx in enumerate(gap): o.location.x=sd*gx; o.keyframe_insert('location',frame=i-1)
    # nappe blanche de depart
    wm=M('nappe'); T=wm.val('T'); wm.N.remove(wm.b); em=wm.n('ShaderNodeEmission'); em.inputs[0].default_value=(.8,.9,1,1); em.inputs[1].default_value=2.2; tr=wm.n('ShaderNodeBsdfTransparent'); mx=wm.n('ShaderNodeMixShader'); wm.l(T,mx.inputs[0]); wm.l(tr.outputs[0],mx.inputs[1]); wm.l(em.outputs[0],mx.inputs[2]); wm.l(mx.outputs[0],[n for n in wm.N if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
    mesh('nappe',[(-2,.3,-1),(2,.3,-1),(2,.3,4),(-2,.3,4)],[(0,1,2,3)],wm.m); keyval(wm.m,'T',(1-ss(0,17,f))**2)
    # mur du fond + ventilateur
    R=1.12; cz=1.3; th=np.linspace(0,2*np.pi,97)[:-1]; n=len(th)
    def ring(r0,r1,y0,y1): return np.r_[np.c_[r0*np.cos(th),0*th+y0,cz+r0*np.sin(th)],np.c_[r1*np.cos(th),0*th+y1,cz+r1*np.sin(th)]]
    q=np.array([(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    wall=M('mur').set((.035,.04,.048),.8,.35)
    mesh('mur',ring(R,6,L,L),q,wall.m); mesh('tube',ring(R,R,L-.08,L+1.2),q,wall.m,smooth=True); mesh('col',ring(R,R+.1,L-.08,L-.08),q,simple('col',(.25,.27,.3),1,.25)); mesh('col2',ring(R+.1,R+.1,L-.08,L),q,wall.m)
    bt=[2*np.pi*i/16 for i in range(16)]; boxes('boulons',[((R+.05)*np.cos(t),L-.1,cz+(R+.05)*np.sin(t)) for t in bt],[(.035,.03,.035)]*16,simple('b',(.4,.4,.42),1,.3))
    bl=M('pale'); nz=bl.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=6; nz.inputs['Detail'].default_value=8; bl.set((.10,.115,.13),1,bl.math('ADD',bl.math('MULTIPLY',nz.outputs[0],.3),.2))
    V=[];F=[]; nr,nw=26,9
    for k in range(9):
        b=len(V); 
        for i in range(nr):
            u=i/(nr-1); rr=lerp(.24,R-.03,u); mid=2*np.pi*k/9+1.05*u; w=lerp(.52,.36,u)
            for j in range(nw):
                v=j/(nw-1)-.5; ang=mid+v*w; V.append((rr*np.cos(ang),v*rr*w*.62+.05*np.cos(v*3),rr*np.sin(ang)))
        for i in range(nr-1):
            for j in range(nw-1): F.append((b+i*nw+j,b+i*nw+j+1,b+(i+1)*nw+j+1,b+(i+1)*nw+j))
    fan=mesh('fan',V,F,bl.m,smooth=True); so=fan.modifiers.new('s','SOLIDIFY'); so.thickness=.012
    # moyeu bombe
    hv=[];ph=np.linspace(0,np.pi/2,10)
    for p in ph: hv+= [(.27*np.cos(p)*np.cos(t),-.12-.10*np.sin(p),.27*np.cos(p)*np.sin(t)) for t in th]
    hq=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(9) for j in range(n)]
    hub=mesh('hub',hv,hq,simple('hub',(.05,.055,.06),1,.22),smooth=True); skirt=mesh('jupe',np.r_[np.c_[.27*np.cos(th),0*th-.12,.27*np.sin(th)],np.c_[.27*np.cos(th),0*th+.3,.27*np.sin(th)]],q,simple('hub2',(.05,.055,.06),1,.3),smooth=True)
    for o in (hub,skirt): o.parent=fan
    fan.location=(0,L+.25,cz); w=curve([(0,15),(110,13),(165,4.5),(400,2.4)],N)[:,0]; ang=np.cumsum(w)/24
    for i,x in enumerate(ang): fan.rotation_euler=(0,-x,0); fan.keyframe_insert('rotation_euler',frame=i-1)
    bk=M('fond'); g=bk.n('ShaderNodeNewGeometry'); vd=bk.n('ShaderNodeVectorMath',operation='DISTANCE'); bk.l(g.outputs['Position'],vd.inputs[0]); vd.inputs[1].default_value=(0,L+1.2,cz)
    bk.set((0,0,0),0,1,bk.ramp(vd.outputs['Value'],[(0,(.75,.9,1)),(.55,(.22,.5,1)),(1,(.05,.18,.6))]),bk.ramp(vd.outputs['Value'],[(0,(1,1,1)),(.6,(.35,.35,.35)),(1,(.12,.12,.12))]))
    mm=bk.math('MULTIPLY',bk.b.inputs['Emission Strength'].links[0].from_socket,3.4); bk.l(mm,bk.b.inputs['Emission Strength']); mesh('fond',[(-3,L+1.2,-2),(3,L+1.2,-2),(3,L+1.2,5),(-3,L+1.2,5)],[(0,1,2,3)],bk.m)
    boxes('croix',[(0,L+.8,cz),(0,L+.8,cz)],[(2.4,.08,.07),(.07,.08,2.4)],dk)
    area((-1.2,L-2.6,2.3),(0,L,1.3),.9,26,(.5,.75,1)); area((1.7,L-1.7,.4),(0,L,1.3),.5,10,(1,.6,.3))
    k=curve([(0,-2.4),(14,-2.3),(50,2.5),(95,14),(140,26.5),(170,30.6),(190,31.75)],N)[:,0]
    z=curve([(0,1.35),(40,1.2),(80,.75),(120,.85),(165,cz),(300,cz)],N)[:,0]
    pos=np.c_[.0*f+.12*np.sin(f/38)*(1-ss(130,175,f)),k,z]; e=ss(100,170,f); aim=np.c_[0*f,np.where(k<26,k+8,L+0*k),lerp(z+lerp(0,.12,ss(20,60,f)),cz,e)]
    aim[:,1]=np.maximum(aim[:,1],lerp(k+8,L+0*k,e)); 
    sh=.004
    camera(pos,aim,curve([(0,28),(50,22),(120,22),(190,27)],N)[:,0],2.2,np.maximum(1.8,np.minimum(L-k,curve([(0,2.5),(50,5),(110,9),(300,9)],N)[:,0])),roll=.05*np.sin(f/45)*(1-ss(140,185,f)),shake=sh)
    # indices globaux
    s.frame_start=0
    return None
