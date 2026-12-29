import sys,os,time,importlib
import bpy
name=sys.argv[1]; mode=sys.argv[2]
ICI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,ICI)
for d in ('stills','exr'): os.makedirs(os.path.join(ICI,d),exist_ok=True)
m=importlib.import_module(name); upd=m.build(); s=bpy.context.scene
if mode=='still':
    out=os.path.join(ICI,'stills'); fr=[int(x) for x in sys.argv[3].split(',')]
    if len(sys.argv)>4: s.render.resolution_percentage=int(sys.argv[4])
else:
    out=os.path.join(ICI,'exr'); a,b=m.RANGE; fr=range(a,b); 
    if len(sys.argv)>3: step=int(sys.argv[3]); fr=[f for f in range(a,b) if (f-a)%step==int(sys.argv[4])]
t_end=time.time()+float(os.environ.get('TMAX','1e9'))
for f in fr:
    p=f'{out}/{name}_{f:04d}.exr'
    if mode!='still' and os.path.exists(p): continue
    if time.time()>t_end: break
    t=time.time(); s.frame_set(f-m.RANGE[0])
    if upd: upd(f-m.RANGE[0])
    s.render.filepath=p[:-4]+'_tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(p[:-4]+'_tmp.exr',p)
    print(f'@@ {name} {f} {time.time()-t:.1f}s',flush=True)
