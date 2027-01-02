"""Studio renders from the GLB. Run with bpy 4.5, e.g. python render.py Inside."""
import argparse
from math import cos, sin, pi
from pathlib import Path

import bpy
from mathutils import Vector

OUT = Path(__file__).resolve().parents[2]/'docs/assembly'
# Offset from target to camera, target, orthographic width, hidden groups.
OPEN = ['front','mask','lid']
VIEWS = {
    'Exterior': ((.341,-1,.082),(245,103,149),589,[]),
    'Edging': ((.78,-1,.68),(443,34,260),181,[]),
    'Inside': ((-.315,-1,.29),(245,91,150),635,OPEN+['sides']),
    'Paper': ((-.24,-1,.61),(245,94,157),669,OPEN+['sides']),
    'Drive': ((.56,1,.53),(245,108,130),706,OPEN+['back','sides']),
    'Power': ((-.30,1,1.06),(285,174,120),397,OPEN+['back','sides']),
    'Panel': ((-.28,1,.25),(333,221,51),153,[]),
    'Adapter': ((-.34,1,1.05),(188,258,48),461,[]),
    'Controller': ((-.20,-1,.15),(233,147,230),182,
                   OPEN+['sides','back','base','reels','paper','transport','motors','optics','display']),
    'Reader': ((0,-1,.008),(245,53,87),230,OPEN+['sides','display']),
    'Threading': ((-.55,-1,1.2),(129,78,74),312,OPEN+['sides','display']),
    'Exploded': ((.86,-1,.65),(245,70,184),1190,['mask']),
    'Front': ((0,-1,0),(245,85,150),550,[]),
}
ap = argparse.ArgumentParser()
ap.add_argument('views', nargs='*', default=list(VIEWS))
ap.add_argument('--width',type=int,default=2160)
ap.add_argument('--samples',type=int,default=28)
ap.add_argument('--threads',type=int,help='Limit CPU threads when rendering alongside the motion viewer')
ap.add_argument('--out',type=Path,default=OUT)
ap.add_argument('--save',type=Path)
args = ap.parse_args()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(OUT/'Turing-01.glb'))
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
if args.threads:
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = args.threads
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.cycles.transparent_max_bounces = 10
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 3
scene.cycles.sample_clamp_indirect = 4
scene.render.resolution_x = args.width
scene.render.resolution_y = round(args.width*2/3)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.color_depth = '8'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = -.52
scene.world = bpy.data.worlds.new('Softbox surround')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (.81,.84,.95,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = .29


def light(name, pos, target, power, size, color=(1,1,1), height=None):
    data = bpy.data.lights.new(name=name,type='AREA')
    data.energy, data.color, data.size = power, color, size/1000
    if height:
        data.shape = 'RECTANGLE'
        data.size_y = height/1000
    obj = bpy.data.objects.new(name,data)
    obj.location = Vector(pos)/1000
    obj.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    scene.collection.objects.link(obj)
    return obj


def surface(m):
    """Native materials preserve all GLB colors, with optical and grain refinements."""
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    ps = nodes.get('Principled BSDF')
    if not ps:
        return
    rgb = list(ps.inputs['Base Color'].default_value)
    if m.name in ('walnutPly','walnutEdge','blackEdgedDeck','espresso'):
        # Retain the GLB's mapped grain, bare inner faces and painted deck edge.
        ps.inputs['Coat Weight'].default_value = .16 if m.name.startswith('walnut') else .08
        ps.inputs['Coat Roughness'].default_value = .32
    elif m.name in ('wood','ply'):
        # Three noise scales, in real meters. Fine fibers follow the long grain.
        coords = nodes.new('ShaderNodeTexCoord')
        mapping = nodes.new('ShaderNodeVectorMath')
        mapping.operation = 'MULTIPLY'
        mapping.inputs[1].default_value = (3,32,57)
        link(coords.outputs['Object'],mapping.inputs[0])
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 3.8
        noise.inputs['Detail'].default_value = 4
        noise.inputs['Roughness'].default_value = .62
        noise.inputs['Distortion'].default_value = .16
        link(mapping.outputs[0],noise.inputs['Vector'])
        grain = nodes.new('ShaderNodeValToRGB')
        ramp = grain.color_ramp
        ramp.elements.remove(ramp.elements[1])
        ramp.elements[0].position = .15
        for i,(at,k) in enumerate([(.15,.58),(.39,.87),(.52,1.07),(.62,.94),(.69,1.13),(.87,1.17)]):
            el = ramp.elements.new(at) if i else ramp.elements[0]
            el.color = [v*k for v in rgb[:3]]+[1]
        link(noise.outputs[0],grain.inputs[0])
        link(grain.outputs[0],ps.inputs['Base Color'])
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Distance'].default_value = .000045
        bump.inputs['Strength'].default_value = .22
        link(noise.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],ps.inputs['Normal'])
    elif m.name in ['smoke','clear','knob']:
        # Thin windows. Avoid a second absorption pass on the inner face.
        ps.inputs['Alpha'].default_value = 1
        ps.inputs['Base Color'].default_value = (.012,.009,.008,1)
        ps.inputs['Roughness'].default_value = .13
        ps.inputs['Specular IOR Level'].default_value = .7
        through = nodes.new('ShaderNodeBsdfTransparent')
        through.inputs[0].default_value = dict(smoke=(.86,.84,.81,1),clear=(.995,1,1,1),
                                              knob=(.89,.92,.93,1))[m.name]
        mix = nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value = dict(smoke=.155,clear=.055,knob=.33)[m.name]
        link(through.outputs[0],mix.inputs[1])
        link(ps.outputs[0],mix.inputs[2])
        link(mix.outputs[0],next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    elif m.name == 'mirror':
        ps.inputs['Base Color'].default_value = (.95,.98,1,1)
        ps.inputs['Roughness'].default_value = .012
        ps.inputs['Metallic'].default_value = 1
    elif m.name in ('lit','light'):
        ps.inputs['Emission Strength'].default_value = 7 if m.name=='light' else 13
    elif m.name == 'amber':
        ps.inputs['Coat Weight'].default_value = .62
    elif m.name == 'paper':
        ps.inputs['Subsurface Weight'].default_value = 0
        ps.inputs['Emission Color'].default_value = (1,.96,.86,1)
        ps.inputs['Emission Strength'].default_value = .06


for m in bpy.data.materials:
    surface(m)

# Break the sharpest sawn and machined edges for small specular highlights.
for ob in list(scene.objects):
    if ob.type != 'MESH':
        continue
    material = ob.data.materials[0].name
    amount = {'wood':.55,'ply':.65,'walnutPly':.08,'walnutEdge':.09,'blackEdgedDeck':.65,'brassScrew':.12,
              'ivory':.22,'pla':.15,'ink':.13,'steel':.12,
              'aluminum':.2,'black':.15,'rubber':.2,'brass':.11}.get(material,0)
    if amount and len(ob.data.polygons)<32000 and min(ob.dimensions)>.0004:
        bevel = ob.modifiers.new('Edge softening','BEVEL')
        bevel.width, bevel.segments, bevel.harden_normals = amount/1000, 3, True
        bevel.limit_method = 'ANGLE'
        bevel.angle_limit = .77

bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.00004))
floor = bpy.context.object
floor.name = 'Studio floor'
mat = bpy.data.materials.new('Seamless warm grey')
mat.use_nodes = True
mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.57,.53,.47,1)
mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .84
floor.data.materials.append(mat)
# A curved paper backdrop for the product views. Hide it for rear views.
verts, faces = [], []
for i in range(33):
    a = pi*i/64
    verts.extend((x, .41+.32*sin(a), .32*(1-cos(a))) for x in (-3,3))
    if i:
        faces.append((2*i-2,2*i-1,2*i+1,2*i))
verts.extend([(-3,.73,3),(3,.73,3)])
faces.append((64,65,67,66))
sweep = bpy.data.meshes.new('Studio cove')
sweep.from_pydata(verts,[],faces)
sweep.update()
backdrop = bpy.data.objects.new('Studio cove',sweep)
scene.collection.objects.link(backdrop)
sweep.materials.append(mat)
for polygon in sweep.polygons:
    polygon.use_smooth = True
light('Key', (-225,-405,685),(225,70,125), 10.3, 455,(1,.89,.76))
light('Fill', (800,-270,420),(280,80,120), 2.8, 520,(.84,.92,1))
light('Rim', (655,510,650),(280,80,180), 6.8, 385,(1,.94,.84))
light('Overhead', (100,0,880),(245,100,0), 3.8, 530,(1,1,1))
light('Reader wash', (245,32,61),(245,54,53), .008, 69,(1,.91,.75),5)
light('Mark wash', (245,97,76),(245,74,53), .009, 53,(.93,.97,1),6)
window = light('Window fill', (245,17,248),(245,76,165), .19, 305,(1,.91,.78),12)
camera = bpy.data.cameras.new('Assembly camera')
cam = bpy.data.objects.new(camera.name,camera)
scene.collection.objects.link(cam)
scene.camera = cam
camera.type = 'ORTHO'
camera.clip_start = .005
camera.clip_end = 100
for view in args.views:
    direction, target, width, hidden = VIEWS[view]
    for obj in scene.objects:
        if obj.parent:
            obj.hide_render = (obj.parent.name in hidden or
                               (view!='Adapter' and obj.parent.name=='adapter') or
                               (view=='Paper' and 'female half' in obj.name))
            shifts = {
                'front': (0,-290,0), 'back': (0,184,0), 'lid': (0,0,152), 'base': (0,0,-82),
                'reels': (0,-135 if 'female half' in obj.name else 46,0),
                'display': (0,-88,0), 'motors': (0,88,0), 'electronics': (0,117,0),
                'power': (0,117,0),
                'sides': (115 if obj.bound_box[0][0]>.245 else -115,0,0)
            }
            offset = shifts.get(obj.parent.name,(0,0,0)) if view=='Exploded' else (0,0,0)
            obj.location = Vector(offset)/1000
    floor.location.z = -.08204 if view=='Exploded' else -.00004
    window.hide_render = 'front' in hidden
    floor.hide_render = view in ('Reader','Front')
    backdrop.hide_render = view not in ('Exterior','Front')
    backdrop.location.z = -.12 if view=='Front' else 0
    cam.location = Vector(target)/1000+Vector(direction).normalized()*1.35
    cam.rotation_euler = (-Vector(direction)).to_track_quat('-Z','Y').to_euler()
    camera.ortho_scale = width/1000
    scene.render.filepath = str(args.out.resolve()/(view+'.png'))
    if args.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(args.save.resolve()))
    bpy.ops.render.render(write_still=True)
