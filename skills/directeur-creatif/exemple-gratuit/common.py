import os, bpy, math, numpy as np, random
from mathutils import Vector, Matrix, Quaternion
FPS=24
W,H=1280,544
def reset(samples=8, bounces=3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=0.04
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    try: c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_quality='BALANCED'; c.denoising_prefilter='FAST'
    except Exception as e: print(e)
    c.max_bounces=bounces; c.diffuse_bounces=1; c.glossy_bounces=min(3,bounces); c.transmission_bounces=2
    c.transparent_max_bounces=6; c.volume_bounces=0; c.caustics_reflective=False; c.caustics_refractive=False
    c.sample_clamp_indirect=4; c.sample_clamp_direct=0; c.blur_glossy=0.5
    s.render.resolution_x=W; s.render.resolution_y=H; s.render.fps=FPS
    s.render.use_motion_blur=True; s.render.motion_blur_shutter=0.5
    s.render.use_persistent_data=True
    s.view_settings.view_transform='Raw'
    vl=s.view_layers[0]; vl.use_pass_mist=True
    im=s.render.image_settings
    try: im.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIP'
    w=bpy.data.worlds.new('w'); s.world=w
    try: w.use_nodes=True
    except Exception: pass
    return s
def world(col,strength=1):
    w=bpy.context.scene.world
    b=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]
    b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=strength
def mist(start,depth):
    m=bpy.context.scene.world.mist_settings; m.start=start; m.depth=depth; m.falloff='LINEAR'
class M:
    "petit constructeur de materiaux"
    def __init__(s,name):
        s.m=bpy.data.materials.new(name)
        try: s.m.use_nodes=True
        except Exception: pass
        s.t=s.m.node_tree; s.N=s.t.nodes; s.b=[n for n in s.N if n.type=='BSDF_PRINCIPLED'][0]
    def n(s,typ,**k):
        x=s.N.new(typ)
        for a,v in k.items(): setattr(x,a,v)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def math(s,op,a,b=None,clamp=False):
        x=s.n('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: s.l(v,x.inputs[i])
        return x.outputs[0]
    def attr(s,name): return s.n('ShaderNodeAttribute',attribute_name=name)
    def ramp(s,fac,stops,interp='LINEAR'):
        r=s.n('ShaderNodeValToRGB'); cr=r.color_ramp; cr.interpolation=interp
        while len(cr.elements)<len(stops): cr.elements.new(0.5)
        for e,(p,c) in zip(cr.elements,stops): e.position=p; e.color=(*c,1)
        s.l(fac,r.inputs[0]); return r.outputs[0]
    def val(s,name):
        v=s.n('ShaderNodeValue'); v.name=name; v.label=name; return v.outputs[0]
    def set(s,base=None,metal=None,rough=None,emit=None,es=None,spec=None):
        for k,v in (('Base Color',base),('Metallic',metal),('Roughness',rough),('Emission Color',emit),('Emission Strength',es),('Specular IOR Level',spec)):
            if v is None: continue
            i=s.b.inputs[k]
            if isinstance(v,(int,float)): i.default_value=v
            elif isinstance(v,tuple): i.default_value=(*v,1)
            else: s.l(v,i)
        return s
    def nomis(s):
        try: s.m.cycles.emission_sampling='NONE'
        except Exception as e: print(e)
        return s
def simple(name,base=(.05,.05,.05),metal=0.,rough=.5,emit=None,es=0.,mis=True):
    x=M(name).set(base,metal,rough,emit,es if emit else None)
    if not mis: x.nomis()
    return x.m
def mesh(name,v,f,mat=None,attrs=None,smooth=False):
    v=np.asarray(v,np.float32); f=np.asarray(f,np.int32)
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
    k=f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32))
    for a,d in (attrs or {}).items():
        d=np.asarray(d,np.float32); dom='FACE' if len(d)==len(f) else 'POINT'
        at=me.attributes.new(a,'FLOAT' if d.ndim==1 else 'FLOAT_VECTOR',dom)
        at.data.foreach_set('value' if d.ndim==1 else 'vector',d.ravel())
    me.update(calc_edges=True)
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
CV=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)])/2
CF=np.array([(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def boxes(name,C,S,mat=None,attrs=None):
    C=np.asarray(C,float).reshape(-1,3); S=np.asarray(S,float).reshape(-1,3); n=len(C)
    v=(C[:,None]+CV[None]*S[:,None]).reshape(-1,3); f=(CF[None]+8*np.arange(n)[:,None,None]).reshape(-1,4)
    at={k:np.repeat(np.asarray(a),6,axis=0) for k,a in (attrs or {}).items()}
    return mesh(name,v,f,mat,at)
def text(body,size,mat,loc=(0,0,0),rot=(math.pi/2,0,0),font=os.environ.get('POLICE_TEXTE','/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'),ext=0.,bevel=0.,align='LEFT',spacing=1.):
    c=bpy.data.curves.new('txt','FONT'); c.body=body; c.size=size; c.extrude=ext; c.bevel_depth=bevel; c.bevel_resolution=3
    c.align_x=align; c.space_character=spacing
    if font and os.path.exists(font): c.font=bpy.data.fonts.load(font,check_existing=True)
    o=bpy.data.objects.new('txt',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    if mat: c.materials.append(mat)
    return o
def area(loc,target,size,power,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.color=col; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def ss(a,b,x):
    t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*t*(t*(6*t-15)+10)
def lerp(a,b,t): return a+(b-a)*t
def curve(keys,n):
    "keys: [(frame, value...)], interpolation monotone lisse"
    from scipy.interpolate import PchipInterpolator
    k=np.array(keys,float); return PchipInterpolator(k[:,0],k[:,1:],axis=0,extrapolate=False)(np.clip(np.arange(-1,n+2),k[0,0],k[-1,0]))
def camera(pos,aim,lens,fstop=None,focus=None,roll=None,up=(0,0,1),shake=0.,seed=1,sensor=36):
    "bake camera; tableaux indices -1..n+1"
    s=bpy.context.scene; cd=bpy.data.cameras.new('c'); cd.sensor_width=sensor; o=bpy.data.objects.new('c',cd)
    bpy.context.collection.objects.link(o); s.camera=o; o.rotation_mode='QUATERNION'
    cd.clip_start=.001; cd.clip_end=5000
    n=len(pos); lens=np.broadcast_to(np.asarray(lens,float).ravel(),n) 
    rs=np.random.RandomState(seed); t=np.arange(n)/FPS
    def nz(): return sum(rs.uniform(.4,1)*np.sin(2*np.pi*f*t+rs.uniform(0,6)) for f in (.35,.8,1.7,3.1))/3
    sh=[shake*nz() for _ in range(3)]; prev=None
    if fstop: cd.dof.use_dof=True; cd.dof.aperture_fstop=fstop
    for i in range(n):
        f=i-1; p=Vector(pos[i]); d=Vector(aim[i])-p
        U=Vector(up if np.ndim(up)==1 else up[i]); z=-d.normalized(); x=U.cross(z).normalized(); y=z.cross(x)
        q=Matrix((x,y,z)).transposed().to_quaternion()
        r=(roll[i] if roll is not None else 0)
        q=q@Quaternion((0,0,1),r+sh[2][i])@Quaternion((1,0,0),sh[0][i])@Quaternion((0,1,0),sh[1][i])
        if prev and q.dot(prev)<0: q.negate()
        prev=q.copy(); o.location=p; o.rotation_quaternion=q
        o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
        cd.lens=float(lens[i]); cd.keyframe_insert('lens',frame=f)
        if fstop: cd.dof.focus_distance=float(focus[i]) if focus is not None else d.length; cd.dof.keyframe_insert('focus_distance',frame=f)
    return o
def keyval(mat,name,arr):
    v=mat.node_tree.nodes[name].outputs[0]
    for i,x in enumerate(arr): v.default_value=float(x); v.keyframe_insert('default_value',frame=i-1)
