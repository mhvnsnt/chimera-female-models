import bpy, sys, os, json, math
from mathutils import Vector

BASE = os.path.dirname(os.path.abspath(__file__))
MODELS = [
    ('lucia_base', 'base.n1.glb', 'base_hair.glb'),
    ('lucia_v2', 'lucia_v2.glb', 'base_hair.glb'),
    ('zaria_luckett', 'zaria_luckett_shaped.glb', 'zaria_luckett_hair.glb'),
    ('bae_luxe', 'nastydimez_baelux_shaped.glb', 'nastydimez_baelux_hair.glb'),
    ('roxy', 'nastydimez_roxyrashad_shaped.glb', 'nastydimez_roxyrashad_hair.glb'),
    ('mandy', 'mandy_shaped.glb', 'mandy_hair.glb'),
    ('sexyy_red', 'tal_sr_shaped.glb', 'tal_sr_hair.glb'),
    ('vicki', 'vicki_shaped.glb', 'vicki_hair.glb'),
    ('valentina', 'valentina_shaped.glb', 'valentina_hair.glb'),
    ('stripclub_dancers', 's_f_x_pg_stripclubdancers_00.n1.glb', 's_f_x_pg_stripclubdancers_00_hair.glb'),
    ('dancer_nine1nine', 's_f_y_aa_dancernine1nine_00.n1.glb', 's_f_y_aa_dancernine1nine_00_hair.glb'),
]
only = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else None

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def setup_scene():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = 500
    try: sc.eevee.taa_render_samples = 16
    except Exception: pass
    sc.render.resolution_y = 750
    sc.render.film_transparent = False
    world = bpy.data.worlds.new('W'); sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.12, 0.12, 0.14, 1)
    bg.inputs[1].default_value = 1.0
    # lights
    for loc, energy in [((3,-4,4), 1200), ((-3,-2,3), 600), ((0,4,3), 800)]:
        ld = bpy.data.lights.new('L', 'POINT'); ld.energy = energy
        lo = bpy.data.objects.new('L', ld); lo.location = loc
        sc.collection.objects.link(lo)
    cam = bpy.data.cameras.new('C'); cam.lens = 50
    co = bpy.data.objects.new('C', cam); sc.collection.objects.link(co)
    sc.camera = co
    return co

def look_at(co, loc, target):
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

for name, base_file, hair_file in MODELS:
    if only and name not in only:
        continue
    clear()
    co = setup_scene()
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(BASE, 'decoded', base_file))
    body_objs = [o for o in bpy.data.objects if o not in before]
    try:
        bpy.ops.import_scene.gltf(filepath=os.path.join(BASE, 'decoded', hair_file))
    except Exception as e:
        print('HAIR_FAIL', name, e)
    for o in bpy.data.objects:
        if o.name.startswith('Icosphere'): o.hide_render = True
    bpy.context.view_layer.update()
    # bounds from body meshes (evaluated)
    dg = bpy.context.evaluated_depsgraph_get()
    verts = []
    for o in body_objs:
        if o.type != 'MESH' or o.name.startswith('Icosphere'):
            continue
        eo = o.evaluated_get(dg)
        me = eo.to_mesh()
        mw = eo.matrix_world
        for v in me.vertices:
            w = mw @ v.co
            verts.append([w.x, w.y, w.z])
        eo.to_mesh_clear()
    import numpy as np
    arr = np.array(verts, dtype=np.float32)
    np.save(os.path.join(BASE, name + '_verts.npy'), arr)
    mn, mx = arr.min(axis=0), arr.max(axis=0)
    center = (mn + mx) / 2
    height = float(mx[2] - mn[2])
    print('MODEL', name, 'verts', len(arr), 'min', mn.tolist(), 'max', mx.tolist())
    dist = height * 1.45
    views = {
        'front': (center[0], center[1] - dist, center[2]),
        'back': (center[0], center[1] + dist, center[2]),
        'side': (center[0] + dist, center[1], center[2]),
    }
    for view, loc in views.items():
        look_at(co, loc, (center[0], center[1], center[2]))
        bpy.context.scene.render.filepath = os.path.join(BASE, f'{name}_{view}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDERED', name, view)
print('ALL_DONE')
