"""IFFS dynamic goal net deformation for Blender 3.6+.
Creates a net mesh with a lightweight spring simulation. Call IFFS_Net_Hit
from the game integration when the ball/player contacts the net.
"""
import bpy
import math
from mathutils import Vector

# Net dimensions in metres. Local front face is Y=0, depth extends toward +Y.
WIDTH, HEIGHT, DEPTH = 7.32, 2.44, 1.15
NX, NZ, NY = 30, 14, 5
NET_NAME = "IFFS_Dynamic_Goal_Net"

mat = bpy.data.materials.get("IFFS Net White")
if mat is None:
    mat = bpy.data.materials.new("IFFS Net White")
    mat.diffuse_color = (0.88, 0.91, 0.94, 1)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.88,0.91,0.94,1)

verts, faces = [], []
# Back net surface grid.
for z in range(NZ+1):
    for x in range(NX+1):
        verts.append((-WIDTH/2 + WIDTH*x/NX, DEPTH, HEIGHT*z/NZ))
for z in range(NZ):
    for x in range(NX):
        a=z*(NX+1)+x
        faces.append((a,a+1,a+NX+2,a+NX+1))
mesh=bpy.data.meshes.new("IFFS_Net_Grid")
mesh.from_pydata(verts,[],faces)
mesh.materials.append(mat)
net=bpy.data.objects.new(NET_NAME,mesh)
bpy.context.collection.objects.link(net)
net["interaction"]="Call IFFS_Net_Hit(world_position, strength) on ball/player contact."
net["simulation"]="Spring-mass vertex deformation with damped recovery."

# Add wireframe thickness and visible grid strands.
wire=net.modifiers.new("Net Cord Thickness","WIREFRAME")
wire.thickness=0.012
wire.use_even_offset=True
sub=net.modifiers.new("Soft Net Smoothing","SUBSURF")
sub.levels=1
sub.render_levels=1

# Goal side and top frame.
frame_mat=bpy.data.materials.get("IFFS Goal Frame White")
if frame_mat is None:
    frame_mat=bpy.data.materials.new("IFFS Goal Frame White")
    frame_mat.diffuse_color=(0.95,0.95,0.95,1)
def bar(name,a,b,r=0.045):
    d=Vector(b)-Vector(a)
    mid=(Vector(a)+Vector(b))/2
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r, depth=d.length, location=mid)
    o=bpy.context.object; o.name=name
    o.rotation_mode='QUATERNION'
    o.rotation_quaternion=d.to_track_quat('Z','Y')
    o.data.materials.append(frame_mat)
    return o
bar("IFFS_Left_Post",(-WIDTH/2,0,0),(-WIDTH/2,DEPTH,0))
bar("IFFS_Right_Post",(WIDTH/2,0,0),(WIDTH/2,DEPTH,0))
bar("IFFS_Crossbar",(-WIDTH/2,0,HEIGHT),(WIDTH/2,0,HEIGHT))
bar("IFFS_Back_Left",(-WIDTH/2,DEPTH,0),(-WIDTH/2,DEPTH,HEIGHT))
bar("IFFS_Back_Right",(WIDTH/2,DEPTH,0),(WIDTH/2,DEPTH,HEIGHT))
bar("IFFS_Back_Top",(-WIDTH/2,DEPTH,HEIGHT),(WIDTH/2,DEPTH,HEIGHT))

# Build a spring solver. This can be called from a Blender frame handler.
rest=[v.co.copy() for v in net.data.vertices]
vel=[Vector((0,0,0)) for _ in rest]
springs=[]
for z in range(NZ+1):
    for x in range(NX+1):
        i=z*(NX+1)+x
        if x<NX: springs.append((i,i+1))
        if z<NZ: springs.append((i,i+NX+1))
        if x<NX and z<NZ:
            springs.extend([(i,i+NX+2),(i+1,i+NX+1)])
        # Outer boundary remains attached to goal frame.
fixed=set()
for z in range(NZ+1):
    for x in range(NX+1):
        if x in (0,NX) or z==NZ:
            fixed.add(z*(NX+1)+x)

def hit(world_position, strength=1.0):
    """Apply an impulse to the nearest net vertices. Position is net-local."""
    p=Vector(world_position)
    strength=max(0.0,min(float(strength),3.0))
    for i,v in enumerate(rest):
        d=(v-p).length
        if d<0.75 and i not in fixed:
            falloff=(1.0-d/0.75)**2
            vel[i].y += -4.5*strength*falloff

def step():
    stiffness=42.0
    damping=0.90
    for i in range(len(rest)):
        if i in fixed:
            net.data.vertices[i].co=rest[i]
            vel[i]=Vector((0,0,0))
            continue
        force=(rest[i]-net.data.vertices[i].co)*stiffness
        for a,b in springs:
            if a==i or b==i:
                j=b if a==i else a
                delta=net.data.vertices[j].co-net.data.vertices[i].co
                force += delta*0.08
        vel[i]=(vel[i]+force*0.016)*damping
        net.data.vertices[i].co += vel[i]*0.016
    net.data.update()

def frame_update(scene):
    step()

# Avoid registering duplicate handlers on rerun.
for h in list(bpy.app.handlers.frame_change_post):
    if getattr(h,"__name__","")=="iffs_net_frame_update":
        bpy.app.handlers.frame_change_post.remove(h)
def iffs_net_frame_update(scene):
    frame_update(scene)
bpy.app.handlers.frame_change_post.append(iffs_net_frame_update)

# Public hook for other Blender Python scripts.
def IFFS_Net_Hit(world_position, strength=1.0):
    hit(world_position, strength)

print("IFFS dynamic goal net ready. Integration hook: IFFS_Net_Hit(position, strength)")
