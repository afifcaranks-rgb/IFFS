import bpy, math
from mathutils import Vector

# IFFS detailed footballer generator. Blender 3.6+
# Creates a stylized realistic player, deforming armature weights and animations.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def material(name, color, roughness=0.72):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*color,1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=roughness
    return m

jersey=material("IFFS | White Home Jersey",(0.92,0.94,0.98))
shorts=material("IFFS | Navy Shorts",(0.025,0.045,0.12))
skin=material("Skin",(0.48,0.25,0.15))
sock=material("White Socks",(0.86,0.88,0.92))
boot=material("Boots",(0.012,0.018,0.028),0.38)
hair=material("Dark Brown Hair",(0.025,0.012,0.007))
trim=material("Jersey Trim",(0.025,0.07,0.22))
detail=material("Jersey Number",(0.025,0.07,0.22))

bpy.ops.object.armature_add()
rig=bpy.context.object
rig.name="IFFS_Player_Rig"
rig.data.name="IFFS_Skeleton"
bpy.ops.object.mode_set(mode='EDIT')
eb=rig.data.edit_bones
root=eb[0]; root.name="root"; root.head=(0,0,0); root.tail=(0,0,0.88)
def addbone(n,h,t,p):
    b=eb.new(n); b.head=h; b.tail=t; b.parent=eb[p]; return b
addbone("spine",(0,0,.82),(0,0,1.42),"root")
addbone("chest",(0,0,1.42),(0,0,1.78),"spine")
addbone("neck",(0,0,1.78),(0,0,1.96),"chest")
addbone("head",(0,0,1.96),(0,0,2.32),"neck")
for s,x in (("L",1),("R",-1)):
    addbone("upper_arm."+s,(0,0,1.68),(x*.43,0,1.5),"chest")
    addbone("forearm."+s,(x*.43,0,1.5),(x*.72,0,1.25),"upper_arm."+s)
    addbone("hand."+s,(x*.72,0,1.25),(x*.82,0,1.18),"forearm."+s)
    addbone("thigh."+s,(x*.14,0,.88),(x*.16,0,.5),"root")
    addbone("shin."+s,(x*.16,0,.5),(x*.16,0,.12),"thigh."+s)
    addbone("foot."+s,(x*.16,0,.12),(x*.16,-.2,.07),"shin."+s)
bpy.ops.object.mode_set(mode='OBJECT')
rig.show_in_front=True

def bind_to_bone(obj, bone):
    # Armature modifier + vertex group: mesh is skinned, not merely parented.
    vg=obj.vertex_groups.new(name=bone)
    vg.add(list(range(len(obj.data.vertices))),1.0,'REPLACE')
    mod=obj.modifiers.new("IFFS Skin Deformation","ARMATURE")
    mod.object=rig
    obj.parent=rig
    return obj

def sphere(name,loc,scale,mat,bone,segments=24,rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=rings,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat); bpy.ops.object.shade_smooth()
    return bind_to_bone(o,bone)

def tailored_box(name,loc,scale,mat,bone,bevel=.055):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    b=o.modifiers.new("Soft garment seams","BEVEL"); b.width=bevel; b.segments=3
    o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return bind_to_bone(o,bone)

# Torso garment: dense mesh with blended spine/chest weights for bending.
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=24,location=(0,0,1.59))
torso=bpy.context.object; torso.name="White Jersey | Deforming Torso"
torso.scale=(.31,.19,.43)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
torso.data.materials.append(jersey); bpy.ops.object.shade_smooth()
vg_sp=torso.vertex_groups.new(name="spine")
vg_ch=torso.vertex_groups.new(name="chest")
for v in torso.data.vertices:
    z=v.co.z
    w=max(0.0,min(1.0,(z+0.08)/0.16))
    vg_sp.add([v.index],1.0-w,'REPLACE')
    vg_ch.add([v.index],w,'REPLACE')
mod=torso.modifiers.new("Jersey Armature Deform","ARMATURE"); mod.object=rig
torso.parent=rig

# Collar and sleeve cuffs.
sphere("Jersey Collar",(0,0,1.91),(.125,.115,.045),trim,"chest")
for s,x in (("L",1),("R",-1)):
    sphere("Sleeve."+s,(x*.245,0,1.68),(.16,.145,.17),jersey,"upper_arm."+s)
    sphere("Sleeve Cuff."+s,(x*.34,0,1.59),(.105,.125,.045),trim,"upper_arm."+s)

tailored_box("Navy Football Shorts",(0,0,1.02),(.49,.32,.25),shorts,"spine",.07)
sphere("Neck",(0,0,1.88),(.105,.105,.15),skin,"neck")
sphere("Head",(0,0,2.15),(.185,.17,.235),skin,"head",32,20)
# Hair cap and separate locks to give a visible hairstyle silhouette.
sphere("Hair Cap",(0,.012,2.285),(.19,.177,.115),hair,"head",32,20)
for i in range(9):
    a=(i/8.0)*math.pi
    x=.145*math.cos(a)
    y=-.025 + .105*math.sin(a)
    sphere("Hair Lock %02d"%i,(x,y,2.315+0.018*math.sin(a)),(.045,.07,.065),hair,"head",16,10)

# Small chest badge and front shirt number.
sphere("Club Badge",(0.205,-.193,1.72),(.045,.012,.055),trim,"chest",16,10)
tailored_box("Jersey Number 9",(0,-.196,1.56),(.10,.012,.16),detail,"chest",.012)

for s,x in (("L",1),("R",-1)):
    sphere("UpperArm."+s,(x*.25,0,1.62),(.125,.12,.24),skin,"upper_arm."+s)
    sphere("Forearm."+s,(x*.57,0,1.38),(.095,.095,.20),skin,"forearm."+s)
    sphere("Hand."+s,(x*.77,0,1.22),(.085,.075,.10),skin,"hand."+s)
    sphere("Thigh."+s,(x*.15,0,.72),(.14,.145,.26),skin,"thigh."+s)
    sphere("Sock."+s,(x*.16,0,.31),(.095,.105,.23),sock,"shin."+s)
    tailored_box("Boot."+s,(x*.16,-.105,.09),(.19,.34,.13),boot,"foot."+s,.035)

def make_action(name, keys, description):
    bpy.context.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode='POSE')
    for pb in rig.pose.bones: pb.rotation_mode='XYZ'
    for frame, pose in keys:
        for bn, rot in pose.items():
            pb=rig.pose.bones[bn]
            pb.rotation_euler=rot
            pb.keyframe_insert(data_path="rotation_euler",frame=frame,group=bn)
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.animation_data.action.name=name
    rig.animation_data.action["description"]=description

make_action("IFFS_Idle",[(1,{}),(12,{"chest":(.025,0,0),"upper_arm.L":(0,0,.025),"upper_arm.R":(0,0,-.025)}),(24,{})],"Idle breathing loop")
make_action("IFFS_Run",[(1,{"thigh.L":(.7,0,0),"thigh.R":(-.7,0,0),"shin.L":(-.4,0,0),"shin.R":(.4,0,0),"upper_arm.L":(-.65,0,0),"upper_arm.R":(.65,0,0)}),(7,{"thigh.L":(-.7,0,0),"thigh.R":(.7,0,0),"shin.L":(.35,0,0),"shin.R":(-.35,0,0),"upper_arm.L":(.65,0,0),"upper_arm.R":(-.65,0,0)}),(13,{"thigh.L":(.7,0,0),"thigh.R":(-.7,0,0),"shin.L":(-.4,0,0),"shin.R":(.4,0,0),"upper_arm.L":(-.65,0,0),"upper_arm.R":(.65,0,0)})],"Running cycle")
make_action("IFFS_Kick",[(1,{}),(8,{"thigh.R":(.95,0,0),"shin.R":(-.8,0,0),"chest":(-.1,0,0)}),(14,{"thigh.R":(-.3,0,0),"shin.R":(.2,0,0),"chest":(.06,0,0)}),(22,{})],"Right foot kick")

bpy.context.scene.frame_start=1
bpy.context.scene.frame_end=24
bpy.context.scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
bpy.context.view_layer.objects.active=rig
print("IFFS detailed player generated: deforming armature, dark hair, white jersey, Idle/Run/Kick.")
