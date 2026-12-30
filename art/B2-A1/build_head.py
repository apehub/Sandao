"""Blender 5.2: blender -b --factory-startup --python build_head.py . Run in a new scene. Outputs beside script."""
import bpy as B, bmesh, math, pathlib, sys
from math import cos,sin,pi,exp,sqrt
from mathutils import Vector
D=pathlib.Path(__file__).resolve().parent
if B.data.filepath: raise RuntimeError('Run with factory startup in a fresh Blender process')
B.ops.wm.read_factory_settings(use_empty=True)
s=B.context.scene;s.name='B2-A1 | Young master';s.unit_settings.system='METRIC';s.render.fps=24
C=B.data.collections.new('01 | Base anatomy');s.collection.children.link(C)
G=B.data.collections.new('02 | Brow and eye guides · 03');s.collection.children.link(G);G.hide_render=True
# Design space: 1 unit = 1 mm. Screen y increases down; Blender forward is -Y.
def xyz(x,y,h):return (x*.001,(y-410)*.001,(375-h)*.001)
def mat(name,rgb,flat=False):
 m=B.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb,1);nt=m.node_tree;sh=nt.nodes.get('Principled BSDF');sh.inputs['Base Color'].default_value=(*rgb,1);sh.inputs['Roughness'].default_value=.91
 if flat:
  e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*rgb,1);nt.links.new(e.outputs[0],nt.nodes.get('Material Output').inputs[0])
 return m
skin=mat('Skin | neutral warm',(.888,.847,.784));clay=mat('Clay | shape check',(.76,.76,.76));flat=mat('Skin | unlit',(.888,.847,.784),True)
parts=[]
def mesh(name,v,f,level=1):
 me=B.data.meshes.new(name);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free();o=B.data.objects.new(name,me);C.objects.link(o);me.materials.append(skin);parts.append(o)
 for p in me.polygons:p.use_smooth=True
 sub=o.modifiers.new('Editable smoothing','SUBSURF');sub.levels=sub.render_levels=level
 return o
def faces(n,k):
 return [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]+[tuple(reversed(range(n))),tuple(range((k-1)*n,k*n))]
# height, half-width, front (excluding nose), rear, lateral jaw lift, nose projection, nasal width
rings=[(190,5,401,419,0,0,1),(193,24,381,442,0,0,1),(203,47,360,463,0,0,1),(222,64,345,479,0,0,1),(249,72,338,486,0,0,1),(273,73,336,485,0,0,1),(289,71,336,482,0,0,1),(297,70,337,480,0,1,8),(304,69,339,477,0,3,7),(311,68,340,473,0,4,6),(317,67,341,468,0,5,5.7),(322,65,342,463,0,8.5,5.4),(325,64,342,459,0,12,5.2),(327,63,343,456,.5,10,5.7),(330,61,344,451,1,5,6),(333,59,345,447,2,1,5),(338,56,346,439,4,0,1),(342,52,346.5,432,6,0,1),(345,48,346.6,426,7,0,1),(347,45,348.6,421,8,0,1),(350,41,350,416,9,0,1),(354,36,351.5,410,10,0,1),(360,27,354,399,11,0,1),(366,17,356,387,9,0,1),(370,9,357,377,5,0,1),(371,4,361,369,2,0,1)]
def point(row,a):
 h,w,front,back,lift,nose,nw=row;u=cos(a);x=w*sin(a);mid=front+(back-front)*.48
 if h>=311:
  front=340+.18*(h-311)+.002*(h-311)**2
  w,back,lift={311:(68,473,0),317:(67,468,0),322:(65.6,463,0),325:(64.4,460,0),327:(63.4,458,0),330:(61.7,454,0),333:(59.7,450,.3),338:(55.4,443,1),342:(51,436,2),345:(47,430,3),347:(44,426,3.8),350:(39.5,419,4.9),354:(33,410,6.2),360:(24,397,7.5),366:(15,384,6.4),370:(8,374,3.5),371:(4,368,1.5)}[h]
  mid=front+(back-front)*.48
 y=mid+(back-mid)*(-u) if u<0 else front+(mid-front)*(1-u*(.8+.2*u))
 if u>0:
  g=lambda p,r:exp(-((abs(x)-p)/r)**2)
  y+=u*(g(30,17)*(3.1*exp(-((h-312)/10)**2)-1.8*exp(-((h-296)/7)**2)-1.7*exp(-((h-328)/11)**2))-nose*g(0,nw)-1.6*g(0,10)*exp(-((h-344)/3.5)**2))
 return xyz(x,y,h-lift*(1-u))
n=64;v=[point(r,2*pi*j/n) for r in rings for j in range(n)];head=mesh('01 | Cranium · jaw · integrated nose',v,faces(n,len(rings)))
for name,lo,hi in [('Brow_03',289,304),('Eyes_03',304,317),('Nose_04',311,333),('Jaw_04',342,371)]:
 vg=head.vertex_groups.new(name=name);vg.add([i for i,(x,y,z) in enumerate(v) if lo<=round(375-z*1000)<=hi and y<-.025 and abs(x)<(.013 if name.startswith('Nose') else .06)],1,'REPLACE')
neck=[(317,27,382,446),(331,29,379,447),(349,27,380,445),(369,23,387,442),(397,22,393,444),(409,25,391,450),(421,33,384,458),(425,34,383,459)]
mesh('02 | Neck · collar seat',[xyz(w*sin(a),(f+b)/2-(b-f)/2*cos(a),h) for h,w,f,b in neck for a in [2*pi*j/32 for j in range(32)]],faces(32,len(neck)))
# Tilted auricle: inner bowl, helix lip, rear shell. Separate mirrored objects.
for side in [-1,1]:
 profile=[(.06,-2),(.37,-1.5),(.52,1),(.60,.2),(.7,1),(.78,4),(.9,4.4),(1,2.5),(1.02,0),(.92,-3),(.63,-6),(.1,-7)];vv=[]
 for r,d in profile:
  for j in range(24):
   a=2*pi*j/24;u=18*r*cos(a)*(1+.14*sin(a));t=19*r*sin(a);vv.append(xyz(side*(68+.61*u+.26*t+.79*d),425+.79*u+.23*t-.61*d,314-t-.24*u))
 mesh('03 | Ear '+('L' if side==1 else 'R'),vv,faces(24,len(profile)))
for side in [-1,1]:
 for label,h,x in [('Brow root',305,13),('Brow tip',293,42),('Eye center',313,29),('Eye corner',302,49)]:
  r=min(rings,key=lambda t:abs(t[0]-h));p=point(r,math.asin(side*x/r[1]));o=B.data.objects.new(label+('.L' if side==1 else '.R'),None);G.objects.link(o);o.location=(p[0],p[1]-.003,(375-h)*.001);o.empty_display_type='SPHERE';o.empty_display_size=.0016;o.show_in_front=True
G.hide_viewport=True
# Orthographic lights and inspection camera
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=True;s.cycles.max_bounces=2;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='Standard';s.world=B.data.worlds.new('Studio');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.40,.43,.46,1)
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,pos,energy):
 l=B.data.lights.new(name,'SUN');l.energy=energy;l.angle=.24;o=B.data.objects.new(name,l);s.collection.objects.link(o);o.location=pos;aim(o,(0,0,0));o.hide_set(True)
light('Key',(-4,-5,6),2.55);light('Rim',(4,3,3),1.5)
cam=B.data.cameras.new('Ortho');cam.type='ORTHO';cam.clip_start=.001;cam.ortho_scale=.275;ob=B.data.objects.new('Inspection camera',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=(0,-1,.068);aim(ob,(0,0,.068));ob.hide_set(True)
for area in B.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.clip_start=.001;sp.overlay.show_overlays=False;rv=sp.region_3d;rv.view_distance=.39;rv.view_location=(0,0,.068);rv.view_rotation=ob.rotation_euler.to_quaternion();rv.view_perspective='ORTHO'
s.render.resolution_x=s.render.resolution_y=900
for o in parts:o.select_set(True)
B.context.view_layer.objects.active=head;B.context.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=str(D/'B2-A1.blend'))
B.ops.export_scene.gltf(filepath=str(D/'B2-A1.glb'),use_selection=True,export_apply=False,export_format='GLB',export_yup=True)
# Preview duplicates are temporary, never saved into the asset.
for i,angle in enumerate([0,-90,180,-45]):
 for src in parts:
  obj=src if i==0 else src.copy()
  if i:C.objects.link(obj)
  obj.location.x=(i-1.5)*.223;obj.rotation_euler.z=math.radians(angle)
cam.ortho_scale=.892;s.render.resolution_x=1920;s.render.resolution_y=576
for name,m in [('clay',clay),('unlit',flat)]:
 for o in parts:o.data.materials[0]=m
 s.render.filepath=str(D/('B2-A1-'+name+'.png'));B.ops.render.render(write_still=True)
