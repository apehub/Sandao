"""Blender 5.2: blender -b --factory-startup -P young_master.py . Run in a fresh process. Optional -- face for bald study."""
import bpy as b, bmesh, pathlib, sys, math
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=pathlib.Path(__file__).resolve().parent
if b.data.filepath:raise RuntimeError('Use factory startup')
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.name='Young Master | B2';s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.use_denoising=True;s.cycles.max_bounces=2;s.render.resolution_percentage=100;s.view_settings.view_transform='Standard';s.render.image_settings.file_format='PNG';s.render.film_transparent=False;b.context.preferences.filepaths.save_version=0
s.world=b.data.worlds.new('Porcelain');s.world.use_nodes=True;bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.55,.55,.55,1)
# millimetre design coordinates: x right, y depth, h down. Origin is neck base.
def vec(x,y,h):return Vector((x,y-410,420-h))*.001
def group(name):
 c=b.data.collections.new(name);s.collection.children.link(c);return c
base=group('01 | Anatomy');face=group('02 | Expression');hair=group('03 | Hair');silk=group('04 | Ribbons');studio=group('05 | Studio')
colors={};parts=[]
def mat(name,code):
 m=b.data.materials.new(name);m.use_nodes=True;rgb=tuple((int(code[i:i+2],16)/255)**2.2 for i in (0,2,4));m.diffuse_color=(*rgb,1);bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=.9;bs.inputs['Specular IOR Level'].default_value=.08;colors[m]=rgb;return m
skin=mat('Ivory skin','f7e6d9');ink=mat('Ink','29252a');brow=mat('Brow','383338');white=mat('Eye white','fffdf8');iris=mat('Storm','686367');pupil=mat('Pupil','322f35');lip=mat('Mouth','885d58');detail=mat('Umber','bc9180');dark=mat('Hair core','343135');lock=mat('Hair planes','403c40');edge=mat('Hair secondary','39363a');ribbon=mat('Silk','faf7ef');hem=mat('Silk edge','cfc6bb')
def obj(name,v,f,m,c,sub=0,smooth=True):
 me=b.data.meshes.new(name);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=b.data.objects.new(name,me);c.objects.link(o);me.materials.append(m);parts.append(o)
 for p in me.polygons:p.use_smooth=smooth
 if sub:
  mod=o.modifiers.new('Contour','SUBSURF');mod.levels=mod.render_levels=sub
 return o
def shell(n,l):return [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(l-1) for j in range(n)]+[tuple(reversed(range(n))),tuple(range((l-1)*n,l*n))]
def loft(name,rows,n,fn,m,c,sub=0,smooth=True):return obj(name,[fn(r,2*pi*j/n) for r in rows for j in range(n)],shell(n,len(rows)),m,c,sub,smooth)
# height, half breadth, face, occiput, nose, mandibular lift
rows=[(194,9,395,423,0,0),(202,38,368,449,0,0),(220,60,348,471,0,0),(244,70,338,481,0,0),(270,71,335,482,0,0),(290,70,336,479,0,0),(298,69,337,477,1,0),(306,68,338,474,2,0),(314,67,339,470,3,0),(320,65.5,340,465,5,0),(325,64,341,460,10,0),(327,63,341.5,458,9,0),(330,61.8,342.3,454,4,0),(334,60,343.5,449,0,0),(340,56,345,441,0,1),(345,51,346.5,432,0,2),(350,44,348,421,0,3),(356,33,350,405,0,4),(362,22,352,391,0,4),(367,13,354,380,0,3),(370,6,357,371,0,1),(370.6,3,360,367,0,0)]
def skull(r,a):
 h,w,f,k,n,l=r;u=cos(a);x=w*sin(a);mid=f+.49*(k-f);y=mid-(mid-f)*u*(1.22-.22*u) if u>0 else mid-(k-mid)*u
 if u>0:
  g=lambda x:exp(-x*x);y+=u*(1.4*g((abs(x)-30)/15)*g((h-314)/10)-n*g(x/5.7)-1.1*g(x/11)*g((h-345)/4))
 return vec(x,y,h-l*(1-u))
head=loft('Cranium + integrated nose',rows,48,skull,skin,base,1)
loft('Neck',[(321,26,384,443),(340,27,381,445),(373,21,383,434),(404,21,385,435),(418,28,379,448),(420,29,378,449)],24,lambda r,a:vec(r[1]*sin(a),(r[2]+r[3])/2-(r[3]-r[2])/2*cos(a),r[0]),skin,base,1)
for side in [-1,1]:
 def ear(r,a):
  u=18*r[0]*cos(a)*(1+.17*sin(a));t=18*r[0]*sin(a);d=r[1];return vec(side*(72+.73*u+.37*t+.68*d),418+.68*u+.21*t-.73*d,317-t-.35*u)
 loft('Ear '+str(side),[(.08,-2),(.34,-1),(.49,1),(.58,0),(.69,1),(.78,4),(.91,4),(1,2),(1,0),(.85,-4),(.5,-6),(.1,-7)],16,ear,skin,base,1)
b.context.view_layer.update();tree=BVHTree.FromObject(head,b.context.evaluated_depsgraph_get())
def surface(x,h,d):
 q=tree.ray_cast(vec(x,200,h),Vector((0,1,0)))[0];assert q is not None,(x,h);return q-Vector((0,d*.001,0))
def patch(name,coords,m,d,side=1):
 v=[];f=[]
 for i,(x,a,z) in enumerate(coords):
  v.extend([surface(x*side,h,d) for h in (a,z)])
  if i:
   j=2*i;f.append((j-2,j-1,j+1,j) if side>0 else (j,j+1,j-1,j-2))
 return obj(name,v,f,m,face)
def band(name,points,m,d,side=1):
 coords=[]
 for p,q in zip(points,points[1:]):
  n=max(1,math.ceil((q[0]-p[0])/2));coords.extend(tuple(a+(z-a)*i/n for a,z in zip(p,q)) for i in range(n))
 patch(name,coords+[points[-1]],m,d,side)
for side in (-1,1):
 label=' L' if side==1 else ' R';band('Brow'+label,[(10,311,311.2),(16,306,311),(32,297,303),(46,291,291.3)],brow,.85,side)
 def top(x):return 315.3-.20*(x-13)-.004*(x-13)**2
 def bottom(x):return top(x)+12.8*max(0,1-((x-31)/18)**2)**.94
 patch('Sclera'+label,[(x,top(x),bottom(x)+.05) for x in range(13,50)],white,.53,side)
 for name,x0,h0,r,m,d in [('Iris',30,311,8.4,iris,.83),('Pupil',29.5,311,4.6,pupil,1.06),('Glint',33,315,1.12,white,1.28)]:
  pp=[]
  for i in range(25):
   x=x0+r*(i/12-1);dy=sqrt(max(0,r*r-(x-x0)**2));a=max(top(x)-.15,h0-dy);z=min(bottom(x),h0+dy)
   if z>a:pp.append((x,a,z))
  patch(name+label,pp,m,d,side)
 patch('Upper ink'+label,[(x,top(x)-.2-(x-10)*.085,top(x)+.55) for x in range(10,54)],ink,1.48,side)
 patch('Lower ink'+label,[(x,bottom(x)-.44,bottom(x)+.45) for x in range(19,50)],brow,1.33,side)
 band('Outer corner'+label,[(46,306,306.5),(49,303.5,306),(53,300,300.3)],ink,1.55,side)
band('Mouth',[(-9,348.6,348.8),(-5,347.2,347.9),(1,346.9,347.9),(7,347.7,348.4),(9,348,348.15)],lip,.72)
band('Nose accent',[(-2,328,328.2),(-1,329,330.2),(1,330,330.2)],detail,.66)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
for name,pos,strength in [('Key',(-4,-5,6),2.05),('Rim',(4,2,4),.8)]:
 l=b.data.lights.new(name,'SUN');l.energy=strength;l.angle=.18;o=b.data.objects.new(name,l);studio.objects.link(o);o.location=pos;aim(o,(0,0,0));o.hide_set(True)
cam=b.data.cameras.new('Ortho');cam.type='ORTHO';cam.clip_start=.001;cam.ortho_scale=.33;ob=b.data.objects.new('Portrait',cam);studio.objects.link(ob);s.camera=ob;ob.location=(0,-1,.145);aim(ob,(0,0,.145));ob.hide_set(True)
def save(stage):
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.clip_start=.001;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';rv=sp.region_3d;rv.view_distance=.52;rv.view_location=(0,0,.145);rv.view_rotation=ob.rotation_euler.to_quaternion();rv.view_perspective='ORTHO'
 s.render.resolution_x=s.render.resolution_y=1080;b.context.view_layer.objects.active=head;b.ops.wm.save_as_mainfile(filepath=str(D/(stage+'.blend')))
def preview(stage,angles=(0,-45,-90,180),width=.316,height=.326):
 copies=[];cam.ortho_scale=width*len(angles);s.render.resolution_x=int(1350*cam.ortho_scale);s.render.resolution_y=int(1350*height)
 for i,angle in enumerate(angles):
  for src in parts:
   o=src.copy();src.users_collection[0].objects.link(o);copies.append(o);o.location.x=(i-(len(angles)-1)/2)*width;o.rotation_euler.z=math.radians(angle);src.hide_render=True;o.hide_render=False
 s.render.filepath=str(D/(stage+'.png'));b.ops.render.render(write_still=True)
 for o in copies:b.data.objects.remove(o,do_unlink=True)
 for o in parts:o.hide_render=False
 cam.ortho_scale=.33
save('B2-A2')
if 'face' in sys.argv:preview('B2-A2',(0,-45,-90),.22,.326)
# Hairline sweeps from forehead around the temples and behind the ears.
def cap(t,a):
 u=cos(a);h=262+90*((1-u)/2)**1.14-9*exp(-((u+.12)/.24)**2);q=math.acos((271-h)/93)*t
 return vec(84*sin(q)*sin(a),412-87*sin(q)*u+13*cos(q),271-93*cos(q))
n=48;levels=[.035,.15,.28,.41,.54,.67,.79,.89,.97,1];v=[cap(t,2*pi*j/n) for t in levels for j in range(n)];v.extend([vec(65*sin(a),415-67*cos(a),264-24*cos(a)) for a in [2*pi*j/n for j in range(n)]]);obj('Crown | swept shell',v,shell(n,len(levels)+1),dark,hair,1)
def tufts(name,pts,m=lock):
 # Each anchor is the center of a beveled cross-section, with half-width and depth.
 vs=[]
 for i,(x,y,h,w,d) in enumerate(pts):
  a=pts[max(i-1,0)];z=pts[min(i+1,len(pts)-1)];dx=z[0]-a[0];dh=z[2]-a[2];length=math.hypot(dx,dh) or 1
  for u,t in [(-1,0),(-.7,-.64),(.2,-1),(.9,-.43),(1,0),(.55,.8),(-.5,.8)]:vs.append(vec(x+dh*w*u/length,y+t*d,h-dx*w*u/length))
 return obj(name,vs,shell(7,len(pts)),m,hair,0,False)
# Temple and nape layers
for side in [-1,1]:
 tufts('Temple '+str(side),[(side*48,365,241,14,14),(side*63,373,268,15,17),(side*68,390,296,11,19),(side*55,395,321,.45,.65)],edge)
 for j in range(3):
  tufts('Side sweep '+str(side)+' '+str(j),[(side*(26+8*j),348+6*j,240+8*j,9,9),(side*(51+6*j),359+8*j,243+12*j,12,11),(side*(70+4*j),386+10*j,258+15*j,.4,.4)],lock if j==1 else edge)
 for k in range(4):
  x=(7+13*k)*side;tufts('Nape '+str(side)+' '+str(k),[(x,463,314,11,8),(x,451,333-k*3,10,10),(x+side*(5+k*2),439,359-k*7,.35,.4)],edge)
# Asymmetric fringe, longer on the viewer's left
tufts('Frontal sweep',[(27,367,204,18,10),(17,348,220,26,10),(2,335,241,17,8),(-10,329,266,.35,.35)],edge)
tufts('Parting',[(47,375,220,11,8),(27,347,238,15,9),(0,327,262,.4,.4)],dark)
tufts('Right blade',[(52,368,235,12,7),(37,344,248,10,8),(14,328,261,.25,.25)],edge)
tufts('High forelock',[(-1,365,211,26,13),(-28,344,203,26,16),(-62,343,221,22,14),(-89,352,230,.3,.4)])
tufts('Windward blade',[(-9,338,251,18,12),(-39,321,231,20,14),(-72,320,246,17,12),(-101,319,263,11,9),(-125,320,297,.3,.3)],edge)
tufts('Split fringe',[(-25,333,234,14,12),(-54,314,255,17,12),(-78,311,280,14,9),(-94,314,305,10,7),(-91,316,332,.3,.3)])
tufts('Hero fringe',[(-16,322,239,11,11),(-41,310,259,16,12),(-57,307,291,13,10),(-62,310,320,9,7),(-62,318,355,.25,.3)],edge)
tufts('Inner fringe',[(-37,323,248,8,6),(-53,321,281,10,6),(-55,326,307,7,5),(-43,334,342,.2,.2)],dark)
def oval(r,a):
 x,y,h,w,d,slant=r;return vec(x+sin(a)*w,y-cos(a)*d,h-sin(a)*slant)
loft('Top knot',[(33,467,138,7,6,2),(33,468,149,34,32,-6),(33,466,159,43,40,-5),(30,464,187,34,32,-4),(28,461,197,23,24,1)],9,oval,lock,hair,0,False)
loft('Knot binding',[(24,449,175,25,30,-4),(24,448,178,31,36,-5),(22,447,194,32,37,-6),(21,446,201,29,35,-6)],24,oval,ribbon,silk,1)
for side in [-1,1]:
 vs=[]
 for i in range(13):
  t=i/12;w=4+14*t;cx=22+side*(6+31*t+6*sin(pi*t))+t**2*15;cy=479+62*t+15*sin(t*pi);h=190+149*t
  for u in [-1,0,1]:vs.append(vec(cx+w*u,cy-3*(1-u*u)+side*u*4,h-6*u*side*t))
 o=obj('Streamer '+str(side),vs,[(i,i+1,i+4,i+3) for i in range(36) if i%3!=2],ribbon,silk);mod=o.modifiers.new('Woven thickness','SOLIDIFY');mod.thickness=.0014
save('B2-A3');preview('B2-A3')
# Portable GLB has flat emissive colors, no baked outlines.
def paint(style):
 for m,rgb in colors.items():
  nt=m.node_tree;nodes=nt.nodes;links=nt.links;nodes.clear();out=nodes.new('ShaderNodeOutputMaterial');e=nodes.new('ShaderNodeEmission');e.location=(-220,0);e.inputs[0].default_value=(*rgb,1);links.new(e.outputs[0],out.inputs[0]);out.location=(20,0)
  if style=='toon' and m in (skin,lock,dark,edge,ribbon):
   g=nodes.new('ShaderNodeNewGeometry');g.location=(-980,0);dot=nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.location=(-780,0);tr=nodes.new('ShaderNodeVectorTransform');tr.vector_type='NORMAL';tr.convert_from='WORLD';tr.convert_to='OBJECT';tr.location=(-1180,-240);links.new(g.outputs['Normal'],tr.inputs[0]);links.new(tr.outputs[0],dot.inputs[0]);dot.inputs[1].default_value=(-.4,-.82,.43) if m==skin else (-.4,-.46,.79);r=nodes.new('ShaderNodeValToRGB');r.location=(-560,0);links.new(dot.outputs['Value'],r.inputs[0]);r.color_ramp.interpolation='CONSTANT';a,z=r.color_ramp.elements;a.color=tuple(x*y for x,y in zip(rgb,(.79,.71,.68) if m==skin else (.73,.73,.76)))+(1,);z.position=.001;z.color=(*rgb,1);links.new(r.outputs[0],e.inputs[0])
paint('flat');bg.inputs[0].default_value=(.79,.815,.825,1);s.cycles.samples=4;s.cycles.use_denoising=False
preview('B2-A4-flat')
for o in parts:o.select_set(True)
b.ops.export_scene.gltf(filepath=str(D/'B2-A4.glb'),use_selection=True,export_apply=True,export_format='GLB',export_yup=True)
# Keep facial contact surfaces intact and reduce the dense volumes only in a second file.
mods=[]
for o in parts:
 if o.modifiers.get('Contour'):
  mod=o.modifiers.new('Lightweight export','DECIMATE');mod.ratio=.34 if o==head else .25;mods.append((o,mod))
b.ops.export_scene.gltf(filepath=str(D/'B2-A4-lite.glb'),use_selection=True,export_apply=True,export_format='GLB',export_yup=True)
preview('B2-A4-lite')
for o,mod in mods:o.modifiers.remove(mod)
paint('toon');preview('B2-A4');preview('B2-A4-reverse',(45,90,135,-135))
# Fine contours only on anatomy, not individual hair polygons or facial graphics.
s.render.use_freestyle=True;fs=s.view_layers[0].freestyle_settings;ls=fs.linesets[0] if len(fs.linesets) else fs.linesets.new('Anatomy only');ls.select_by_collection=True;ls.collection=base;ls.select_crease=False;ls.select_border=False;ls.select_silhouette=True;ls.select_external_contour=True;ls.linestyle=b.data.linestyles.new('Sepia');ls.linestyle.color=(.17,.11,.095);ls.linestyle.alpha=.80;ls.linestyle.thickness=1.2
save('B2-A4');preview('B2-A4-ink',(0,-45,-90,180))
