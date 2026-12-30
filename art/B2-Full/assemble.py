"""Blender 5.2 -b --factory-startup -P assemble.py. Input: B2-A4.blend beside script or ../B2-A4/."""
import bpy as b,bmesh,math,pathlib,sys
from math import sin,cos,pi,sqrt
from mathutils import Vector
D=pathlib.Path(__file__).resolve().parent;src=D/'B2-A4.blend'
if not src.exists():src=D.parent/'B2-A4'/'B2-A4.blend'
assert not b.data.filepath and src.exists();b.ops.wm.open_mainfile(filepath=str(src));s=b.context.scene;b.context.preferences.filepaths.save_version=0;s.name='B2 | Young master · Full body';b.ops.object.select_all(action='DESELECT')
K=.00205
def pt(x,y,h):return Vector((x,y,545-h))*K
head=[o for o in s.objects if o.type=='MESH']
for o in head:o.location.z=(545-208)*K
skin=b.data.materials['Ivory skin'];silk=b.data.materials['Silk'];ink=b.data.materials['Ink']
def fabric(name,hexcode,shade=.79):
 m=silk.copy();m.name=name;rgb=tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in [0,2,4]);m.diffuse_color=(*rgb,1);r=next(n for n in m.node_tree.nodes if n.type=='VALTORGB').color_ramp;r.elements[0].color=tuple(c*shade for c in rgb)+(1,);r.elements[1].color=(*rgb,1);return m
robe=fabric('Moon white','f6f3ee',.85);lapel=fabric('Folded silk','fffdf7');lining=fabric('Inner sleeve','716d6c');seam=fabric('Hems','b8afa8');cloth=fabric('Charcoal','403d40');deep=fabric('Dark fold','2f2c30');band=fabric('Sash','514d50');steel=fabric('Brushed pewter','a09d99');sole=fabric('Sole','756e69');blade=fabric('Sheath','302f32');pants=fabric('Trouser','484446')
def group(name):
 c=b.data.collections.new(name);s.collection.children.link(c);return c
coat=group('06 | Robe and collar');arms=group('07 | Sleeves');hands=group('08 | Hands');legs=group('09 | Trousers and boots');belt=group('10 | Sash');sword=group('11 | Sword and scabbard')
def mesh(name,V,F,m,c,smooth=True,thick=0):
 me=b.data.meshes.new(name);me.from_pydata(V,[],F);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=b.data.objects.new(name,me);c.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=smooth
 if thick:md=o.modifiers.new('Cloth thickness','SOLIDIFY');md.thickness=K*thick;md.offset=0
 return o
def grid(name,rows,m,c,closed=False,caps=False,smooth=True,thick=0):
 n=len(rows[0]);last=n*(len(rows)-1);f=[(a+j,a+(j+1)%n,a+n+(j+1)%n,a+n+j) for a in range(0,last,n) for j in range(n if closed else n-1)]
 if caps:f+=[tuple(reversed(range(n))),tuple(range(last,last+n))]
 return mesh(name,sum(rows,[]),f,m,c,smooth,thick)
def loft(name,L,m,c,n=24):return grid(name,[[pt(x+w*sin(a),y-d*cos(a),h) for a in [2*pi*j/n for j in range(n)]] for h,x,y,w,d in L],m,c,True,True)
def tube(name,A,Z,L,m,c,n=12,smooth=True):
 a=pt(*A);z=pt(*Z);axis=(z-a).normalized();u=axis.cross(Vector((0,1,0)))
 if u.length<.01:u=axis.cross(Vector((1,0,0)))
 u.normalize();v=axis.cross(u);return grid(name,[[a.lerp(z,t)+K*(u*w*cos(2*pi*j/n)+v*d*sin(2*pi*j/n)) for j in range(n)] for t,w,d in L],m,c,True,True,smooth)
def strap(name,L,m,c,thick=.65):return grid(name,[[pt(x+w*u,y+dy*u,h+dh*u) for u in [-1,0,1]] for x,y,h,w,dy,dh in L],m,c,thick=thick)
body=[(193,0,0,15,14),(198,0,0,22,17),(207,0,0,40,21),(220,0,0,41,23),(238,0,0,36,24),(257,0,0,30,21),(281,0,0,26,19),(298,0,0,32,23)]
loft('Jacket',body,robe,coat,40)
def chest(x,h):
 for p,q in zip(body,body[1:]):
  if h<=q[0]:
   k=(h-p[0])/(q[0]-p[0]);w=p[3]*(1-k)+q[3]*k;d=p[4]*(1-k)+q[4]*k;return -d*sqrt(max(0,1-(x/w)**2))
def collar(name,x1,h1,x2,h2,w,m,d):
 rows=[]
 for i in range(33):
  t=i/32;h=h1+t*(h2-h1);x=x1+t*(x2-x1);row=[]
  for u in [-1,-.88,0,.88,1]:
   xx=x+w*u;row.append(pt(xx,chest(xx,h)-d+.32*u*u,h))
  rows.append(row)
 return grid(name,rows,m,coat,thick=.35)
loft('Standing collar',[(186,0,2,14,14),(192,0,2,16,15),(200,0,1,20,18)],lapel,coat)
collar('Inner placket',-10,193,0,213,4,lining,1);collar('Rear lapel',-13,194,0,217,4.4,lapel,1.6);collar('Outer lapel trim',11,194,-26,265,6.3,seam,2.1);collar('Cross lapel',11,194,-26,265,5.6,lapel,2.65)
loft('Inner skirt',[(282,0,0,25,19),(361,0,0,46,33),(470,0,0,71,43),(478,0,0,71,43)],deep,coat,36)
def panel(name,a0,a1,b0,b1,offset):
 rows=[]
 for i in range(12):
  t=i/11;row=[]
  for j in range(41):
   u=j/40;a=(a0+(a1-a0)*u)*(1-t)+(b0+(b1-b0)*u)*t;f=2*t*sin(7*a+.2);x=(29+66*t+f)*sin(a);y=-(23+31*t+f+offset)*cos(a);h=283+ t*(187+11*cos(a)-5*sin(3*a)+4*sin(7*a));row.append(pt(x,y,h))
  rows.append(row)
 grid(name,rows,robe,coat,thick=.85)
panel('Robe · back and right',-.66,-3.18,-.81,-3.18,0);panel('Robe · overlapping front',-.74,3.2,-.42,3.2,1.8)
for sign in [-1,1]:
 label=' L' if sign==1 else ' R'
 def sleeve(t,a,w,d):
  u=cos(a);return pt(sign*(33+60*t+u*w*(.64+.14*t)),d*sin(a),213+101*t-u*w*(.43+.19*t)-t*t*3)
 rings=[(0,13,14),(.12,18,18),(.4,21,19),(.75,27,22),(1,31,23)]
 def sleeve_grid(name,L,m):return grid(name+label,[[sleeve(t,2*pi*j/28,w,d) for j in range(28)] for t,w,d in L],m,arms,True,False,True,.55)
 sleeve_grid('Bell sleeve',rings,robe);sleeve_grid('Inner cuff',[(.78,25,20),(.98,30,22),(1,31,23),(1.027,30,22.3)],lining)
 tube('Forearm'+label,(sign*65,0,252),(sign*105,0,314),[(0,9,8),(1,4,4)],skin,hands)
 tube('Palm'+label,(sign*102,0,309),(sign*111,-1,322),[(0,4,3.4),(.6,5.2,3.3),(1,4.5,2.4)],skin,hands)
 for j in range(4):
  x=111+(j-1.5)*1.9;h=321-(j-1.5)*1.25;tube('Finger'+label+str(j),(sign*x,-1,h),(sign*(x+3+j*.4),-2,h+[10,12,11,9][j]),[(0,1.21,1.35),(.79,.96,1),(.99,.57,.65)],skin,hands,8)
 tube('Thumb'+label,(sign*105,-1,315),(sign*104,-4,325),[(0,2,1.8),(.7,1.6,1.5),(1,.8,.9)],skin,hands,8)
 loft('Gathered trouser'+label,[(298,sign*15,0,14,15),(403,sign*33,0,22,25),(477,sign*41,0,26,27),(488,sign*42,0,19,20),(492,sign*42,0,10,13)],pants,legs,16)
 loft('Boot shaft'+label,[(484,sign*42,0,10,12),(496,sign*42,0,8,10),(516,sign*43,0,7,9),(531,sign*44,0,10,11)],cloth,legs)
 def shoe(name,L,m):
  rows=[]
  for h,width,length,shift in L:
   row=[]
   for j in range(24):
    a=2*pi*j/24;u=width*sin(a);v=length*cos(a)+shift;row.append(pt(sign*(44+.68*v+.734*u),-.734*v+.68*u,h))
   rows.append(row)
  grid(name+label,rows,m,legs,True,True)
 shoe('Slipper',[(520,8,10,0),(527,10,14,3),(533,11,22,10),(537,12,26,13),(542,12,26,13)],cloth);shoe('Sole',[(541,12.3,26.2,13),(544,12.4,26.3,13),(545,11,25,13)],sole)
loft('Waist wrap',[(262,0,0,31,23.3),(265,0,0,32,24),(277,0,0,30,24),(290,0,0,34,28.5),(292,0,0,34,29)],cloth,belt,40)
loft('Fold',[(273,0,0,31,24.4),(276,0,0,31,24.7),(280,0,0,31,24.7)],deep,belt,40)
tube('Round clasp',(-5,-24,276),(-5,-30,276),[(0,5,5),(.8,5.5,5.5),(1,4.6,4.6)],steel,belt,20)
strap('Sash · long',[(-4,-28,277,3,0,0),(17,-32,315,4,1,-2),(56,-43,364,5,2,-3),(105,-48,420,8,2,-5)],band,belt,1)
strap('Sash · short',[(-5,-29,277,2,0,0),(0,-39,306,3,0,-1),(12,-47,350,4,0,-1),(23,-54,389,6,3,-2)],cloth,belt,1)
# Left hip mount; scabbard runs aft, away from the skirt.
def swordpt(q):return (48+q*.15,-17+q*.68,296+q*.84)
def piece(name,a,z,w,d,m,n=10):return tube(name,swordpt(a),swordpt(z),[(0,w,d),(1,w,d)],m,sword,n,False)
piece('Lacquer scabbard',0,160,5.1,4.3,blade);piece('Chape',157,162,5.45,4.7,steel);piece('Throat',1,10,5.6,4.9,steel);piece('Guard',-3,2,13,7,steel,8);piece('Grip',-45,-3,4.7,4.1,deep);piece('Pommel',-48,-43,5,4.5,steel)
for i in range(6):piece('Grip wrap '+str(i),-41+6*i,-39.7+6*i,4.95,4.3,band)
tube('Hip frog',(28,-8,278),swordpt(7),[(0,6,4),(1,5,4)],cloth,sword)
s.camera.location=(0,-3,.5);s.camera.data.ortho_scale=1.1;s.render.resolution_x=830;s.render.resolution_y=1100;s.render.use_freestyle=False;s.cycles.samples=5
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  rv=area.spaces.active.region_3d;rv.view_location=(0,0,.5);rv.view_distance=1.65;area.spaces.active.shading.light='FLAT'
allparts=[o for o in s.objects if o.type=='MESH'];b.context.view_layer.update()
def render(name,angles):
 copies=[];s.camera.data.ortho_scale=.64*len(angles);s.render.resolution_x=560*len(angles);s.render.resolution_y=960
 for i,a in enumerate(angles):
  for src in allparts:
   o=src.copy();src.users_collection[0].objects.link(o);o.location.x+=(i-(len(angles)-1)/2)*.64;o.rotation_euler.z=math.radians(a);src.hide_render=True;o.hide_render=False;copies.append(o)
 s.render.filepath=str(D/(name+'.png'));b.ops.render.render(write_still=True)
 for o in copies:b.data.objects.remove(o,do_unlink=True)
 for o in allparts:o.hide_render=False
 s.camera.data.ortho_scale=1.1;s.render.resolution_x=830;s.render.resolution_y=1100
s.render.use_freestyle=True;fs=s.view_layers[0].freestyle_settings;ls=fs.linesets[0];ls.linestyle.thickness=.91
for c in [coat,arms,hands,legs]:
 l=fs.linesets.new(c.name);l.linestyle=b.data.linestyles.new(c.name);l.linestyle.color=(.13,.10,.09);l.linestyle.alpha=.8;l.linestyle.thickness=.92;l.select_by_collection=True;l.collection=c;l.select_crease=False;l.select_border=True;l.select_silhouette=True;l.select_external_contour=True
s.render.filepath='//portrait.png';s.camera.data.ortho_scale=1.1
root=b.data.objects.new('Young Master | ground',None);s.collection.objects.link(root);root.empty_display_size=.04
for o in allparts:o.parent=root
b.context.view_layer.objects.active=root;b.ops.wm.save_as_mainfile(filepath=str(D/'YoungMaster.blend'))
render('full',(0,-45,-90,180));s.render.use_freestyle=False;render('reverse',(45,90,135,-135))
for m in b.data.materials:
 if not m.use_nodes:continue
 nt=m.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial');em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=m.diffuse_color;nt.links.new(em.outputs[0],out.inputs[0])
for o in allparts:
 o.select_set(True)
 if o.modifiers.get('Contour'):
  md=o.modifiers.new('Game preview','DECIMATE');md.ratio=.34 if o.name.startswith('Cranium') else .25
root.select_set(True);b.ops.export_scene.gltf(filepath=str(D/'YoungMaster.glb'),use_selection=True,export_apply=True,export_format='GLB');render('flat',(0,-45,-90,180))
