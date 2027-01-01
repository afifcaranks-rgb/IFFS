import bpy, math
from mathutils import Vector

# IFFS football stadium blockout. Blender 3.6+
# Generates a full-size pitch, markings, goals, stands, seats and floodlights.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def mat(name, color, rough=0.8, emission=0.0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=rough
    if emission:
        bs.inputs["Emission Color"].default_value=(*color,1)
        bs.inputs["Emission Strength"].default_value=emission
    return m

grass_a=mat("Pitch | Grass A",(0.055,0.28,0.075))
grass_b=mat("Pitch | Grass B",(0.075,0.36,0.09))
line_mat=mat("Pitch | White Markings",(0.94,0.96,0.91))
goal_mat=mat("Goal | White Metal",(0.88,0.9,0.92),0.35)
net_mat=mat("Goal | Net",(0.65,0.75,0.72))
seat_mat=mat("Stands | Blue Seats",(0.025,0.09,0.28))
concrete=mat("Stands | Concrete",(0.18,0.21,0.25))
roof_mat=mat("Roof | Steel",(0.035,0.05,0.075),0.42)
lamp_mat=mat("Floodlight",(0.9,0.95,1.0),0.25,3.0)

def cube(name, loc, scale, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        b=o.modifiers.new("Edge bevel","BEVEL"); b.width=bevel; b.segments=2
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o

def line(name, a, b, width=0.12, material=line_mat):
    mid=(Vector(a)+Vector(b))*0.5
    d=Vector(b)-Vector(a)
    o=cube(name,mid,(d.length,width,0.025),material)
    o.rotation_euler[2]=math.atan2(d.y,d.x)
    return o

def circle(name, radius, z, material, width=0.12, segments=96):
    pts=[(radius*math.cos(2*math.pi*i/segments),radius*math.sin(2*math.pi*i/segments),z) for i in range(segments+1)]
    for i in range(segments):
        line(name+" %03d"%i,pts[i],pts[i+1],width,material)

# Pitch dimensions: 105 x 68 metres, centered at origin.
cube("Pitch Base",(0,0,-0.22),(105,68,0.4),grass_a)
# Alternating mowing bands.
for i in range(10):
    x=-47.25+i*10.5
    cube("Mowing Stripe %02d"%i,(x,0,-0.005),(10.5,68,0.025),grass_b if i%2==0 else grass_a)
# Boundary and halfway lines.
z=0.025
line("Touchline North",(-52.5,34,z),(52.5,34,z))
line("Touchline South",(-52.5,-34,z),(52.5,-34,z))
line("Goal Line West",(-52.5,-34,z),(-52.5,34,z))
line("Goal Line East",(52.5,-34,z),(52.5,34,z))
line("Halfway Line",(0,-34,z),(0,34,z))
circle("Centre Circle",9.15,z,line_mat)
circle("Centre Spot",0.22,z,line_mat,0.25,24)

# Penalty and six-yard boxes, plus penalty spots.
for side in (-1,1):
    x=side*52.5
    inner=x-side*16.5
    six=x-side*5.5
    line("Penalty Box Side A",(inner,-20.16,z),(inner,20.16,z))
    line("Penalty Box North",(x,-20.16,z),(inner,-20.16,z))
    line("Penalty Box South",(x,20.16,z),(inner,20.16,z))
    line("Six Yard Side",(six,-9.16,z),(six,9.16,z))
    line("Six Yard North",(x,-9.16,z),(six,-9.16,z))
    line("Six Yard South",(x,9.16,z),(six,9.16,z))
    cube("Penalty Spot",(x-side*11,0,0.04),(0.28,0.28,0.05),line_mat)
    # Goal frame and simplified net volume.
    gx=side*53.0
    cube("Goal Crossbar",(gx,0,2.44),(0.18,7.32,0.18),goal_mat)
    for yy in (-3.66,3.66):
        cube("Goal Post",(gx,yy,1.22),(0.18,0.18,2.44),goal_mat)
        cube("Net Side",(gx+side*2.1,yy,1.22),(0.08,0.08,2.44),net_mat)
    cube("Net Back",(gx+side*2.1,0,1.22),(0.08,7.32,2.44),net_mat)
    cube("Net Roof",(gx+side*1.05,0,2.44),(2.1,7.32,0.07),net_mat)

# Four grandstands, stepped tiers and repeated seats.
for side in (-1,1):
    for tier in range(8):
        y=side*(37+tier*2.0)
        h=0.55+tier*0.34
        cube("Long Stand Tier",(0,y,h/2),(112,1.7,h),concrete,0.08)
        # Seats across the long stand.
        for j in range(56):
            xx=-53+j*1.92
            cube("Blue Seat",(xx,y-side*0.35,h+0.22),(1.35,0.62,0.38),seat_mat,0.09)
for side in (-1,1):
    for tier in range(8):
        x=side*(55+tier*2.0)
        h=0.55+tier*0.34
        cube("End Stand Tier",(x,0,h/2),(1.7,74,h),concrete,0.08)
        for j in range(36):
            yy=-34+j*1.94
            cube("Blue Seat",(x-side*0.35,yy,h+0.22),(0.62,1.35,0.38),seat_mat,0.09)

# Roof fascia around stadium.
cube("North Roof",(0,52,8),(120,1.2,0.5),roof_mat,0.12)
cube("South Roof",(0,-52,8),(120,1.2,0.5),roof_mat,0.12)
cube("West Roof",(-70,0,8),(1.2,108,0.5),roof_mat,0.12)
cube("East Roof",(70,0,8),(1.2,108,0.5),roof_mat,0.12)

# Four floodlight masts and luminous panels.
for x in (-62,62):
    for y in (-43,43):
        cube("Floodlight Mast",(x,y,13),(0.45,0.45,26),roof_mat,0.08)
        panel=cube("Floodlight Panel",(x,y,26.2),(4.2,0.35,1.5),lamp_mat,0.12)
        panel.rotation_euler[1]=0.18 if x<0 else -0.18

# World, camera and lighting for a useful first preview.
world=bpy.context.scene.world
if world:
    world.color=(0.18,0.18,0.18)
bpy.ops.object.light_add(type='AREA', location=(0,-15,65))
key=bpy.context.object; key.name="Stadium Key Light"; key.data.energy=12000; key.data.shape='DISK'; key.data.size=55
bpy.ops.object.camera_add(location=(105,-125,100))
cam=bpy.context.object; cam.name="IFFS Stadium Preview Camera"
direction=Vector((0,0,2))-cam.location
cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
cam.data.lens=48
scene=bpy.context.scene
scene.camera=cam
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=1600
scene.render.resolution_y=1000
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath="//IFFS_Stadium_Preview.png"
print("IFFS stadium generated: 105x68m pitch, markings, goals, stands, seats, roof and floodlights.")
