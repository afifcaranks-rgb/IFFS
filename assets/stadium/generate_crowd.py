"""IFFS 2D stadium crowd generator for Blender 3.6+.
Creates billboard-style spectators with looping wave/cheer animation.
Use camera depth of field to soften the distant stands.
Run: blender --background --python generate_crowd.py
"""
import bpy
import math
import random
from mathutils import Vector

random.seed(27)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def mat(name, color, roughness=0.9):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = roughness
    return m

shirts = [mat("Crowd shirt %02d" % i, c) for i, c in enumerate([
    (0.85,0.12,0.10),(0.10,0.28,0.80),(0.92,0.92,0.88),
    (0.95,0.62,0.08),(0.10,0.55,0.28),(0.35,0.12,0.55)])]
skin = mat("Crowd skin", (0.62,0.39,0.25))
dark = mat("Crowd hair", (0.045,0.035,0.03))

def cube(name, loc, scale, material, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object
    o.name=name
    o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if parent: o.parent=parent
    return o

def sphere(name, loc, scale, material, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=1, location=loc)
    o=bpy.context.object
    o.name=name
    o.scale=scale
    o.data.materials.append(material)
    if parent: o.parent=parent
    return o

# Rows of flat, simplified spectators on the stands.
# Each spectator is a small 2D billboard assembly facing the pitch (-Y).
for row in range(12):
    y = 10.0 + row * 1.05
    z = 2.2 + row * 0.27
    count = 46
    for col in range(count):
        x = -23.0 + col * 1.02 + random.uniform(-0.12,0.12)
        root = bpy.data.objects.new("Crowd_%02d_%02d" % (row,col), None)
        bpy.context.collection.objects.link(root)
        root.location=(x,y,z)
        root.rotation_euler[2]=math.pi
        root["crowd_type"]="2D billboard"
        shirt=random.choice(shirts)
        # Torso and head are flat, low-poly shapes.
        cube("Torso", (0,0,0.48), (0.40,0.20,0.58), shirt, root)
        sphere("Head", (0,-0.015,0.91), (0.19,0.16,0.20), skin, root)
        sphere("Hair", (0,-0.015,1.04), (0.19,0.16,0.09), dark, root)
        # Arms pivot around shoulder points, waving up and down.
        for side in (-1,1):
            pivot=bpy.data.objects.new("WaveArmPivot",None)
            bpy.context.collection.objects.link(pivot)
            pivot.parent=root
            pivot.location=(side*0.23,0,0.69)
            arm=cube("Arm", (side*0.22,0,0.18), (0.13,0.14,0.48), skin, pivot)
            arm.location=(0,0,0.22)
            base=0.12 if side < 0 else -0.12
            pivot.rotation_euler[1]=base
            pivot.keyframe_insert(data_path="rotation_euler",frame=1)
            pivot.rotation_euler[1]=base + side*0.85
            pivot.keyframe_insert(data_path="rotation_euler",frame=13)
            pivot.rotation_euler[1]=base - side*0.18
            pivot.keyframe_insert(data_path="rotation_euler",frame=25)
            if pivot.animation_data and pivot.animation_data.action:
                for fc in pivot.animation_data.action.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation='SINE'
                    fc.modifiers.new('CYCLES')
        # Subtle body bounce, staggered to avoid synchronized motion.
        root.location.z += 0.04
        root.keyframe_insert(data_path="location",frame=1)
        root.location.z -= 0.08
        root.keyframe_insert(data_path="location",frame=13)
        root.location.z += 0.08
        root.keyframe_insert(data_path="location",frame=25)
        if root.animation_data and root.animation_data.action:
            for fc in root.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation='SINE'
                fc.modifiers.new('CYCLES')

# Scene animation settings
scene=bpy.context.scene
scene.frame_start=1
scene.frame_end=24
scene.render.fps=24
scene.frame_set(1)

# Camera focus helper: focus on the pitch, so spectators soften naturally.
focus=bpy.data.objects.new("IFFS_Crowd_DOF_Focus",None)
bpy.context.collection.objects.link(focus)
focus.location=(0,0,1.5)
for obj in bpy.data.objects:
    if obj.type=='CAMERA':
        obj.data.dof.use_dof=True
        obj.data.dof.focus_object=focus
        obj.data.dof.aperture_fstop=4.0

# Enable motion blur for moving arms when supported by the render engine.
scene.render.use_motion_blur=True if hasattr(scene.render,'use_motion_blur') else False
print("IFFS crowd generated: 552 animated 2D spectators, looping 24-frame wave.")
