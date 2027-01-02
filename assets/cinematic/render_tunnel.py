import bpy, math, random
from mathutils import Vector
from pathlib import Path

# IFFS stadium tunnel-to-pitch cinematic, compatible with Blender 4/5
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
engines=set(e.identifier for e in s.render.bl_rna.properties['engine'].enum_items)
s.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in engines else 'CYCLES'
s.render.resolution_x=960
s.render.resolution_y=540
s.render.resolution_percentage=75
s.render.fps=30
s.frame_start=1
s.frame_end=150
s.world.color=(0.025,0.035,0.055)

def mat(name,color,rough=.65,metal=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
 return m
def cube(name,loc,scale,ma,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name
 o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma)
 if bevel:
  b=o.modifiers.new('Rounded edges','BEVEL'); b.width=bevel; b.segments=2
 return o
def sphere(name,loc,scale,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=loc); o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma); return o
def line(name,a,b,width,ma):
 mid=(Vector(a)+Vector(b))/2; d=Vector(b)-Vector(a)
 o=cube(name,mid,(width,width,d.length),ma,0); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o

white=mat('Pitch markings',(.92,.95,.92))
grass=mat('Natural stadium grass',(.035,.22,.075))
grass2=mat('Alternate grass',(.045,.28,.09))
dark=mat('Tunnel concrete',(.045,.06,.075))
floor=mat('Tunnel floor',(.12,.14,.16))
skin=mat('Player skin',(.48,.22,.12))
jersey=mat('IFFS white jersey',(.88,.9,.92))
shorts=mat('Navy shorts',(.015,.035,.08))
socks=mat('White socks',(.8,.84,.88))
boots=mat('Boots',(.018,.025,.035),.3)
hair=mat('Dark hair',(.018,.012,.009))
ballwhite=mat('Football ivory',(.94,.94,.86),.28)
ballblack=mat('Football panels',(.012,.018,.025))
seat=mat('Stadium seats',(.025,.06,.12))
colors=[mat('Crowd shirt '+str(i),c) for i,c in enumerate([(.8,.08,.04),(.95,.75,.12),(.05,.25,.8),(.1,.55,.25),(.85,.85,.85),(.25,.08,.35)])]

# Tunnel structure
cube('Tunnel floor',(0,0,-.2),(8,25,.4),floor)
for x in (-3.8,3.8): cube('Tunnel side wall',(x,0,2.3),(.35,25,4.7),dark)
cube('Tunnel roof',(0,0,4.65),(7.8,25,.35),dark)
for y in (-8,-3,2,7):
 l=bpy.data.lights.new('Tunnel ceiling panel','AREA'); l.energy=520; l.shape='RECTANGLE'; l.size=2.8; l.size_y=.5
 ob=bpy.data.objects.new('Tunnel ceiling panel',l); s.collection.objects.link(ob); ob.location=(0,y,4.35)

# Pitch begins beyond tunnel exit, with alternating turf strips and regulation-style markings
cube('Main pitch',(0,39,-.05),(54,58,.18),grass,0)
for i in range(10):
 cube('Mown grass stripe',(0,13+i*5.5,.055),(53,2.75,.02),grass2,0)
# boundaries and halfway line
for x in (-25,25): line('Touchline',(x,11,.08),(x,67,.08),.11,white)
for y in (11,67): line('Goal line',(-25,y,.08),(25,y,.08),.11,white)
line('Halfway line',(-25,39,.09),(25,39,.09),.11,white)
# centre circle
bpy.ops.mesh.primitive_torus_add(major_radius=9.15,minor_radius=.055,major_segments=96,minor_segments=8,location=(0,39,.12))
bpy.context.object.name='Centre circle'; bpy.context.object.data.materials.append(white)
sphere('Centre spot',(0,39,.13),(.13,.13,.04),white)
# penalty boxes at far end
for yy,sgn in [(11,1),(67,-1)]:
 y2=yy+sgn*16.5
 line('Penalty box left',(-20,y2,.1),(-20,yy,.1),.1,white)
 line('Penalty box right',(20,y2,.1),(20,yy,.1),.1,white)
 line('Penalty box top',(-20,y2,.1),(20,y2,.1),.1,white)
# goals
for yy in (11,67):
 for x in (-3.66,3.66): line('Goal post',(x,yy,.1),(x,yy,2.45),.16,white)
 line('Goal crossbar',(-3.66,yy,2.45),(3.66,yy,2.45),.16,white)

# Grandstands with flat 2D billboard spectators, intentionally crowd-like and dense
for side in (-1,1):
 xbase=side*30
 for row in range(9):
  x=xbase+side*row*.82
  z=1.1+row*.42
  cube('Stand terrace',(x,39,z),(1.0,57,.35),seat,.04)
  for j in range(65):
   y=11.5+j*.84+random.uniform(-.12,.12)
   # flat spectator: body panel, head dot, seated lower panel
   shirtmat=random.choice(colors)
   sphere('Flat crowd head',(x,y,z+.48),(.13,.055,.13),skin)
   cube('Flat crowd torso',(x,y,z+.19),(.22,.09,.42),shirtmat,.025)
   cube('Flat crowd seat',(x,y,z-.03),(.24,.11,.12),shorts,.02)
# end stand in distance
for row in range(6):
 z=1+row*.42
 for j in range(50):
  x=-16+j*.65
  y=71+row*.65
  sphere('End stand crowd head',(x,y,z+.48),(.12,.055,.12),skin)
  cube('End stand crowd body',(x,y,z+.18),(.21,.09,.4),random.choice(colors),.02)

# Import the actual rigged IFFS outfield player and goalkeeper models.
# The player generator normally clears the scene; disable that step for this combined render.
player_source=Path('assets/player/generate_player.py').read_text()
player_source=player_source.replace(
 "bpy.ops.object.select_all(action='SELECT')\nbpy.ops.object.delete(use_global=False)\n",
 "# Scene retained: stadium and tunnel are already present.\n",
 1
)
exec(compile(player_source,'assets/player/generate_player.py','exec'))
player_rig=bpy.data.objects['IFFS_Player_Rig']
player_rig.location=(0,-6,0)
for frame,y in [(1,-6),(60,-1),(120,7),(150,17)]:
 player_rig.location.y=y
 player_rig.keyframe_insert(data_path='location',frame=frame)

exec(compile(Path('assets/player/generate_goalkeeper.py').read_text(),
             'assets/player/generate_goalkeeper.py','exec'))
keeper_rig=bpy.data.objects['IFFS_Goalkeeper_Rig']
keeper_rig.location=(0,64.5,0)
keeper_rig.rotation_euler.z=math.pi
# Goalkeeper holds a ready stance, then makes a visible save motion near the end.
bpy.context.view_layer.objects.active=keeper_rig
bpy.ops.object.mode_set(mode='POSE')
for pb in keeper_rig.pose.bones:
 pb.rotation_mode='XYZ'
for frame, pose in [
 (1,{}),(85,{}),
 (100,{'chest':(0,.22,-.12),'upper_arm.L':(-.7,0,.2),'upper_arm.R':(-.7,0,-.2)}),
 (112,{'chest':(0,.48,-.2),'upper_arm.L':(-1.0,0,.3),'upper_arm.R':(-1.0,0,-.3),
       'thigh.L':(-.35,0,0),'thigh.R':(.35,0,0)}),
 (130,{})
]:
 for bone_name, rotation in pose.items():
  pb=keeper_rig.pose.bones[bone_name]
  pb.rotation_euler=rotation
  pb.keyframe_insert(data_path='rotation_euler',frame=frame,group=bone_name)
bpy.ops.object.mode_set(mode='OBJECT')

# Ball rolling beside player
bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=(.65,-5,.27))
ball=bpy.context.object; ball.name='IFFS match ball'; ball.scale=(.23,.23,.23)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
ball.data.materials.append(ballwhite); bpy.ops.object.shade_smooth()
for i in range(5):
 a=i*2*math.pi/5
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=(0,0,0))
 p=bpy.context.object; p.name='Ball black panel'; p.scale=(.075,.012,.07)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 p.data.materials.append(ballblack); p.parent=ball; p.location=(.18*math.cos(a),.18*math.sin(a),.03)
for f,y in [(1,-5),(60,0),(120,8),(150,18)]:
 ball.location.y=y; ball.rotation_euler.x=(f-1)*.09
 ball.keyframe_insert(data_path='location',frame=f); ball.keyframe_insert(data_path='rotation_euler',frame=f)

# Camera tracks the tunnel exit and reveals the pitch and crowd.
# Imported generator scripts reuse the variable name `s`; restore the scene reference.
s = bpy.context.scene
bpy.ops.object.camera_add(location=(0,-13,3.0))
cam=bpy.context.object; cam.name='IFFS tunnel stadium camera'; cam.data.lens=34; s.camera=cam
cam.rotation_euler=(Vector((0,24,2.1))-cam.location).to_track_quat('-Z','Y').to_euler()
# Smooth camera dolly: begin inside the tunnel, then rise to reveal the full stadium.
for frame, location, target in [
 (1, (0,-13,3.0), (0,8,2.0)),
 (60, (0,-7,4.0), (0,20,2.0)),
 (120, (0,4,6.5), (0,38,2.0)),
 (150, (0,14,8.0), (0,48,2.0))
]:
 cam.location=location
 cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.keyframe_insert(data_path='location',frame=frame)
 cam.keyframe_insert(data_path='rotation_euler',frame=frame)
# Stadium daylight plus tunnel exit backlight
sun_data=bpy.data.lights.new('Stadium sun','SUN'); sun_data.energy=2.0
sun=bpy.data.objects.new('Stadium sun',sun_data); s.collection.objects.link(sun); sun.rotation_euler=(math.radians(25),math.radians(-20),math.radians(-25))
area_data=bpy.data.lights.new('Exit softbox','AREA'); area_data.energy=2200; area_data.shape='DISK'; area_data.size=10
area=bpy.data.objects.new('Exit softbox',area_data); s.collection.objects.link(area); area.location=(0,13,12)
s.view_settings.view_transform='AgX'
s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGB'
out=Path.cwd()/'output'; out.mkdir(parents=True,exist_ok=True)
frames=out/'frames'; frames.mkdir(parents=True,exist_ok=True)
s.render.filepath=str(frames/'frame_')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'IFFS-Stadium-Crowd.blend'))
bpy.ops.render.render(animation=True)
