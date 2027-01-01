import bpy, math
from mathutils import Vector

# IFFS stylized footballer generator. Blender 3.6+
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def material(name, color):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); return m
blue=material("IFFS Blue Jersey",(0.025,0.12,0.62))
white=material("White Shorts",(0.9,0.9,0.94))
skin=material("Skin",(0.58,0.32,0.2))
navy=material("Blue Socks",(0.02,0.05,0.25))
black=material("Boots",(0.015,0.018,0.025))
hair=material("Hair",(0.035,0.02,0.012))

bpy.ops.object.armature_add()
rig=bpy.context.object; rig.name="IFFS_Player_Rig"; rig.data.name="IFFS_Skeleton"
bpy.ops.object.mode_set(mode='EDIT')
eb=rig.data.edit_bones
root=eb[0]; root.name="root"; root.head=(0,0,0); root.tail=(0,0,0.9)
def addbone(n,h,t,p):
    b=eb.new(n); b.head=h; b.tail=t; b.parent=eb[p]; return b
addbone("spine",(0,0,.85),(0,0,1.45),"root")
addbone("chest",(0,0,1.45),(0,0,1.82),"spine")
addbone("neck",(0,0,1.82),(0,0,1.98),"chest")
addbone("head",(0,0,1.98),(0,0,2.34),"neck")
for s,x in (("L",1),("R",-1)):
    addbone("upper_arm."+s,(0,0,1.72),(x*.43,0,1.53),"chest")
    addbone("forearm."+s,(x*.43,0,1.53),(x*.72,0,1.25),"upper_arm."+s)
    addbone("hand."+s,(x*.72,0,1.25),(x*.82,0,1.18),"forearm."+s)
    addbone("thigh."+s,(x*.14,0,.9),(x*.16,0,.5),"root")
    addbone("shin."+s,(x*.16,0,.5),(x*.16,0,.12),"thigh."+s)
    addbone("foot."+s,(x*.16,0,.12),(x*.16,-.2,.07),"shin."+s)
bpy.ops.object.mode_set(mode='OBJECT')
rig.show_in_front=True

def sphere(name,loc,scale,mat,bone):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(mat)
    bpy.ops.object.shade_smooth(); o.parent=rig; o.parent_type='BONE'; o.parent_bone=bone
    o.matrix_parent_inverse=rig.matrix_world.inverted() @ o.matrix_world
    return o
def box(name,loc,scale,mat,bone):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat); bevel=o.modifiers.new("Rounded edges","BEVEL")
    bevel.width=.055; bevel.segments=2
    o.parent=rig; o.parent_type='BONE'; o.parent_bone=bone
    o.matrix_parent_inverse=rig.matrix_world.inverted() @ o.matrix_world
    return o

box("Jersey",(0,0,1.62),(.52,.3,.58),blue,"chest")
box("Shorts",(0,0,1.02),(.48,.3,.24),white,"spine")
sphere("Neck",(0,0,1.91),(.1,.1,.14),skin,"neck")
sphere("Head",(0,0,2.15),(.18,.16,.23),skin,"head")
sphere("Hair",(0,.01,2.29),(.185,.165,.1),hair,"head")
for s,x in (("L",1),("R",-1)):
    sphere("UpperArm."+s,(x*.25,0,1.65),(.13,.12,.25),blue,"upper_arm."+s)
    sphere("Forearm."+s,(x*.57,0,1.39),(.095,.095,.2),skin,"forearm."+s)
    sphere("Hand."+s,(x*.77,0,1.22),(.09,.075,.1),skin,"hand."+s)
    sphere("Thigh."+s,(x*.15,0,.7),(.13,.14,.25),white,"thigh."+s)
    sphere("Shin."+s,(x*.16,0,.31),(.09,.1,.23),navy,"shin."+s)
    box("Boot."+s,(x*.16,-.1,.09),(.18,.32,.12),black,"foot."+s)

def make_action(name, keys, description):
    bpy.context.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode='POSE')
    for pb in rig.pose.bones: pb.rotation_mode='XYZ'
    for frame, pose in keys:
        for bn, rot in pose.items():
            pb=rig.pose.bones[bn]; pb.rotation_euler=rot
            pb.keyframe_insert(data_path="rotation_euler",frame=frame,group=bn)
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.animation_data.action.name=name
    rig.animation_data.action["description"]=description

make_action("IFFS_Idle",[(1,{}),(12,{"chest":(.025,0,0),"upper_arm.L":(0,0,.025),"upper_arm.R":(0,0,-.025)}),(24,{})],"Idle breathing loop")
make_action("IFFS_Run",[(1,{"thigh.L":(.7,0,0),"thigh.R":(-.7,0,0),"shin.L":(-.4,0,0),"shin.R":(.4,0,0),"upper_arm.L":(-.65,0,0),"upper_arm.R":(.65,0,0)}),(7,{"thigh.L":(-.7,0,0),"thigh.R":(.7,0,0),"shin.L":(.35,0,0),"shin.R":(-.35,0,0),"upper_arm.L":(.65,0,0),"upper_arm.R":(-.65,0,0)}),(13,{"thigh.L":(.7,0,0),"thigh.R":(-.7,0,0),"shin.L":(-.4,0,0),"shin.R":(.4,0,0),"upper_arm.L":(-.65,0,0),"upper_arm.R":(.65,0,0)})],"Running cycle")
make_action("IFFS_Kick",[(1,{}),(8,{"thigh.R":(.95,0,0),"shin.R":(-.8,0,0),"chest":(-.1,0,0)}),(14,{"thigh.R":(-.3,0,0),"shin.R":(.2,0,0),"chest":(.06,0,0)}),(22,{})],"Right foot kick")
bpy.context.scene.frame_start=1; bpy.context.scene.frame_end=24; bpy.context.scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active=rig
print("IFFS player rig generated with Idle, Run and Kick actions.")
