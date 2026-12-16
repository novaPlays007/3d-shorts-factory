"""Generate a small stylized 3D character portrait for pipeline validation.

Run with:
  blender -b --factory-startup --python blender/scene_test.py
"""
import bpy
import math
import os
from mathutils import Vector

# Reset to a clean scene.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
# Pick an engine supported by the installed Blender build. Ubuntu's packaged
# Blender may expose the legacy EEVEE identifier rather than EEVEE Next.
engine_ids = {item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
for engine_id in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "BLENDER_WORKBENCH", "CYCLES"):
    if engine_id in engine_ids:
        scene.render.engine = engine_id
        break
else:
    raise RuntimeError(f"No supported render engine found: {sorted(engine_ids)}")
scene.render.resolution_x = 360
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.render.image_settings.color_mode = "RGBA"
os.makedirs("output", exist_ok=True)
scene.render.filepath = os.path.abspath(os.path.join("output", "character-preview.png"))

# Color management.
scene.view_settings.view_transform = "AgX"
scene.world.color = (0.025, 0.025, 0.025)

def material(name, color, metallic=0.0, roughness=0.45):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

skin = material("Warm porcelain skin", (0.62, 0.34, 0.22), roughness=0.38)
shirt = material("Deep teal fabric", (0.018, 0.19, 0.22), roughness=0.72)
pants = material("Midnight trousers", (0.025, 0.04, 0.075), roughness=0.8)
eye = material("Eyes", (0.012, 0.009, 0.008), roughness=0.22)
floor_mat = material("Studio floor", (0.012, 0.022, 0.045), metallic=0.15, roughness=0.5)
accent = material("Warm accent", (0.95, 0.31, 0.09), metallic=0.15, roughness=0.3)

def uv_sphere(name, location, scale, mat, segments=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj

def rounded_cylinder(name, location, radius, depth, mat, bevel=0.12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    mod = obj.modifiers.new("Soft bevel", "BEVEL")
    mod.width = bevel
    mod.segments = 4
    obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

# Ground and a circular stage.
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.12))
floor = bpy.context.object
floor.name = "Infinite studio floor"
floor.data.materials.append(floor_mat)

rounded_cylinder("Character platform", (0, 0, 0.02), 1.05, 0.16, accent, 0.06)

# Stylized human figure, front-facing toward -Y.
torso = uv_sphere("Torso", (0, 0, 1.48), (0.48, 0.30, 0.67), shirt)
head = uv_sphere("Head", (0, -0.015, 2.38), (0.37, 0.34, 0.43), skin)
neck = rounded_cylinder("Neck", (0, 0, 1.98), 0.15, 0.28, skin, 0.05)

# Legs.
for side, x in (("L", -0.22), ("R", 0.22)):
    leg = rounded_cylinder(f"{side} leg", (x, 0.015, 0.62), 0.17, 0.92, pants, 0.09)
    leg.rotation_euler[1] = -0.04 if x < 0 else 0.04
    uv_sphere(f"{side} shoe", (x, -0.13, 0.18), (0.20, 0.34, 0.13), eye)

# Arms with relaxed pose.
for side, x, angle in (("L", -0.57, -0.16), ("R", 0.57, 0.16)):
    arm = rounded_cylinder(f"{side} arm", (x, 0, 1.48), 0.14, 0.82, shirt, 0.08)
    arm.rotation_euler[1] = angle
    uv_sphere(f"{side} hand", (x * 1.12, -0.015, 1.04), (0.14, 0.14, 0.17), skin)

# Eyes, brows, and a small nose make the face read in the portrait.
for side, x in (("L", -0.13), ("R", 0.13)):
    uv_sphere(f"{side} eye", (x, -0.322, 2.43), (0.045, 0.025, 0.055), eye, 20, 12)
    brow = rounded_cylinder(f"{side} brow", (x, -0.33, 2.53), 0.025, 0.13, pants, 0.015)
    brow.rotation_euler[1] = math.pi / 2
uv_sphere("Nose", (0, -0.36, 2.34), (0.055, 0.065, 0.09), skin, 20, 12)

# Simple cinematic background elements.
for z, radius in ((0.5, 2.0), (1.0, 2.5), (1.5, 3.0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=0.012, major_segments=96, minor_segments=8, location=(0, 0.8, z))
    ring = bpy.context.object
    ring.name = "Backdrop halo"
    ring.data.materials.append(accent)

def area_light(name, location, energy, color, size, target):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.name = name
    light.data.energy = energy
    light.data.color = color
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector(target) - light.location).to_track_quat("-Z", "Y").to_euler()

area_light("Key softbox", (3.5, -4.0, 5.0), 650, (1.0, 0.72, 0.54), 4.0, (0, 0, 1.4))
area_light("Cool fill", (-3.0, -2.5, 3.0), 420, (0.28, 0.58, 1.0), 3.0, (0, 0, 1.5))
area_light("Rim light", (0.0, 2.5, 4.2), 850, (1.0, 0.28, 0.12), 2.5, (0, 0, 1.5))

# Camera with a slight cinematic downward angle.
bpy.ops.object.camera_add(location=(3.2, -7.8, 3.15))
camera = bpy.context.object
camera.name = "Portrait camera"
camera.rotation_euler = (Vector((0, 0, 1.28)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 52
scene.camera = camera

# Animate a gentle body turn and camera push-in for later sequence tests.
scene.frame_start = 1
scene.frame_end = 48
torso.rotation_euler[2] = -0.08
torso.keyframe_insert(data_path="rotation_euler", frame=1)
torso.rotation_euler[2] = 0.08
torso.keyframe_insert(data_path="rotation_euler", frame=48)
camera.location = (3.2, -7.8, 3.15)
camera.keyframe_insert(data_path="location", frame=1)
camera.location = (2.75, -7.0, 2.95)
camera.keyframe_insert(data_path="location", frame=48)

scene.frame_set(24)
scene.render.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
print("CHARACTER_PREVIEW_RENDERED")
