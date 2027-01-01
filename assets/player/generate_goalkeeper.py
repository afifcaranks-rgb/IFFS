"""IFFS goalkeeper character generator for Blender 3.6+.
Creates a skinned goalkeeper with gloves, long-sleeve kit and save animations.
Run in a scene containing the IFFS stadium; this script does not clear the scene.
"""
import bpy, math
from mathutils import Vector

def make_mat(name, color, rough=0.7):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*color,1); m.use_nodes=True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*color,1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=rough
    return m

kit=make_mat("IFFS GK | Neon Lime Kit",(0.62,0.9,0.04))
shorts=make_mat("IFFS GK | Dark Shorts",(0.025,0.04,0.075))
skin=make_mat("IFFS GK | Skin",(0.48,0.25,0.15))
glove=make_mat("IFFS GK | White Gloves",(0.94,0.96,1.0))
boot=make_mat("IFFS GK | Boots",(0.015,0.02,0.03))
hair=make_mat("IFFS GK | Hair",(0.025,0.012,0.007))

bpy.ops.object.armature_add()
rig=bpy.context.object; rig.name="IFFS_Goalkeeper_Rig"; rig.data.name="IFFS_GK_Skeleton"
bpy.ops.object.mode_set(mode='EDIT')
eb=rig.data.edit_bones
root=eb[0]; root.name="root"; root.head=(0,0,0); root.tail=(0,0,.85)
def bone(n,h,t,p):
    b=eb.new(n); b.head=h; b.tail=t; b.parent=eb[p]
bone("spine",(0,0,.82),(0,0,1.42),"root")
bone("chest",(0,0,1.42),(0,0,1.78),"spine")
bone("neck",(0,0,1.78),(0,0,1.95),"chest")
bone("head",(0,0,1.95),(0,0,2.3),"neck")
for s,x in (("L",1),("R",-1)):
    bone("upper_arm."+s,(0,0,1.68),(x*.43,0,1.5),"chest")
    bone("forearm."+s,(x*.43,0,1.5),(x*.72,0,1.25),"upper_arm."+s)
    bone("hand."+s,(x*.72,0,1.25),(x*.86,0,1.2),"forearm."+s)
    bone("thigh."+s,(x*.14,0,.88),(x*.16,0,.5),"root")
    bone("shin."+s,(x*.16,0,.5),(x*.16,0,.12),"thigh."+s)
    bone("foot."+s,(x*.16,0,.12),(x*.16,-.2,.07),"shin."+s)
bpy.ops.object.mode_set(mode='OBJECT')
rig.show_in_front=True

def bind(o,bn):
    vg=o.vertex_groups.new(name=bn); vg.add(list(range(len(o.data.vertices))),1,'REPLACE')
    mod=o.modifiers.new("IFFS GK Armature Deform","ARMATURE"); mod.object=rig
    o.parent=rig; return o

def ball(name,loc,scale,ma,bn):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(ma); bpy.ops.object.shade_smooth()
    return bind(o,bn)

def box(name,loc,scale,ma,bn):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(ma)
    bevel=o.modifiers.new("Rounded GK gear","BEVEL"); bevel.width=.045; bevel.segments=3
    o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return bind(o,bn)

# Torso and clothing.
ball("GK Jersey Torso",(0,0,1.59),(.32,.19,.43),kit,"chest")
ball("GK Neck",(0,0,1.88),(.105,.105,.14),skin,"neck")
ball("GK Head",(0,0,2.14),(.185,.17,.23),skin,"head")
ball("GK Hair",(0,.01,2.28),(.19,.17,.10),hair,"head")
box("GK Shorts",(0,0,1.02),(.49,.32,.25),shorts,"spine")
for s,x in (("L",1),("R",-1)):
    ball("GK Long Sleeve "+s,(x*.26,0,1.61),(.15,.14,.28),kit,"upper_arm."+s)
    ball("GK Forearm "+s,(x*.57,0,1.38),(.105,.10,.20),kit,"forearm."+s)
    ball("GK Glove Cuff "+s,(x*.70,0,1.26),(.12,.11,.09),glove,"hand."+s)
    ball("GK Padded Glove "+s,(x*.82,-.01,1.22),(.15,.12,.13),glove,"hand."+s)
    ball("GK Thigh "+s,(x*.15,0,.72),(.14,.145,.26),shorts,"thigh."+s)
    ball("GK Shin "+s,(x*.16,0,.31),(.095,.105,.23),shorts,"shin."+s)
    box("GK Boot "+s,(x*.16,-.105,.09),(.19,.34,.13),boot,"foot."+s)

def action(name, frames, desc):
    bpy.context.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode='POSE')
    for pb in rig.pose.bones: pb.rotation_mode='XYZ'
    for fr, pose in frames:
        for bn, rot in pose.items():
            pb=rig.pose.bones[bn]; pb.rotation_euler=rot
            pb.keyframe_insert(data_path="rotation_euler",frame=fr,group=bn)
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.animation_data.action.name=name
    rig.animation_data.action["description"]=desc

action("IFFS_GK_Idle",[(1,{}),(12,{"chest":(.025,0,0),"upper_arm.L":(.08,0,.12),"upper_arm.R":(.08,0,-.12)}),(24,{})],"Goalkeeper ready stance loop")
action("IFFS_GK_Save_Left",[(1,{}),(5,{"chest":(0,.25,-.15),"upper_arm.L":(-.8,0,.2),"upper_arm.R":(-.5,0,-.25),"thigh.L":(-.35,0,0)}),(10,{"chest":(0,.55,-.25),"upper_arm.L":(-1.25,0,.35),"forearm.L":(-.35,0,0),"upper_arm.R":(-.95,0,-.3),"thigh.L":(-.7,0,0),"thigh.R":(.35,0,0)}),(18,{})],"Diving save to goalkeeper's left")
action("IFFS_GK_Save_Right",[(1,{}),(5,{"chest":(0,-.25,.15),"upper_arm.R":(-.8,0,-.2),"upper_arm.L":(-.5,0,.25),"thigh.R":(-.35,0,0)}),(10,{"chest":(0,-.55,.25),"upper_arm.R":(-1.25,0,-.35),"forearm.R":(-.35,0,0),"upper_arm.L":(-.95,0,.3),"thigh.R":(-.7,0,0),"thigh.L":(.35,0,0)}),(18,{})],"Diving save to goalkeeper's right")
action("IFFS_GK_Catch",[(1,{}),(6,{"upper_arm.L":(-1.0,0,.25),"upper_arm.R":(-1.0,0,-.25),"forearm.L":(-.35,0,0),"forearm.R":(-.35,0,0)}),(12,{"upper_arm.L":(-.65,0,.18),"upper_arm.R":(-.65,0,-.18)}),(20,{})],"Catch ball in front of chest")
action("IFFS_GK_Punt",[(1,{}),(7,{"thigh.R":(.9,0,0),"shin.R":(-.7,0,0),"chest":(-.1,0,0)}),(12,{"thigh.R":(-.45,0,0),"shin.R":(.25,0,0),"chest":(.1,0,0)}),(20,{})],"Goalkeeper punt kick")
scene=bpy.context.scene; scene.frame_start=1; scene.frame_end=24; scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active=rig
print("IFFS goalkeeper generated with deforming rig, gloves and four animations.")
