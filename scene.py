# BLACK STORE - Blender procedural scene (headless, Cycles CPU)
# Usage: blender -b -P scene.py -- --frames 1-600 --out render/frame_
import bpy, sys, math, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
def arg(name, default):
    return argv[argv.index(name)+1] if name in argv else default
FRAMES = arg("--frames", "1-600"); OUT = arg("--out", "render/frame_")
START, END = [int(x) for x in FRAMES.split("-")]
SAMPLES = int(arg("--samples", "32"))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = START, END
scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.device = "CPU"
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = OUT
scene.view_settings.view_transform = "Filmic"
world = bpy.data.worlds.new("World"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.02,0.0,0.01,1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.6

def mat(name, color, metallic=0.6, rough=0.25, emission=None, estr=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color,1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if emission:
        try:
            bsdf.inputs["Emission Color"].default_value = (*emission,1)
            bsdf.inputs["Emission Strength"].default_value = estr
        except KeyError:
            bsdf.inputs["Emission"].default_value = (*emission,1)
    return m

RED=mat("red",(0.7,0.02,0.05),0.7,0.2,(1,0.05,0.1),0.6)
WHITE=mat("white",(0.95,0.95,0.97),0.3,0.3)
DARK=mat("dark",(0.03,0.03,0.04),0.8,0.35)

def key(obj, frame, loc=None, rot=None, scale=None):
    if loc: obj.location=loc; obj.keyframe_insert("location",frame=frame)
    if rot: obj.rotation_euler=rot; obj.keyframe_insert("rotation_euler",frame=frame)
    if scale: obj.scale=scale; obj.keyframe_insert("scale",frame=frame)

# Floor reflective
bpy.ops.mesh.primitive_plane_add(size=40, location=(0,0,-2.2))
floor=bpy.context.object; floor.data.materials.append(mat("floor",(0.05,0.01,0.02),0.9,0.12))

# Logo 3D text
def text_obj(body, loc, size, material, extrude=0.18):
    bpy.ops.object.text_add(location=loc)
    o=bpy.context.object; o.data.body=body; o.data.align_x="CENTER"; o.data.align_y="CENTER"
    o.data.size=size; o.data.extrude=extrude; o.data.bevel_depth=0.02
    o.rotation_euler=(math.radians(90),0,0); o.data.materials.append(material)
    return o
logo=text_obj("BLACK", (0,0,1.1), 1.5, WHITE)
logo2=text_obj("STORE", (0,0,-0.55), 1.5, RED)
for o in (logo,logo2):
    key(o,1,loc=(o.location.x,6,o.location.z),rot=(math.radians(90),0,math.radians(-25)))
    key(o,90,loc=(0,0,o.location.z),rot=(math.radians(90),0,0))
    key(o,480,loc=(0,0,o.location.z),rot=(math.radians(90),0,0))
    key(o,600,loc=(0,-1,o.location.z+0.4),rot=(math.radians(90),0,0))

# Product discs / objects
products=[("ROBUX",(0.9,0.75,0.1)),("NITRO",(0.35,0.2,0.9)),("GAME PASS",(0.05,0.6,0.15)),("STEAM",(0.05,0.25,0.7)),("STREAMING",(0.85,0.05,0.1))]
discs=[]
for i,(name,color) in enumerate(products):
    ang=i/len(products)*math.tau
    bpy.ops.mesh.primitive_cylinder_add(radius=0.85, depth=0.22, vertices=64,
        location=(math.cos(ang)*3.2, math.sin(ang)*1.2, -0.2+ (i%2)*1.4))
    d=bpy.context.object; d.name=name
    d.data.materials.append(mat(name+"_mat",color,0.65,0.18,color,0.35))
    bev=d.modifiers.new("bev","BEVEL"); bev.width=0.05; bev.segments=3
    label=text_obj(name,(d.location.x,d.location.y-0.16,d.location.z),0.34,WHITE,0.03)
    label.parent=d
    discs.append(d)
    for f in range(1,601,60):
        a=ang+f/600*math.tau*1.5
        key(d,f,loc=(math.cos(a)*3.2,math.sin(a)*1.2,-0.2+(i%2)*1.4+math.sin(f/40+i)*0.25),
            rot=(math.radians(70),0,a))

# Particles: small emissive spheres animated
import random; random.seed(7)
for i in range(60):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(0.02,0.06), segments=8, ring_count=6,
        location=(random.uniform(-5,5),random.uniform(-2,3),random.uniform(-2,4)))
    p=bpy.context.object; p.data.materials.append(mat(f"p{i}",(1,0.15,0.2),0,0.4,(1,0.1,0.15),2.0))
    z=p.location.z
    key(p,1,loc=(p.location.x,p.location.y,z)); key(p,600,loc=(p.location.x,p.location.y+1,z+2.5))

# Lights
def light(name, typ, loc, energy, color):
    ld=bpy.data.lights.new(name,typ); ld.energy=energy; ld.color=color
    o=bpy.data.objects.new(name,ld); scene.collection.objects.link(o); o.location=loc; return o
light("key","AREA",(4,-6,6),1200,(1,0.9,0.9))
light("rim","AREA",(-5,3,4),900,(1,0.15,0.2))
light("fill","POINT",(0,-5,0),300,(0.7,0.8,1))

# Camera travelling/orbital, track empty
bpy.ops.object.empty_add(location=(0,0,0.3)); target=bpy.context.object
cam_data=bpy.data.cameras.new("cam"); cam=bpy.data.objects.new("Camera",cam_data)
scene.collection.objects.link(cam); scene.camera=cam; cam_data.lens=42
con=cam.constraints.new("TRACK_TO"); con.target=target; con.track_axis="TRACK_NEGATIVE_Z"; con.up_axis="UP_Y"
cam_keys=[(1,(0,-13,2.5)),(120,(-5,-10,1.5)),(240,(5,-9,3.5)),(360,(0,-6.5,0.8)),(480,(-3,-10,2)),(600,(0,-12,2.5))]
for f,loc in cam_keys: key(cam,f,loc=loc)

os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
print(f"BLACK STORE scene ready frames {START}-{END} samples {SAMPLES}")
if "--render" in argv:
    bpy.ops.render.render(animation=True)
