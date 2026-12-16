"""Five stylized Tall Tale 3D story frames: The Girl Who Was Mailed to Grandma."""
import bpy, math, os
from mathutils import Vector
OUT=os.path.abspath("output/shots"); os.makedirs(OUT,exist_ok=True)
scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {x.identifier for x in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
scene.render.resolution_x=540; scene.render.resolution_y=960; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.view_settings.view_transform="Standard"
scene.view_settings.look="AgX - Medium High Contrast" if "AgX - Medium High Contrast" in [x.name for x in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items] else "Medium High Contrast"
def material(name,color,emission=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1); p.inputs["Roughness"].default_value=.72
 if emission: p.inputs["Emission Color"].default_value=(*color,1); p.inputs["Emission Strength"].default_value=emission
 return m
sky=material("Sunny sky",(.32,.68,.91)); grass=material("Grass",(.22,.53,.25)); cream=material("Post office cream",(.91,.75,.48)); red=material("Postal red",(.73,.12,.10)); blue=material("May blue coat",(.10,.31,.75)); skin=material("Warm cartoon skin",(.95,.62,.40)); ink=material("Ink",(.025,.025,.04)); white=material("White",(.98,.95,.84)); gold=material("Stamps gold",(.98,.65,.08)); wood=material("Warm wood",(.42,.20,.09)); trainmat=material("Train green",(.07,.31,.22))
def cube(name,loc,scale,mat,bevel=.04):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat)
 if bevel: b=o.modifiers.new("Soft rounded edges","BEVEL"); b.width=bevel; b.segments=3; o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
 return o
def sphere(name,loc,scale,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc); o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o
def txt(body,loc,size,mat):
 bpy.ops.object.text_add(location=loc,rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.body=body; o.data.size=size; o.data.extrude=.003; o.data.materials.append(mat); return o
def toon(x=-.8,y=-.5,coat=blue,kid=False,pose="stand"):
 # A flat, camera-facing cartoon cut-out: 2D face and limbs in a 3D set.
 sphere("Cartoon head",(x,y,2.15 if kid else 2.35),(.48,.10,.50),skin)
 sphere("Hair",(x,y-.015,2.55 if kid else 2.75),(.49,.12,.25),ink)
 cube("Cartoon torso",(x,y,1.35 if kid else 1.48),(.62,.13,.88 if kid else 1.05),coat,.12)
 for dx in (-.18,.18):
  sphere("Eye",(x+dx,y-.11,2.22 if kid else 2.42),(.055,.035,.075),ink)
 sphere("Smile",(x,y-.13,1.98 if kid else 2.16),(.12,.025,.035),red)
 for dx in (-.22,.22):
  cube("Leg",(x+dx,y, .65),(.14,.14,.75),ink,.05)
  cube("Shoe",(x+dx,y-.08,.25),(.30,.28,.13),wood,.05)
 for dx in (-.42,.42):
  arm=cube("Arm",(x+dx,y,1.55),(.14,.14,.72),coat,.06); arm.rotation_euler[1]=dx*.32
  sphere("Hand",(x+dx*1.15,y,1.18),(.10,.09,.10),skin)
def reset():
 bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
def camera():
 bpy.ops.object.camera_add(location=(0,-15,5.2)); c=bpy.context.object; c.rotation_euler=(Vector((0,0,2.2))-c.location).to_track_quat("-Z","Y").to_euler(); c.data.type="ORTHO"; c.data.ortho_scale=8.5; scene.camera=c
def light():
 bpy.ops.object.light_add(type="AREA",location=(-4,-6,9)); l=bpy.context.object; l.data.energy=1100; l.data.shape="DISK"; l.data.size=7; l.rotation_euler=(Vector((0,0,1))-l.location).to_track_quat("-Z","Y").to_euler()
def base():
 scene.world.color=(.35,.48,.62)
 cube("Ground",(0,0,-.2),(30,30,.3),grass)
 cube("Horizon sky",(0,5,5),(30,.2,12),sky,0)
def post_office():
 cube("Post office",(0,2,2.1),(7,.8,4.5),cream)
 cube("Red awning",(0,1.5,3.6),(7,.8,.35),red)
 for x in (-2.4,2.4): cube("Window",(x,1.55,2.35),(1.1,.08,1.35),sky)
 cube("Door",(0,1.5,1.55),(1.1,.1,2.1),wood)
 txt("POST OFFICE",(-1.65,1.42,4.05),.42,red)
def scene_frame(i,title,kind):
 reset(); base()
 if kind in ("post","stamps"): post_office()
 if kind=="post":
  toon(-1.4,-.7,blue,True); cube("Counter",(1.2,-.2,1.15),(2.7,.8,.35),wood); toon(2.2,-.6,red)
  txt("CAN I MAIL HER?",-2.25,-1 if False else -1,.001,white) if False else None
 if kind=="journey":
  # 3D rail yard and train
  for x in (-2.8,2.8): cube("Rail",(x,1,.1),(.12,14,.12),ink)
  for z in range(12): cube("Sleeper",(0,-5+z,.02),(7,.18,.12),wood)
  cube("Mail train",(0,2,1.25),(5,2.4,2.1),trainmat,.2)
  for x in (-1.4,1.4): sphere("Train wheel",(x,.65,.3),(.48,.18,.48),ink)
  txt("RAILWAY MAIL",( -2.15,.72,2.6),.3,white)
  toon(-1.8,-1.2,blue,True); sphere("Parcel sack",(1.8,-.5,1.1),(.65,.5,.8),wood)
 if kind=="limit":
  post_office(); toon(-1.5,-.7,blue,True); cube("Scale base",(1,-.3,.45),(1.5,.8,.25),ink); cube("Scale post",(1,-.3,1.1),(.12,.12,1.1),gold); sphere("Scale dial",(1,-.4,1.75),(.45,.1,.45),white); txt("48.5 lb",.45,-.48,2.15,.23,red) if False else None
 if kind=="grandma":
  cube("Grandma cottage",(0,2,1.6),(5,.8,3.2),cream); bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=3.1,radius2=0,depth=2,location=(0,2,4)); bpy.context.object.data.materials.append(red)
  cube("Front door",(0,1.5,1.25),(.9,.1,2),wood); toon(-1.3,-.7,blue,True); toon(1.35,-.7,red)
 if kind=="ban":
  post_office(); toon(-1.5,-.7,blue,True); cube("Notice board",(1.8,-.2,2.2),(1.7,.2,2),wood); txt("NO PEOPLE\nAS MAIL",(1.1,-.34,2.45),.28,white)
 txt(title,(-2.45,-2.0,5.6),.30,red)
 camera(); light(); scene.render.filepath=os.path.join(OUT,f"shot_{i:02d}.png"); bpy.ops.render.render(write_still=True); print("RENDERED",scene.render.filepath)
shots=[
 ("1914: MAILED TO GRANDMA","post"),
 ("CHEAPER THAN A TRAIN TICKET","journey"),
 ("UNDER THE 50-POUND LIMIT","limit"),
 ("73 MILES IN THE MAIL CAR","grandma"),
 ("PEOPLE BANNED. CHICKS? STILL OK.","ban")
]
for i,(title,kind) in enumerate(shots,1): scene_frame(i,title,kind)
