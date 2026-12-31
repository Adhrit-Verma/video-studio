"""Story scene template: the filmed person flies a carpet over a desert, in a 3D pagdi that follows their head. Guide: references/face-cam.md

    blender -b -P blender_carpet.py -- <costume dir> <shot_track.json> <out dir> <first> <end> <step> <percent> [flight.json]

Look first (0 150 45 50 renders four half-size frames in ~15 s), then render everything (0 150 1 100: ~1 s a frame on a laptop RTX 4050).
The costume PNGs and the track come from facecam.py. Blender 5.2 tested. Output: JPG frames, no sound.
flight.json overrides the path, each a list of [second, value]: up, side (metres), roll (radians), near (camera distance). Time them to
what the person's hands and words do: rise with a raised hand, dip before a jump. The built-in path is the approved 5-second one.
To make another world, keep the person, pagdi and camera code and replace the desert, palace and carpet blocks."""
import bpy,sys,json,math,os,numpy as np
from mathutils import Vector,Matrix,Euler
A_=sys.argv[sys.argv.index('--')+1:]; C,T,O,a0,a1,step,pct=A_[:7]; FL=json.load(open(A_[7])) if len(A_)>7 else {}; T=json.load(open(T)); a0,a1,step,pct=int(a0),int(a1),int(step),int(pct); n=len(T); os.makedirs(O,exist_ok=True); R=np.random.default_rng(3)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def smooth(v,k=9): w=np.hanning(k+2)[1:-1]; w/=w.sum(); return np.convolve(np.pad(np.asarray(v,float),k//2,'edge'),w,'valid')
def nodes(m): m.use_nodes=True; t=m.node_tree; t.nodes.clear(); return t
def add(t,k,**v):
    x=t.nodes.new(k)
    for q,w in v.items(): setattr(x,q,w)
    return x
def mat(name,col,rough=.7,metal=0,img=None,bump=None,sheen=0):
    m=bpy.data.materials.new(name); t=nodes(m); b=add(t,'ShaderNodeBsdfPrincipled'); o=add(t,'ShaderNodeOutputMaterial'); t.links.new(b.outputs[0],o.inputs[0]); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Base Color'].default_value=(*col,1)
    if img: i=add(t,'ShaderNodeTexImage'); i.image=img; t.links.new(i.outputs[0],b.inputs['Base Color'])
    return m
def grid(name,X,Y,Z,m,wrap=False,uv=True):
    h,w=X.shape; v=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(h*w).reshape(h,w); q=np.roll(i,-1,1) if wrap else i[:,1:]; p=i if wrap else i[:,:-1]; f=np.stack([p[:-1],q[:-1],q[1:],p[1:]],-1).reshape(-1,4)
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if uv:
        U=np.stack(np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h)),-1).reshape(-1,2); l=me.uv_layers.new(); l.data.foreach_set('uv',U[f.ravel()].ravel().astype(np.float32))
    me.materials.append(m); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
def setz(o,X,Y,Z): o.data.vertices.foreach_set('co',np.stack([X,Y,Z],-1).ravel()); o.data.update()
def image(a,name):
    h,w=a.shape[:2]; i=bpy.data.images.new(name,w,h); i.pixels.foreach_set(np.dstack([a,np.ones((h,w))])[::-1].astype(np.float32).ravel()); i.pack(); return i
# --- desert
def dune(x,y):
    def r(p,s=.72): f=p-np.floor(p); return np.where(f<s,ss(0,s,f)**1.15,1-ss(s,1,f)**.9)
    A=.75+.25*np.sin(x*.013+y*.006+1); h=7.5*A*r(y*.021+.55*np.sin(x*.019+.7)+.22*np.sin(x*.047+2)+.1*np.sin(y*.03)); return h+2.3*r(y*.062+x*.018+.5*np.sin(x*.041+1.3))*(.4+.6*np.sin(x*.02+y*.015)**2)+.02*np.maximum(y-60,0)*r(y*.0065+.4*np.sin(x*.006))
s=np.linspace(-1,1,760); xs=90*s+330*s**3; ys=np.concatenate([np.linspace(-125,150,900),150+np.geomspace(1,650,240)]); X,Y=np.meshgrid(xs,ys); Z=dune(X,Y)
HAZE=(.93,.55,.30)
sand=bpy.data.materials.new('sand'); t=nodes(sand); b=add(t,'ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(.82,.44,.19,1); b.inputs['Roughness'].default_value=.95
tc=add(t,'ShaderNodeTexCoord'); wv=add(t,'ShaderNodeTexWave',wave_type='BANDS',bands_direction='Y'); wv.inputs['Scale'].default_value=1.1; wv.inputs['Distortion'].default_value=5; wv.inputs['Detail'].default_value=2; wv.inputs['Detail Scale'].default_value=.35; t.links.new(tc.outputs['Object'],wv.inputs['Vector'])
bp=add(t,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.12; t.links.new(wv.outputs['Fac'],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
cd=add(t,'ShaderNodeCameraData'); mr=add(t,'ShaderNodeMapRange'); mr.inputs[1].default_value=25; mr.inputs[2].default_value=420; mr.interpolation_type='SMOOTHERSTEP'; mr.inputs[4].default_value=.9; t.links.new(cd.outputs['View Distance'],mr.inputs[0]); em=add(t,'ShaderNodeEmission'); em.inputs[0].default_value=(*HAZE,1); mx=add(t,'ShaderNodeMixShader'); o=add(t,'ShaderNodeOutputMaterial'); t.links.new(mr.outputs[0],mx.inputs[0]); t.links.new(b.outputs[0],mx.inputs[1]); t.links.new(em.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
grid('dunes',X,Y,Z,sand,uv=False)
# --- a made-up palace far away
pal=bpy.data.materials.new('palace'); t=nodes(pal); e=add(t,'ShaderNodeEmission'); e.inputs[0].default_value=(.60,.29,.22,1); o=add(t,'ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0])
def lathe(x,y,z,prof):
    r=np.array([p[0] for p in prof])[:,None]; h=np.array([p[1] for p in prof])[:,None]; th=np.linspace(0,2*np.pi,28,endpoint=False)[None]; grid('p',x+r*np.cos(th),y+r*np.sin(th),z+h+0*th,pal,wrap=True,uv=False)
dome=[(1,0),(1.12,.25),(1.15,.55),(1.0,.95),(.7,1.3),(.36,1.6),(.12,1.85),(.04,2.1),(.0,2.6)]
for x,w,h in [(-92,9,26),(-112,4,40),(-74,4,36),(-124,6,18),(-60,6,17),(-102,3,30),(-83,3,31)]: lathe(x,300,8,[(w,0),(w,h)]+[(w*q,h+w*k) for q,k in dome])
# --- sky and light
w=bpy.data.worlds.new('w'); sc.world=w; t=nodes(w); tc=add(t,'ShaderNodeTexCoord'); sx=add(t,'ShaderNodeSeparateXYZ'); cr=add(t,'ShaderNodeValToRGB'); bg=add(t,'ShaderNodeBackground'); o=add(t,'ShaderNodeOutputWorld'); t.links.new(tc.outputs['Generated'],sx.inputs[0]); t.links.new(sx.outputs[2],cr.inputs[0]); el=cr.color_ramp.elements; el[0].position=0; el[0].color=(*HAZE,1); el[1].position=.62; el[1].color=(.10,.17,.40,1)
for p,c in ((.07,(.95,.50,.27)),(.20,(.66,.33,.33)),(.36,(.30,.25,.42))): q=el.new(p); q.color=(*c,1)
t.links.new(cr.outputs[0],bg.inputs[0]); t.links.new(bg.outputs[0],o.inputs[0])
SD=Vector((.55,.80,.16)).normalized()
def light(k,e,col,**v): l=bpy.data.lights.new(k,k); l.energy=e; l.color=col; [setattr(l,q,z) for q,z in v.items()]; o=bpy.data.objects.new(k,l); sc.collection.objects.link(o); return o
sun=light('SUN',6.2,(1,.72,.44),angle=.02); sun.rotation_euler=Vector((.86,.22,.42)).to_track_quat('Z','Y').to_euler()
gl=bpy.data.materials.new('sun'); t=nodes(gl); tc=add(t,'ShaderNodeTexCoord'); gr=add(t,'ShaderNodeTexGradient',gradient_type='SPHERICAL'); mp=add(t,'ShaderNodeMapping',vector_type='POINT'); mp.inputs[1].default_value=(-1,-1,0); mp.inputs[3].default_value=(2,2,1); t.links.new(tc.outputs['UV'],mp.inputs[0]); t.links.new(mp.outputs[0],gr.inputs[0]); cr=add(t,'ShaderNodeValToRGB'); cr.color_ramp.elements[1].position=.84; cr.color_ramp.elements[1].color=(1,1,1,1); q=cr.color_ramp.elements.new(.80); q.color=(.42,.42,.42,1); q=cr.color_ramp.elements.new(.4); q.color=(.09,.09,.09,1); t.links.new(gr.outputs[1],cr.inputs[0]); e=add(t,'ShaderNodeEmission'); e.inputs[0].default_value=(1,.80,.50,1); e.inputs[1].default_value=1.15; tr=add(t,'ShaderNodeBsdfTransparent'); mx=add(t,'ShaderNodeMixShader'); o=add(t,'ShaderNodeOutputMaterial'); t.links.new(cr.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); gl.surface_render_method='BLENDED'
u=np.array([[-1,1],[-1,1]],float)*150; disc=grid('sundisc',u,0*u,np.array([[-1,-1],[1,1]],float)*150,gl); disc.visible_shadow=False
# --- carpet
W,H=1200,900; yy,xx=np.mgrid[0:H,0:W]; dx=np.minimum(xx,W-1-xx); dy=np.minimum(yy,H-1-yy); d=np.minimum(dx,dy); RED,NAVY,GOLD,CREAM=[np.array(c) for c in ((.42,.012,.02),(.012,.03,.13),(.72,.36,.05),(.80,.62,.38))]
im=np.tile(RED,(H,W,1)); cx,cy=abs(xx-W/2),abs(yy-H/2); lat=(np.abs((xx+yy)%84-42)<4)|(np.abs((xx-yy)%84-42)<4); im[lat]=RED*.45; fl=np.hypot((xx+yy)%84-42,(xx-yy)%84-42)<9; im[fl]=GOLD
med=cx/330+cy/230+.05*np.cos(np.arctan2(cy,cx)*12); im[med<1.0]=GOLD; im[med<.95]=NAVY; im[(med<.72)]=CREAM; im[med<.68]=RED; im[(med<.40)]=GOLD; im[med<.35]=NAVY; im[(med<.95)&(med>.72)&(np.sin(np.arctan2(cy,cx)*24)>.55)]=GOLD
im[d<150]=GOLD; im[d<142]=NAVY; k=np.where(dx<dy,yy,xx); z=np.abs((k%72)-36)/36; e=np.abs(d-88)/40; im[(d<142)&(z+e<.85)]=GOLD; im[(d<142)&(z+e<.55)]=RED; im[d<36]=GOLD; im[d<28]=RED; im[(d<28)&((k//18)%2==0)]=CREAM; im=im*(1+.10*R.standard_normal((H,W,1)))*(1-.10*((yy//3)%2))[...,None]
cu,cv=np.meshgrid(np.linspace(-1.12,1.12,90),np.linspace(-.62,.95,70)); carpet=grid('carpet',cu,cv,0*cu,mat('carpet',(1,1,1),.9,img=image(np.clip(im,0,1),'carpet'))); so=carpet.modifiers.new('t','SOLIDIFY'); so.thickness=.022
gold=mat('gold',(.86,.50,.10),.32,.9); fr=mat('fringe',(.80,.55,.22),.8); TX=np.linspace(-1.11,1.11,150); NT=len(TX)
tas=[grid('tas',*[np.zeros((6,5))]*3,fr,wrap=True,uv=False) for _ in TX]
def wave(x,y,f): t=f/30; return .045*np.sin(2.6*y+1.3*x-t*7.5)+.030*np.sin(4.1*x+1.5*y+t*6.1)+.16*ss(.62,1.2,np.abs(x))*(1+.35*np.sin(t*8+np.sign(x)*1.1+2*y))+.05*ss(-.45,-.8,y)*np.sin(3*x-t*8)
# --- cushion that also hides where the webcam picture ends
def stripes():
    yy,xx=np.mgrid[0:300,0:1200]; im=np.tile(np.array((.50,.10,.012)),(300,1200,1)); q=np.minimum(xx,1199-xx); im[(np.abs((xx+2*yy)%120-60)<5)|(np.abs((xx-2*yy)%120-60)<5)]=GOLD; im[(q>60)&(q<130)]=NAVY; im[((q>55)&(q<66))|((q>124)&(q<135))]=GOLD; im[(q<130)&(q>60)&(np.hypot(q-95,(yy%50)-25)<13)]=GOLD; return im
th=np.linspace(0,2*np.pi,48,endpoint=False)[None]; bx=np.linspace(-.66,.66,60)[:,None]; q=np.clip((np.abs(bx)-.57)/.09,0,1); br=.108*np.sqrt(np.clip(1-q**2.2*.93,0,1)); bol=grid('bolster',bx+0*th,-.27+br*np.cos(th),.118+br*np.sin(th),mat('bol',(1,1,1),.6,img=image(np.transpose(stripes(),(1,0,2)),'bol')),wrap=True)
ends=[]
for sg in (-1,1): r=np.array([.0,.030,.036,.018,.024,.042,.040,.0])[:,None]; h=np.array([0,.0,.02,.035,.045,.07,.17,.175])[:,None]; ends.append(grid('knob',sg*(.655+h*.8)+0*th,-.27+r*.8*np.cos(th),.118-h*.2+r*.8*np.sin(th),gold,wrap=True,uv=False))
# --- the person
FW=float(np.median([math.hypot(r['f']['454'][0]-r['f']['234'][0],r['f']['454'][1]-r['f']['234'][1]) for r in T])); K=.00086*255/FW; PW,PH=1920*K,1080*K; pm=bpy.data.materials.new('person'); t=nodes(pm); pi=add(t,'ShaderNodeTexImage'); pi.extension='CLIP'; e=add(t,'ShaderNodeEmission'); tr=add(t,'ShaderNodeBsdfTransparent'); mx=add(t,'ShaderNodeMixShader'); o=add(t,'ShaderNodeOutputMaterial'); t.links.new(pi.outputs[0],e.inputs[0]); t.links.new(pi.outputs[1],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); pm.surface_render_method='DITHERED'
X0=-(float(np.median([(r['p']['11'][0]+r['p']['12'][0])/2 for r in T]))-960)*K; Z0=.055; person=grid('person',np.array([[-PW/2,PW/2]]*2)+X0,np.zeros((2,2)),np.array([[0,0],[PH,PH]])+Z0,pm)
px=lambda x,y:Vector(((x-960)*K+X0,0,(1080-y)*K+Z0))
# --- pagdi: wrapped cloth, brooch, feather, loose end
rd=mat('safa',(.60,.018,.045),.62); rd2=mat('safa2',(.74,.30,.03),.55)
tv,tth=np.meshgrid(np.linspace(0,1,120),np.linspace(0,2*np.pi,260,endpoint=False),indexing='ij')
prof=np.interp(tv,[0,.05,.16,.34,.55,.74,.88,.97,1],[.93,1.03,1.16,1.27,1.24,1.02,.68,.26,0]); hh=np.interp(tv,[0,.05,.16,.34,.55,.74,.88,.97,1],[-.02,-.05,.05,.27,.54,.78,.90,.945,.95])
fold=lambda ph:np.abs(((ph)%1)-.5)*2
f1=fold(tv*6.5+.62*np.abs(np.sin((tth-np.pi*1.5)/2))*1.9+.02*np.sin(tth*5)); prof2=prof*(1+.050*(f1**.6)-.02*fold(tv*24+3*np.abs(np.sin((tth-np.pi*1.5)/2)))); low=-.20*np.sin((tth-np.pi*1.5)/2)**2*(1-ss(0,.45,tv))     # lower towards the ears, high on the forehead
TX0=prof2*np.cos(tth); TY0=prof2*np.sin(tth)*.95; TZ0=hh+low+.05*np.sin(tth+.6)*tv
turban=grid('pagdi',TX0,TY0,TZ0,rd,wrap=True,uv=False); me=turban.data; me.materials.append(rd2); idx=(((f1[:-1]+f1[1:])/2<.13)&(tv[:-1]>.05)&(tv[:-1]<.9)).ravel(); me.polygons.foreach_set('material_index',idx.astype(np.int32))
root=bpy.data.objects.new('head',None); sc.collection.objects.link(root)
jm=mat('jewel',(.02,.42,.30),.08); parts=[turban]
def ell(x,y,z,a,b,c,m):
    v,u=np.meshgrid(np.linspace(0,np.pi,18),np.linspace(0,2*np.pi,28,endpoint=False),indexing='ij'); o=grid('e',x+a*np.sin(v)*np.cos(u),y+b*np.sin(v)*np.sin(u),z+c*np.cos(v),m,wrap=True,uv=False); parts.append(o)
FY=-1.24; ell(0,FY,.33,.19,.05,.24,gold); ell(0,FY-.04,.33,.12,.05,.16,jm)
for q in range(14): an=q/14*2*np.pi; ell(.185*np.cos(an),FY-.03,.33+.235*np.sin(an),.030,.030,.030,mat('pearl',(.95,.88,.76),.25))
ell(0,FY+.02,.62,.07,.04,.09,gold)
fv,fu=np.meshgrid(np.linspace(0,1,60),np.linspace(-1,1,15),indexing='ij'); fw=.17*np.sin(np.pi*np.clip(fv*.93+.05,0,1))**.7*(1+.10*np.sin(fv*90)); feather=grid('feather',fu*fw+.25*fv**2,FY+.02+.30*fv**2+.05*np.abs(fu),.66+.95*fv-.12*np.abs(fu),mat('feather',(.93,.86,.72),.8),uv=False); parts.append(feather)
for p in parts: p.parent=root
tl,tw=np.meshgrid(np.linspace(0,1,60),np.linspace(-1,1,12),indexing='ij'); tail=grid('tail',tl,tw,0*tl,rd,uv=False); tail.modifiers.new('t','SOLIDIFY').thickness=.004
# --- camera, soft front light, dust in the air
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=33; cam.data.clip_end=2000; cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=2.4; cam.data.dof.focus_object=person
fill=light('AREA',26,(1,.80,.62),size=2.2)
dm=bpy.data.materials.new('dust'); t=nodes(dm); e=add(t,'ShaderNodeEmission'); e.inputs[0].default_value=(1,.78,.5,1); o=add(t,'ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); bpy.ops.mesh.primitive_ico_sphere_add(radius=1); dust=bpy.context.object; dust.data.materials.append(dm); D=[]; P=R.uniform((-2.4,-1.4,-1.2),(2.4,7,2.2),(70,3))
P=P[np.abs(P[:,0])>1.0]
for q in P: o=dust.copy(); o.scale=(R.uniform(.0012,.004),)*3; sc.collection.objects.link(o); D.append(o)
dust.hide_render=True
# --- the flight: rises with the raised hand, drops behind a dune, jumps the next one
fr_=np.arange(n); t_=fr_/30; trav=-13.5*t_; gz=np.array([max(dune(np.array(x),np.array(y+k)) for k in np.linspace(-9,5,15) for x in (-1.5,0,1.5)) for y in trav]); base=smooth(gz,41)+2.2; base=np.maximum(base,smooth(gz,9)+1.35)
ky=lambda pts:smooth(np.interp(t_,*zip(*pts)),19)
up=ky(FL.get('up',[(0,-1.25),(.45,.10),(.9,-.02),(1.5,.20),(2.4,.10),(2.75,-.34),(3.25,.46),(3.9,.02),(5,.06)])); side=ky(FL.get('side',[(0,-1.1),(.6,.10),(1.6,.42),(2.7,-.36),(3.4,-.10),(4.2,.30),(5,.12)])); roll=ky(FL.get('roll',[(0,-.42),(.6,.10),(1.6,.13),(2.7,-.24),(3.3,.10),(4.2,.10),(5,-.02)])); near=ky(FL.get('near',[(0,3.3),(.7,2.35),(2.6,2.55),(3.2,2.1),(4.0,2.35),(5,2.3)]))
hd=[]
for r in T:
    f=r['f']; L,Rr,top,chin=[np.array(f[k]) for k in ('234','454','10','152')]; eL,eR=np.array(f['33']),np.array(f['263']); hd.append([top[0],top[1],np.linalg.norm((Rr-L)[:2]),math.atan2(eR[1]-eL[1],eR[0]-eL[0]),math.atan2(Rr[2]-L[2],Rr[0]-L[0]),chin[0]-top[0],chin[1]-top[1]])
hd=np.array(hd); hd=np.stack([smooth(hd[:,k],5) for k in range(7)],1)
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'
sc.eevee.taa_render_samples=32; sc.view_settings.view_transform='Standard'; sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1920,1080,pct; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95
old=None
for i in range(a0,a1,step):
    y=trav[i]; M=Matrix.Translation((side[i],y,base[i]+up[i]))@Matrix.Rotation(roll[i],4,'Y'); cz=base[i]+.60+.25*up[i]; cam.matrix_world=Matrix.Translation((side[i]*.35,y-near[i],cz))@Euler((math.radians(90.5),-roll[i]*.22,0)).to_matrix().to_4x4()
    for o in (carpet,bol,person,*ends): o.matrix_world=M
    setz(carpet,cu,cv,wave(cu,cv,i))
    for j,(o,tx) in enumerate(zip(tas,TX)):
        q=np.linspace(0,1,6)[:,None]; a=np.linspace(0,2*np.pi,5,endpoint=False)[None]; ty=-.62; z0=wave(np.array(tx),np.array(ty),i); sw=.05*np.sin(i/30*9+tx*4); rr=.0052*(.7+q); setz(o,tx+rr*np.cos(a)+sw*q**2*.5,ty-.02-.06*q+rr*np.sin(a),z0-.085*q+0*a); o.matrix_world=M
    im=bpy.data.images.load(f'{C}/{i:04d}.png'); pi.image=im
    if old: bpy.data.images.remove(old)
    old=im
    x,yy_,w,ro,yaw,cxx,cyy=hd[i]; w=max(w,.84*FW); upv=np.array([-cxx,-cyy]); upv/=np.linalg.norm(upv); s_=w*.50*K; c=px(x,yy_); L=M.inverted()@cam.matrix_world.translation; d=s_*.30; k=d/abs(L.y); c=c+(L-c)*k; s2=s_*(1-k)*1.17
    root.matrix_world=M@Matrix.Translation(c)@Matrix.Rotation(math.atan2(-upv[0],-upv[1])*-1*0+ro,4,'Y')@Matrix.Rotation(-yaw*.9,4,'Z')@Matrix.Rotation(math.radians(9),4,'X')@Matrix.Scale(s2,4)
    tt=i/30; ln=tl*3.4; setz(tail,.95+ln*.92+.0*tw,.55+.20*tl+.26*tl*np.sin(ln*1.9-tt*10),.18+tw*(.17+.10*tl)-ln*.10+.24*tl*np.sin(ln*1.5-tt*9+.8)); tail.matrix_world=root.matrix_world
    disc.matrix_world=Matrix.Translation(cam.matrix_world.translation+SD*900+Vector((-250,0,-35)))
    fill.matrix_world=Matrix.Translation((side[i]-1.2,y-near[i]+.1,cz+.9))@(Vector((-.5,-1,.35)).to_track_quat('Z','Y').to_matrix().to_4x4())
    for o,q in zip(D,P): o.location=(q[0]+side[i]*.3,y-near[i]+.5+((q[1]+tt*5.5)%8),cz+q[2]+.1*math.sin(tt*3+q[0]*5))
    sc.render.filepath=f'{O}/{i:04d}.jpg'; bpy.ops.render.render(write_still=True)
