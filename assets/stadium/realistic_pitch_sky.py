"""IFFS realistic pitch grass and sky setup for Blender 3.6+.
Run in the existing stadium scene. Does not delete existing objects.
"""
import bpy, math
from mathutils import Vector

# Procedural grass material with fine color variation and bump.
grass=bpy.data.materials.get("IFFS Realistic Grass")
if grass is None:
    grass=bpy.data.materials.new("IFFS Realistic Grass")
grass.use_nodes=True
n=grass.node_tree.nodes; l=grass.node_tree.links
bs=n.get("Principled BSDF")
bs.inputs["Roughness"].default_value=0.88
tex=n.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value=185
tex.inputs["Detail"].default_value=3.2; tex.inputs["Roughness"].default_value=.78
ramp=n.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position=.22
ramp.color_ramp.elements[0].color=(.012,.075,.018,1)
ramp.color_ramp.elements[1].position=.8
ramp.color_ramp.elements[1].color=(.10,.32,.045,1)
l.new(tex.outputs["Fac"],ramp.inputs["Fac"])
l.new(ramp.outputs["Color"],bs.inputs["Base Color"])
bump=n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.18
bump.inputs["Distance"].default_value=.025
l.new(tex.outputs["Fac"],bump.inputs["Height"]); l.new(bump.outputs["Normal"],bs.inputs["Normal"])

# Apply to existing pitch-like meshes by name.
for obj in bpy.data.objects:
    if obj.type=="MESH" and any(k in obj.name.lower() for k in ("pitch","field","grass","turf")):
        if len(obj.data.materials)==0: obj.data.materials.append(grass)
        else: obj.data.materials[0]=grass

# World sky: physically based daylight sky texture.
world=bpy.data.worlds.get("IFFS Stadium Sky") or bpy.data.worlds.new("IFFS Stadium Sky")
bpy.context.scene.world=world; world.use_nodes=True
nodes=world.node_tree.nodes; links=world.node_tree.links
bg=nodes.get("Background")
sky=nodes.new("ShaderNodeTexSky")
sky.sky_type='NISHITA'; sky.sun_elevation=math.radians(28)
sky.sun_rotation=math.radians(215); sky.air_density=1.1
sky.dust_density=1.4; sky.ozone_density=1.0
links.new(sky.outputs["Color"],bg.inputs["Color"])
bg.inputs["Strength"].default_value=.35

# Soft sun and broad stadium fill.
sun_data=bpy.data.lights.new("IFFS Sun","SUN"); sun_data.energy=2.0
sun=bpy.data.objects.get("IFFS Sun") or bpy.data.objects.new("IFFS Sun",sun_data)
if sun.name not in bpy.context.scene.objects: bpy.context.collection.objects.link(sun)
sun.rotation_euler=(math.radians(25),math.radians(-20),math.radians(-35))
sun.data.angle=math.radians(12)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT' if hasattr(bpy.types, "EEVEE_NEXT") else scene.render.engine
scene.render.resolution_x=1920; scene.render.resolution_y=1080
scene.render.resolution_percentage=100
print("IFFS realistic grass shader and Nishita sky configured.")
