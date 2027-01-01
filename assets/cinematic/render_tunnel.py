import bpy, math
from mathutils import Vector
from pathlib import Path

bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT'
s.render.resolution_x=1280; s.render.resolution_y=720; s.render.resolution_percentage=100
s.render.fps=30; s.frame_end=180
s.world.color=(0.025,0.025,0.025)
def mat(name,color,metal=0,rough=.6):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
 return m
skin=mat('Warm skin',(0.48,.22,.12)); shirt=mat('IFFS white jersey',(.82,.86,.9)); shorts=mat('Deep navy shorts',(.018,.035,.075)); socks=mat('White socks',(.8,.83,.86)); boots=mat('Boots',(.025,.04,.06),.25); hair=mat('Dark hair',(.018,.012,.009)); ballmat=mat('Football ivory',(.9,.9,.84),0,.28); black=mat('Ball panels',(.015,.02,.025)); concrete=mat('Tunnel concrete',(.07,.085,.1)); floor=mat('Tunnel floor',(.12,.14,.15))
def cube(name,loc,scale,ma,bev=.08):
 bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma)
 if bev: mod=o.modifiers.new('Soft edges','BEVEL'); mod.width=bev; mod.segments=3
 return o
def uv(name,loc,scale,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20, location=loc); o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma); bpy.ops.object.shade_smooth(); return o
# tunnel
cube('Ground',(0,0,-.18),(8,24,.35),floor,0)
for x in [-3.7,3.7]: cube('Tunnel wall',(x,0,2.2),(.35,24,4.5),concrete)
cube('Ceiling',(0,0,4.45),(7.7,24,.35),concrete)
# ceiling lights
for y in [-8,-3,2,7]:
 l=bpy.data.lights.new('Tunnel strip','AREA'); l.energy=650; l.shape='RECTANGLE'; l.size=3; l.size_y=.5
 ob=bpy.data.objects.new('Ceiling light',l); s.collection.objects.link(ob); ob.location=(0,y,4.15)
# exit portal glow
cube('Bright stadium exit',(0,10,2.1),(6.8,.18,4.2),mat('Exit glow',(.6,.75,1)),0)
# player assembled mesh parts with simple articulated limbs
parts=[]
def part(name,loc,scale,ma):
 o=uv(name,loc,scale,ma); parts.append(o); return o
# coordinates player center starts y=-6
root= bpy.data.objects.new('IFFS Player Root',None); s.collection.objects.link(root)
def parent(o,loc):
 o.parent=root; o.location=loc
# local player faces +Y
parent(part('Torso',(0,0,0),(0.48,.28,.68),shirt),(0,0,1.85))
parent(part('Head',(0,0,0),(.29,.29,.34),skin),(0,0,2.75))
parent(part('Hair',(0,0,0),(.3,.3,.17),hair),(0,-.015,2.98))
for side in [-1,1]:
 parent(part('Shorts',(0,0,0),(.27,.22,.3),shorts),(side*.22,0,1.15))
 parent(part('Leg',(0,0,0),(.14,.16,.55),skin),(side*.22,0,.63))
 parent(part('Sock',(0,0,0),(.15,.17,.28),socks),(side*.22,.015,.28))
 parent(part('Boot',(0,0,0),(.16,.29,.12),boots),(side*.22,.12,.09))
 parent(part('Arm',(0,0,0),(.14,.15,.48),skin),(side*.58,0,1.9))
 parent(part('Sleeve',(0,0,0),(.19,.2,.25),shirt),(side*.49,0,2.15))
# ball with black panel patches
ball=uv('IFFS Match Ball',(0,-4.9,.35),(.23,.23,.23),ballmat)
for i in range(5):
 a=i*2*math.pi/5
 p=uv('Ball dark panel',(0,0,0),(.075,.012,.07),black); p.parent=ball; p.location=(.18*math.cos(a),.18*math.sin(a),.03)
# animate root walk forward
root.location=(0,-6,0)
for f,y in [(1,-6),(60,-1),(120,5),(180,9)]:
 root.location.y=y; root.keyframe_insert(data_path='location',frame=f)
for o in parts:
 if o.name=='Leg':
  for f,ang in [(1,-.3),(16,.3),(31,-.3),(46,.3),(61,-.3)]:
   o.rotation_euler.x=ang; o.keyframe_insert(data_path='rotation_euler',frame=f)
# ball roll forward near player
ball.location=(.65,-5,.25)
for f,y in [(1,-5),(60,-.5),(120,5),(180,9)]:
 ball.location.y=y; ball.rotation_euler.x=(f-1)*.09; ball.keyframe_insert(data_path='location',frame=f); ball.keyframe_insert(data_path='rotation_euler',frame=f)
# camera
bpy.ops.object.camera_add(location=(0,-12,3.1)); cam=bpy.context.object; cam.name='Cinematic follow camera'; cam.data.lens=38; s.camera=cam
def track(o,p): o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
track(cam,(0,1,1.8))
# lighting
ld=bpy.data.lights.new('Exit backlight','AREA'); ld.energy=1800; ld.shape='DISK'; ld.size=5
lo=bpy.data.objects.new('Exit backlight',ld); s.collection.objects.link(lo); lo.location=(0,9,3.8); track(lo,(0,0,1))
s.view_settings.view_transform='AgX'
s.render.image_settings.file_format='FFMPEG'; s.render.ffmpeg.format='MPEG4'; s.render.ffmpeg.codec='H264'
out=Path('/github/workspace/output'); out.mkdir(parents=True,exist_ok=True)
s.render.filepath=str(out/'IFFS-player-tunnel.mp4')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'IFFS-tunnel-scene.blend'))
bpy.ops.wm.obj_export(filepath=str(out/'IFFS-player.obj'), export_selected_objects=False)
bpy.ops.render.render(animation=True)
