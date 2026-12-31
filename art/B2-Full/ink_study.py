import bpy as b,pathlib,math
from mathutils import Vector
s=b.context.scene;D=pathlib.Path(__file__).parent
s.render.resolution_x=1050;s.render.resolution_y=1500;s.render.resolution_percentage=100;s.cycles.samples=8;s.cycles.use_denoising=False;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.92,.917,.895,1)
cam=s.camera
def pose(angle,target=.49,scale=1.09):
 a=math.radians(angle);cam.location=(3*math.sin(a),-3*math.cos(a),target+.13);cam.rotation_euler=(Vector((0,0,target))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
def shot(name):
 s.render.filepath=str(D/(name+'.png'));b.ops.render.render(write_still=True)
pose(26);s.render.use_freestyle=False
for m in b.data.materials:
 if not m.node_tree:continue
 nt=m.node_tree;out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=m.diffuse_color;nt.links.new(e.outputs[0],out.inputs[0])
shot('NPR-flat');b.ops.wm.revert_mainfile() if False else None
for m in b.data.materials:
 if not m.node_tree:continue
 nt=m.node_tree;out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');e=out.inputs[0].links[0].from_node;name=m.name
 light=(.995,.99,.971,1);shadow=(.57,.58,.59,1);v=.22
 if name=='Ivory skin':light=(1,.926,.838,1);shadow=(.73,.60,.53,1);v=.02
 elif name in ('Moon white','Silk','Folded silk'):pass
 elif name in ('Ink','Brow','Mouth','Umber','Eye white','Storm','Pupil','Hems','Brushed pewter'):
  if name in ('Ink','Brow','Mouth'):e.inputs[0].default_value=(.009,.008,.008,1)
  continue
 else:
  c=sum(m.diffuse_color[:3])/3;light=(c*.49,c*.5,c*.55,1);shadow=(.005,.005,.006,1);v=.28
 geo=nt.nodes.new('ShaderNodeNewGeometry');dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(-.32,-.66,.68);nt.links.new(geo.outputs['Normal'],dot.inputs[0]);r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';a,z=r.color_ramp.elements;a.color=shadow;z.position=v;z.color=light;nt.links.new(dot.outputs['Value'],r.inputs[0]);nt.links.new(r.outputs[0],e.inputs[0])
s.render.use_freestyle=True
for l in s.view_layers[0].freestyle_settings.linesets:
 l.linestyle.color=(.006,.006,.007);l.linestyle.alpha=.98;l.linestyle.thickness=1.5 if l.collection.name.startswith(('01','08')) else 2.4
shot('NPR-ink');pose(21,.786,.435);s.render.resolution_x=1360;s.render.resolution_y=1080;shot('NPR-close')