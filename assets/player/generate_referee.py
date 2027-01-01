"""IFFS referee character generator for Blender 3.6+.
Creates a rigged referee in a black kit with whistle and match animations.
Does not clear the existing scene.
"""
import bpy
from mathutils import Vector

def material(name,color):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*color,1); m.use_nodes=True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*color,1)
    return m
black=material("IFFS Referee | Black Kit",(.018,.022,.03))
short=material("IFFS Referee | Shorts",(.025,.03,.04))
skin=material("IFFS Referee | Skin",(.48,.25,.15))
yellow=material("IFFS Referee | Card Yellow",(1,.72,.015))
silver=material("IFFS Referee | Whistle",(.55,.58,.62))
shoe=material("IFFS Referee | Shoes",(.012,.014,.018))

bpy.ops.object.armature_add()
rig=bpy.context.object; rig.name="IFFS_Referee_Rig"
bpy.ops.object.mode_set(mode='EDIT')
eb=rig.data.edit_bones
root=eb[0]; root.name="root"; root.head=(0,0,0); root.tail=(0,0,.85)
def add(n,h,t,p):
    b=eb.new(n); b.head=h; b.tail=t; b.parent=eb[p]
add("spine",(0,0,.82),(0,0,1.42),"root")
add("chest",(0,0,1.42),(0,0,1.78),"spine")
add("neck",(0,0,1.78),(0,0,1.95),"chest")
add("head",(0,0,1.95),(0,0,2.3),"neck")
for s,x in (("L",1),("R",-1)):
    add("upper_arm."+s,(0,0,1.68),(x*.43,0,1.5),"chest")
    add("forearm."+s,(x*.43,0,1.5),(x*.7,0,1.25),"upper_arm."+s)
    add("hand."+s,(x*.7,0,1.25),(x*.82,0,1.2),"forearm."+s)
    add("thigh."+s,(x*.14,0,.88),(x*.16,0,.5),"root")
    add("shin."+s,(x*.16,0,.5),(x*.16,0,.12),"thigh."+s)
    add("foot."+s,(x*.16,0,.12),(x*.16,-.2,.07),"shin."+s)
bpy.ops.object.mode_set(mode='OBJECT')
def bind(o,b):
    vg=o.vertex_groups.new(name=b); vg.add(list(range(len(o.data.vertices))),1,'REPLACE')
    mod=o.modifiers.new("Referee Armature","ARMATURE"); mod.object=rig
    o.parent=rig
def ball(name,loc,scale,ma,b):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(ma); bpy.ops.object.shade_smooth(); bind(o,b)
def cube(name,loc,scale,ma,b):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(ma); bind(o,b)
ball("Referee Shirt",(0,0,1.59),(.30,.18,.42),black,"chest")
ball("Referee Neck",(0,0,1.88),(.10,.10,.14),skin,"neck")
ball("Referee Head",(0,0,2.14),(.18,.16,.22),skin,"head")
cube("Referee Shorts",(0,0,1.02),(.47,.30,.24),short,"spine")
ball("Referee Whistle",(0,-.19,1.79),(.035,.025,.025),silver,"chest")
for s,x in (("L",1),("R",-1)):
    ball("Referee Arm "+s,(x*.27,0,1.59),(.11,.11,.28),skin,"upper_arm."+s)
    ball("Referee Hand "+s,(x*.75,0,1.22),(.075,.07,.09),skin,"hand."+s)
    ball("Referee Leg "+s,(x*.15,0,.68),(.12,.13,.30),skin,"thigh."+s)
    ball("Referee Sock "+s,(x*.16,0,.30),(.08,.09,.22),black,"shin."+s)
    cube("Referee Shoe "+s,(x*.16,-.1,.08),(.17,.30,.12),shoe,"foot."+s)
# Yellow card in left hand.
cube("Referee Yellow Card",(.83,-.02,1.43),(.12,.018,.18),yellow,"hand.L")

def make_action(name,frames):
    bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='POSE')
    for p in rig.pose.bones: p.rotation_mode='XYZ'
    for fr,pose in frames:
        for bn,rot in pose.items():
            p=rig.pose.bones[bn]; p.rotation_euler=rot; p.keyframe_insert(data_path="rotation_euler",frame=fr,group=bn)
    bpy.ops.object.mode_set(mode='OBJECT'); rig.animation_data.action.name=name
make_action("IFFS_Referee_Idle",[(1,{}),(12,{"chest":(.02,0,0)}),(24,{})])
make_action("IFFS_Referee_Whistle",[(1,{}),(6,{"upper_arm.L":(-.8,0,.15),"forearm.L":(-.6,0,0)}),(12,{"upper_arm.L":(-.4,0,.1)}),(20,{})])
make_action("IFFS_Referee_Yellow_Card",[(1,{}),(8,{"upper_arm.L":(-2.3,0,.1),"forearm.L":(-.2,0,0)}),(16,{"upper_arm.L":(-2.3,0,.1)}),(24,{})])
make_action("IFFS_Referee_Run",[(1,{"thigh.L":(.65,0,0),"thigh.R":(-.65,0,0),"upper_arm.L":(-.5,0,0),"upper_arm.R":(.5,0,0)}),(7,{"thigh.L":(-.65,0,0),"thigh.R":(.65,0,0),"upper_arm.L":(.5,0,0),"upper_arm.R":(-.5,0,0)}),(13,{"thigh.L":(.65,0,0),"thigh.R":(-.65,0,0),"upper_arm.L":(-.5,0,0),"upper_arm.R":(.5,0,0)})])
bpy.context.scene.frame_start=1; bpy.context.scene.frame_end=24
print("IFFS referee generated with rig and whistle/card/run animations.")
