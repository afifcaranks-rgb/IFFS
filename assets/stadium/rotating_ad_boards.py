"""IFFS rotating perimeter advertising boards.
Run in Blender 3.6+ after the pitch/stadium has been created.
All sponsor names are fictional placeholder brands.
"""
import bpy
import math

# Edit these fictional sponsor names/messages freely.
ADS = [
    ("NOVA SPORT", "MOVE WITH THE GAME", (0.08, 0.65, 1.0, 1.0)),
    ("VOLTARA", "ENERGY FOR EVERY PLAY", (1.0, 0.35, 0.06, 1.0)),
    ("KICKLAB", "BUILT FOR FOOTBALL", (0.25, 1.0, 0.28, 1.0)),
    ("AEROFLOW", "LIGHT FEET. BIG DREAMS.", (0.75, 0.25, 1.0, 1.0)),
    ("FRESKO", "REFRESH YOUR MOMENT", (1.0, 0.8, 0.12, 1.0)),
    ("STRIKR", "OWN THE NEXT PLAY", (1.0, 0.12, 0.22, 1.0)),
]
PREFIX = "IFFS_AD_"
CYCLE_FRAMES = 150  # 5 seconds at 30 FPS

def emission_material(name, color):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = color
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = 2.2
    mat.node_tree.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat

def text_object(name, body, location, size, material):
    curve = bpy.data.curves.new(name + "_FONT", "FONT")
    curve.body = body
    curve.size = size
    curve.extrude = 0.001
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.data.materials.append(material)
    return obj

def create_board(index, x, y, rotation):
    z = 0.78
    board_name = f"{PREFIX}BOARD_{index:02d}"
    if bpy.data.objects.get(board_name):
        return
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    board = bpy.context.object
    board.name = board_name
    board.dimensions = (5.2, 0.16, 0.72)
    board.rotation_euler[2] = rotation
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    board.data.materials.append(emission_material(f"{PREFIX}DARK", (0.008, 0.014, 0.025, 1)))
    board["iffs_ad_index"] = index

    # Front-facing text is placed slightly in front of the board.
    # Text objects are grouped by board and switched by the frame handler.
    for ad_i, (brand, slogan, color) in enumerate(ADS):
        mat = emission_material(f"{PREFIX}TEXT_{ad_i}", color)
        brand_obj = text_object(f"{PREFIX}{index}_{ad_i}_BRAND", brand,
                                (x - 2.15, y - 0.095, z + 0.04), 0.30, mat)
        slogan_obj = text_object(f"{PREFIX}{index}_{ad_i}_SLOGAN", slogan,
                                 (x - 2.14, y - 0.096, z - 0.24), 0.115, mat)
        brand_obj.rotation_euler[2] = rotation
        slogan_obj.rotation_euler[2] = rotation
        brand_obj.parent = board
        slogan_obj.parent = board
        brand_obj.location = (-2.15, -0.095, 0.04)
        slogan_obj.location = (-2.14, -0.096, -0.24)
        brand_obj["iffs_ad_variant"] = ad_i
        slogan_obj["iffs_ad_variant"] = ad_i
        brand_obj.hide_render = ad_i != 0
        slogan_obj.hide_render = ad_i != 0
        brand_obj.hide_viewport = ad_i != 0
        slogan_obj.hide_viewport = ad_i != 0

def update_ads(scene):
    ad_index = (scene.frame_current // CYCLE_FRAMES) % len(ADS)
    for obj in bpy.data.objects:
        if obj.name.startswith(PREFIX) and "iffs_ad_variant" in obj:
            active = obj["iffs_ad_variant"] == ad_index
            obj.hide_render = not active
            obj.hide_viewport = not active

# Four advertising runs around the pitch. Adjust coordinates to match your field.
# Boards are intentionally kept clear of the playable surface.
for i, (x, y, rot) in enumerate([
    (0, -18, 0), (0, 18, 0), (-32, 0, math.pi / 2), (32, 0, math.pi / 2)
]):
    create_board(i, x, y, rot)

# Avoid duplicate handlers when the script is run again.
for handler in list(bpy.app.handlers.frame_change_post):
    if getattr(handler, "__name__", "") == "update_ads":
        bpy.app.handlers.frame_change_post.remove(handler)
bpy.app.handlers.frame_change_post.append(update_ads)
update_ads(bpy.context.scene)

print("IFFS rotating fictional advertising boards created. Ads change every 150 frames.")
