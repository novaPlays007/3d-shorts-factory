"""Render five stylized 3D storyboard frames for The Boy Who Bottled Thunder.

Run: blender -b --factory-startup --python blender/tall_tale_storyboard.py
"""
import bpy, math, os
from mathutils import Vector

OUT = os.path.abspath("output/shots")
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene
engine_ids = {x.identifier for x in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
scene.render.engine = next((x for x in ("BLENDER_EEVEE_NEXT","BLENDER_EEVEE") if x in engine_ids), "BLENDER_WORKBENCH")
scene.render.resolution_x = 480
scene.render.resolution_y = 854
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.film_transparent = False
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
scene.world.color = (0.018,0.025,0.055)

def mat(name, color, metallic=0, emission=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1); p.inputs["Metallic"].default_value=metallic; p.inputs["Roughness"].default_value=.38
    if emission:
        p.inputs["Emission Color"].default_value=(*color,1); p.inputs["Emission Strength"].default_value=emission
    return m
navy=mat("Midnight blue",(0.012,.025,.09)); blue=mat("Storm blue",(.035,.11,.28)); gold=mat("Lantern gold",(1,.42,.035),.2,2.5)
skin=mat("Copper skin",(.55,.24,.13)); coat=mat("Teal coat",(.015,.24,.25)); dark=mat("Boots",(.018,.025,.045)); glass=mat("Thunder glass",(.08,.42,.55),.65,.4); cloud=mat("Cloud",(.13,.18,.29)); white=mat("Lightning",(.65,.86,1),.1,4)
def sphere(name, loc, scale, material, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=16, location=loc); o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material); bpy.ops.object.shade_smooth(); return o
def cyl(name, loc, radius, depth, material):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=depth, location=loc); o=bpy.context.object; o.name=name; o.data.materials.append(material); b=o.modifiers.new("Rounded edges","BEVEL"); b.width=.08; b.segments=3; o.modifiers.new("Normals","WEIGHTED_NORMAL"); return o
def clear():
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
def text_obj(body, loc, size, material):
    bpy.ops.object.text_add(location=loc, rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.body=body; o.data.size=size; o.data.extrude=.008; o.data.materials.append(material); return o
def setup_camera(target=(0,0,2.0), loc=(6,-11,5)):
    bpy.ops.object.camera_add(location=loc); c=bpy.context.object; c.rotation_euler=(Vector(target)-c.location).to_track_quat("-Z","Y").to_euler(); c.data.lens=48; scene.camera=c
    scene.camera.data.type="ORTHO"; scene.camera.data.ortho_scale=7.8
def lights():
    bpy.ops.object.light_add(type="AREA", location=(1,-5,8)); l=bpy.context.object; l.data.energy=950; l.data.shape="DISK"; l.data.size=6; l.rotation_euler=(Vector((0,0,2))-l.location).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.light_add(type="POINT", location=(-2,-1,3)); bpy.context.object.data.energy=220; bpy.context.object.data.color=(.12,.48,1)
def boy(x=-1.0,z=0):
    sphere("Boy head",(x,0,z+2.35),(.42,.38,.48),skin)
    sphere("Hair",(x,0,z+2.68),(.44,.4,.26),dark)
    sphere("Eye",(x-.14,-.36,z+2.4),(.045,.03,.06),gold); sphere("Eye",(x+.14,-.36,z+2.4),(.045,.03,.06),gold)
    sphere("Coat",(x,0,z+1.35),(.48,.32,.72),coat)
    for dx in (-.22,.22):
        cyl("Leg",(x+dx,0,z+.48),.15,.75,dark); sphere("Boot",(x+dx,-.1,z+.12),(.22,.34,.14),dark)
    for dx in (-.55,.55):
        arm=cyl("Sleeve",(x+dx,0,z+1.5),.14,.85,coat); arm.rotation_euler[1]=dx*.25
        sphere("Hand",(x+dx*1.1,-.03,z+1.08),(.13,.13,.14),skin)
def bottle(x=1.1,z=1.2,scale=1):
    body=sphere("Glass bottle",(x,0,z),(.52*scale,.42*scale,.9*scale),glass)
    cyl("Bottle neck",(x,0,z+.82*scale),.19*scale,.36*scale,glass)
    cyl("Golden cork",(x,0,z+1.04*scale),.2*scale,.16*scale,gold)
    for i in range(3):
        sphere("Captured thunder",(x-.12+i*.12,-.42*scale,z-.1+i*.28),(.08,.05,.12),white)
def clouds():
    for x,z,s in [(-2,4,.9),(-.8,4.5,1.1),(1,4.1,.8),(2.3,4.6,1.0)]:
        for dx,dz,r in [(0,0,.7),(.55,.15,.55),(-.5,.1,.5)]:
            sphere("Storm cloud",(x+dx,.5,z+dz),(r,.55,r*.65),cloud)
def ground():
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.08)); bpy.context.object.data.materials.append(navy)
def lightning():
    pts=[(-.6,.1,4.8),(-.2,.05,4.1),(-.45,0,3.65),(.1,-.05,2.9)]
    for a,b in zip(pts,pts[1:]):
        d=Vector(b)-Vector(a); mid=(Vector(a)+Vector(b))/2
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=.035, depth=d.length, location=mid)
        o=bpy.context.object; o.data.materials.append(white); o.rotation_euler=d.to_track_quat("Z","Y").to_euler()
def render_frame(i, tagline, action):
    clear(); ground(); clouds(); boy()
    if action=="storm": lightning()
    if action in ("find","capture","hero"): bottle(1.25,1.35,1.0 if action!="hero" else 1.25)
    if action=="capture":
        lightning()
    if action=="hero":
        for j in range(3):
            bpy.ops.mesh.primitive_torus_add(major_radius=1.2+j*.35, minor_radius=.018, location=(1.2,.4,1.4+j*.2), rotation=(math.pi/2,0,0))
            bpy.context.object.data.materials.append(gold)
    if action=="village":
        for x in (-2.7,2.6):
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=.85, radius2=0, depth=1.8, location=(x,.5,.9)); bpy.context.object.data.materials.append(blue)
            cyl("Cottage",(x,.5,.35),.65,.7,cloud)
    text_obj(tagline,(-2.6,-1.3,5.35),.28,gold)
    setup_camera((0,0,2.35),(6,-12,5.0)); lights()
    scene.render.filepath=os.path.join(OUT,f"shot_{i:02d}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED",scene.render.filepath)

shots=[("A BOY. A STORM.","village"),("THUNDER FELL FROM THE SKY.","storm"),("HE FOUND IT IN A BOTTLE.","find"),("THE SKY WENT SILENT.","capture"),("SO HE GAVE THE THUNDER BACK.","hero")]
for i,(caption,action) in enumerate(shots,1): render_frame(i,caption,action)
