from common import *
from s4 import molten
RANGE=(385,583); N=198
P=1.6; TX,TY=0.,4.8
def build():
    s=reset(8,3); s.render.resolution_percentage=84; s.render.motion_blur_shutter=.4; world((.012,.02,.045),.5); mist(4,120)
    r=np.random.RandomState(11); f=np.arange(-1,N+2)
    SY=-15.
    # sol PCB
    pcb=M('pcb'); g=pcb.n('ShaderNodeNewGeometry'); br=pcb.n('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=5.; pcb.l(g.outputs['Position'],br.inputs[0])
    nz=pcb.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.5; nz.inputs['Detail'].default_value=8; pcb.l(g.outputs['Position'],nz.inputs[0])
    pcb.set((.006,.014,.016),.2,pcb.ramp(nz.outputs[0],[(.3,(.12,)*3),(.7,(.34,)*3)]),spec=.7)
    boxes('boitier',[(0,4,-.6)],[(29.4,41,1.2)],pcb.m); boxes('bord',[(sx*14.9,4,-.52) for sx in(-1,1)]+[(0,4+sy*20.7,-.52) for sy in(-1,1)],[(.9,42.3,1.3)]*2+[(29.4,.9,1.3)]*2,simple('epoxy',(.02,.021,.024),0,.42)); mesh('carte',[(-160,-140,-1.3),(160,-140,-1.3),(160,200,-1.3),(-160,200,-1.3)],[(0,1,2,3)],pcb.m)
    # pistes: distance parcourue depuis la source
    C=[];S=[];D=[]; q=.2; hw=.085
    ix=range(-8,9); iy=range(-9,15)
    def dist(x,y): return abs(y-SY)+abs(x)*1.25 if True else 0
    def add(x,y,sx,sy,z=.02): C.append((x,y,z/2)); S.append((sx,sy,z)); D.append(dist(x,y))
    for i in ix:
        x=i*P
        for k in np.arange(-15.,22.6,q): add(x,k+q/2,hw*2,q+.001)
        for off in (.27,-.27):
            y0=r.uniform(-15,30)
            for _ in range(5):
                y0=r.uniform(-15,17); 
                for k in np.arange(y0,y0+r.uniform(1.5,6),q): add(x+off,k,.035,q+.001,.012)
    for j in iy:
        y=j*P
        for k in np.arange(8*-P,8*P,q):
            if abs(k+q/2)>hw: add(k+q/2,y,q+.001,hw*1.3,.018)
    LC=[];LS=[]
    def leg(x,y,dx,dy):
        LC.extend([(x+dx*.5,y+dy*.5,-.45),(x+dx*1.05,y+dy*1.05,-.85),(x+dx*1.7,y+dy*1.7,-1.2)])
        w=.62; LS.extend([(1.2 if dx else w,1.2 if dy else w,.16),(.16 if dx else w,.16 if dy else w,.85),(1.4 if dx else w,1.4 if dy else w,.12)])
        n=r.randint(40,150); px,py=x+dx*2.3,y+dy*2.3; ddx,ddy=dx,dy
        turn=r.randint(8,60); 
        for k in range(n):
            C.append((px,py,-1.27)); S.append((.52 if ddx else .2,.52 if ddy else .2,.05)); D.append(46+k*.5)
            if k==turn:
                s_=r.choice([-1,1]); ddx,ddy=(0,s_) if dx else (s_,0)
            if k==turn+r.randint(5,30): ddx,ddy=dx,dy
            px+=ddx*.5; py+=ddy*.5
    for k in range(25):
        for sd in(-1,1): leg(sd*15.3,4+(k-12)*1.62,sd,0)
    for k in range(17):
        for sd in(-1,1): leg((k-8)*1.62,4+sd*21.1,0,sd)
    boxes('pattes_puce',LC,LS,simple('or2',(.85,.50,.15),1,.3,(1,.45,.1),.22,mis=False))
    cc=[];cs=[]
    while len(cc)<90:
        x,y=r.uniform(-75,75),r.uniform(-45,95)
        if abs(x)<21 and abs(y-4)<27: continue
        h=r.choice([.5,.8,1.4,3.2]); a_=r.uniform(1.2,6); cc.append((x,y,-1.3+h/2)); cs.append((a_,a_*r.choice([.5,1,1.6]),h))
    boxes('composants',cc,cs,simple('comp',(.022,.024,.028),.2,.35))
    tr=M('piste'); T=tr.val('T'); W=tr.val('W'); G=tr.val('G'); d=tr.attr('d').outputs['Fac']
    col,st=molten(tr,9.,W); beh=tr.math('SUBTRACT',T,d); on=tr.math('GREATER_THAN',beh,0.)
    hot=tr.math('POWER',2.718,tr.math('MULTIPLY',beh,-.42)); hot=tr.math('MULTIPLY',hot,on)
    strg=tr.math('ADD',tr.math('MULTIPLY',tr.math('MULTIPLY',hot,st),5.),tr.math('MULTIPLY',tr.math('MULTIPLY',on,st),G))
    tr.set((.55,.30,.09),1,.3,col,strg)
    boxes('pistes',C,S,tr.m,{'d':D})
    fr=curve([(0,3.2),(40,8.5),(72,17),(98,40),(112,56),(135,105),(400,106)],N)[:,0]
    keyval(tr.m,'T',fr); keyval(tr.m,'W',f/24*1.5)
    out=ss(136,166,f); keyval(tr.m,'G',lerp(.75,2.1,ss(75,110,f))*(1-ss(134,158,f)))
    # immeubles / composants
    bc=[];bs=[];ba=[];pc=[];ps=[];rc=[];rs=[]
    for i in range(-8,8):
        for j in range(-9,14):
            cx=(i+.5)*P; cy=(j+.5)*P
            if abs(cx-TX)<2 and abs(cy-TY)<2: continue
            dd=math.hypot(cx,(cy-TY)); hb=1.1+3.2*math.exp(-(dd/8.)**2)
            if cy<-9: hb*=.55
            kind=r.rand(); m=.98
            if kind<.62: lots=[(0,0,m,m)]
            elif kind<.82: lots=[(-.26,0,.44,m),(.26,0,.44,m)]
            else: lots=[(a,b,.44,.44) for a in(-.26,.26) for b in(-.26,.26)]
            for (ox,oy,sx,sy) in lots:
                h=max(.18,hb*r.uniform(.25,1.25)) if r.rand()>.16 else r.uniform(.1,.25)
                x,y=cx+ox,cy+oy; bc.append((x,y,h/2+.04)); bs.append((sx,sy,h)); ba.append(r.rand())
                if h>1.2 and r.rand()<.5: h2=h*r.uniform(.15,.35); bc.append((x,y,h+h2/2+.04)); bs.append((sx*.62,sy*.62,h2)); ba.append(r.rand()); h+=h2
                if r.rand()<.6:
                    nf=6
                    for k in range(nf): rc.append((x,y+(k-(nf-1)/2)*sy*.13,h+.075)); rs.append((sx*.55,.025,.07))
                # pattes dorees
                for k in range(int(sx/.09)):
                    xx=x-sx/2+.05+k*.09
                    for e in (-1,1): pc.append((xx,y+e*(sy/2+.025),.035)); ps.append((.035,.09,.03))
                for k in range(int(sy/.09)):
                    yy=y-sy/2+.05+k*.09
                    for e in (-1,1): pc.append((x+e*(sx/2+.025),yy,.035)); ps.append((.09,.035,.03))
    tower=[((TX,TY,2.2),(2.3,2.3,4.4)),((TX,TY,6.2),(1.7,1.7,4.)),((TX,TY,9.3),(1.15,1.15,2.6)),((TX,TY,11.6),(.06,.06,2.4))]
    for c_,s_ in tower: bc.append(c_); bs.append(s_); ba.append(.5)
    b=M('immeuble'); g=b.n('ShaderNodeNewGeometry'); sp=b.n('ShaderNodeSeparateXYZ'); b.l(g.outputs['Position'],sp.inputs[0]); sn=b.n('ShaderNodeSeparateXYZ'); b.l(g.outputs['True Normal'],sn.inputs[0])
    A=b.attr('rnd').outputs['Fac']; ax=b.math('GREATER_THAN',b.math('ABSOLUTE',sn.outputs[0]),.5); top=b.math('GREATER_THAN',sn.outputs[2],.5)
    u=b.math('ADD',b.math('MULTIPLY',ax,sp.outputs[1]),b.math('MULTIPLY',b.math('SUBTRACT',1,ax),sp.outputs[0])); 
    ws=b.math('ADD',b.math('MULTIPLY',b.math('GREATER_THAN',A,.6),7.),11.)
    uu=b.math('MULTIPLY',u,ws); vv=b.math('MULTIPLY',sp.outputs[2],9.5)
    fu,fv=b.math('FRACT',uu),b.math('FRACT',vv)
    win=b.math('MULTIPLY',b.math('MULTIPLY',b.math('GREATER_THAN',fu,.24),b.math('LESS_THAN',fu,.80)),b.math('MULTIPLY',b.math('GREATER_THAN',fv,.26),b.math('LESS_THAN',fv,.80)))
    cv=b.n('ShaderNodeCombineXYZ'); b.l(b.math('FLOOR',uu),cv.inputs[0]); b.l(b.math('FLOOR',vv),cv.inputs[1]); b.l(b.math('ADD',b.math('MULTIPLY',A,97.),b.math('MULTIPLY',ax,13.)),cv.inputs[2])
    wn=b.n('ShaderNodeTexWhiteNoise',noise_dimensions='3D'); b.l(cv.outputs[0],wn.inputs[0]); h=wn.outputs[0]; sc=b.n('ShaderNodeSeparateColor'); b.l(wn.outputs[1],sc.inputs[0])
    lit=b.math('GREATER_THAN',h,b.math('ADD',.52,b.math('MULTIPLY',A,.25)))
    T=b.val('T'); OFF=b.val('OFF')
    dd=b.math('ADD',b.math('ABSOLUTE',b.math('SUBTRACT',sp.outputs[1],SY)),b.math('MULTIPLY',b.math('ABSOLUTE',sp.outputs[0]),1.25)); arr=b.math('ADD',b.math('ADD',dd,b.math('MULTIPLY',sp.outputs[2],.8)),b.math('MULTIPLY',sc.outputs[1],4.))
    on=b.math('GREATER_THAN',T,arr)
    vd=b.n('ShaderNodeVectorMath',operation='DISTANCE'); cb=b.n('ShaderNodeCombineXYZ'); b.l(sp.outputs[0],cb.inputs[0]); b.l(sp.outputs[1],cb.inputs[1]); vd.inputs[1].default_value=(TX,TY,0); b.l(cb.outputs[0],vd.inputs[0])
    keep=b.math('LESS_THAN',b.math('ADD',b.math('ADD',vd.outputs['Value'],b.math('MULTIPLY',sp.outputs[2],.25)),b.math('MULTIPLY',sc.outputs[2],3.5)),OFF)
    E=b.math('MULTIPLY',b.math('MULTIPLY',b.math('MULTIPLY',win,lit),b.math('MULTIPLY',on,keep)),b.math('SUBTRACT',1,top))
    b.set(b.ramp(win,[(0,(.022,.023,.027)),(1,(.006,.008,.012))]),.35,b.ramp(win,[(0,(.42,)*3),(1,(.10,)*3)]),b.ramp(sc.outputs[0],[(0,(1,.50,.16)),(.5,(1,.70,.36)),(.80,(.62,.82,1)),(.95,(1,.28,.06))],'CONSTANT'),b.math('MULTIPLY',E,b.math('ADD',1.6,b.math('MULTIPLY',sc.outputs[1],3.6)))).nomis()
    boxes('ville',bc,bs,b.m,{'rnd':ba}); keyval(b.m,'T',fr+1.); keyval(b.m,'OFF',curve([(0,99),(130,36),(136,28),(160,3.),(168,-6),(400,-6)],N)[:,0])
    gold=simple('or',(.75,.42,.12),1,.28); boxes('pattes',pc,ps,gold); boxes('ailettes',rc,rs,simple('alu',(.12,.125,.135),1,.35))
    # derniere fenetre, face camera
    wz=7.15; fy=TY-.85
    lw=M('derniere'); e=lw.val('E'); lw.set((0,0,0),0,1,(.93,.96,1.),e); boxes('fen',[(TX,fy-.004,wz)],[(.045,.008,.62)],lw.m); keyval(lw.m,'E',lerp(0.,2.6,ss(100,130,f))*(1+0*f))
    area((-46,10,38),(0,4,0),26,24000,(.32,.5,1)); area((20,52,22),(0,4,2),20,16000,(.35,.52,1)); area((9,-13,4),(0,-4,0),4,60,(1,.55,.25))
    # camera: au ras de la piste, puis envol, puis la derniere fenetre
    keys=[(0, .0,-12.12,.075, 0,-11.98,.0, 24),(14,0,-12.6,.20, 0,-10.9,.02, 24),(40,.0,-9.6,.34, 0,-5.,.35, 23),(70,.02,-5.6,.85, 0,1.,1.5, 22),(92,-3.,-14,12, 0,3,2.0, 23),(116,-9.5,-37,33, 0,3.5,-.5, 25),(134,-10.5,-40,35, 0,3.7,-.3, 26),(160,-2.2,-13,13., 0,TY,6.2, 32),(177,0,-1.4,wz, 0,TY,wz, 36),(190,0,fy-1.02,wz, 0,TY,wz, 40),(198,0,fy-.275,wz, 0,TY,wz, 46)]
    k=curve(keys,N); 
    from scipy.ndimage import gaussian_filter1d as gf
    ks=gf(k,3.2,axis=0,mode='nearest'); w=np.minimum(ss(0,8,f),1-ss(182,196,f))[:,None]; k=lerp(k,ks,w)
    pos=k[:,:3]; aim=k[:,3:6]; dst=np.linalg.norm(aim-pos,axis=1)
    camera(pos,aim,k[:,6],curve([(0,2.8)],N) if 0 else 2.2,np.where(f<40,np.minimum(dst,np.maximum(.15,dst*.8)),dst),roll=.07*np.sin(f/30)*(1-ss(130,165,f)),shake=.003,seed=9)
