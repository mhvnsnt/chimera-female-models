import bpy, sys, os, json, math, struct
from mathutils import Vector, Quaternion, Matrix
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, 'fixed')
os.makedirs(OUT, exist_ok=True)

# name, npc glb (decoded), hair glb, slider dict source key, skin factor srgb or None, donor body?
MODELS = [
    ('lucia_base', 'base.n1.glb', 'base_hair.glb', {}, None, False),
    ('lucia_v2', '../shaped2/lucia_v2_full.glb', 'base_hair.glb', 'LUCIA_V2', None, False),
    ('zaria_luckett', '../shaped2/zaria_luckett_npc.glb', 'zaria_luckett_hair.glb', 'zaria_luckett', (0.369,0.259,0.220), True),
    ('bae_luxe', '../shaped2/nastydimez_baelux_npc.glb', 'nastydimez_baelux_hair.glb', 'nastydimez_baelux', (0.369,0.259,0.220), True),
    ('roxy', '../shaped2/nastydimez_roxyrashad_npc.glb', 'nastydimez_roxyrashad_hair.glb', 'nastydimez_roxyrashad', (0.369,0.259,0.220), True),
    ('mandy', '../shaped2/mandy_npc.glb', 'mandy_hair.glb', 'mandy', (0.678,0.525,0.478), True),
    ('sexyy_red', '../shaped2/tal_sr_npc.glb', 'tal_sr_hair.glb', 'tal_sr', (0.369,0.259,0.220), True),
    ('vicki', '../shaped2/vicki_npc.glb', 'vicki_hair.glb', 'vicki', (0.725,0.604,0.576), True),
    ('valentina', '../shaped2/valentina_npc.glb', 'valentina_hair.glb', 'valentina', (0.678,0.525,0.478), True),
    ('stripclub_dancers', 's_f_x_pg_stripclubdancers_00.n1.glb', 's_f_x_pg_stripclubdancers_00_hair.glb', {}, None, False),
    ('dancer_nine1nine', 's_f_y_aa_dancernine1nine_00.n1.glb', 's_f_y_aa_dancernine1nine_00_hair.glb', {}, None, False),
]
only = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else None
npc_vals = json.load(open(os.path.join(BASE, 'npc_slider_values.json')))

POSE = {'Butt: shape':'gcbutt','Chest: height':'gcbreastheight','Chest: lift':'gccleavage',
 'Chest: volume':'gcbreasts','Hip: height':'gchipheight','Thigh: upper width':'gchipwidth'}
for p in ['back','belly','biceps','butt','calf','chest','forearm','hip','neck','shoulder','thigh','triceps','upperarm']:
    POSE['Muscle: '+p] = 'gcmuscle'+p
POSE['Muscle: obliques'] = 'gcmusclemuffin'
for p in ['back','belly','butt','calf','chest','forearm','hip','neck','shoulder','thigh','upperarm']:
    POSE['Weight: '+p] = 'gcweight'+p
POSE['Weight: obliques'] = 'gcweightmuffin'

def load_pose(name):
    p = os.path.join(BASE, 'assets', 'poses', name + '.json')
    return json.load(open(p))['bones'] if os.path.exists(p) else {}
neutral = load_pose('neutral')

def region_damp(slider, base_damp):
    s = slider.lower()
    if any(k in s for k in ['butt','hip','thigh']): return base_damp
    if any(k in s for k in ['belly','oblique','muffin']): return base_damp*0.85
    if any(k in s for k in ['chest','breast','cleavage']): return base_damp*0.9
    if any(k in s for k in ['back']): return base_damp*0.9
    return base_damp*0.75

def compute_delta(sliders, base_damp):
    delta = {}
    for slider, amt in sliders.items():
        pose = POSE.get(slider)
        if not pose or amt == 0: continue
        sign = '+1' if amt > 0 else '-1'
        bones = load_pose(pose+sign) or load_pose(pose+'+1')
        if not bones: continue
        t = abs(amt) * region_damp(slider, base_damp)
        for name, x in bones.items():
            n = neutral.get(name, {'t':[0,0,0],'r':[0,0,0,1],'s':[1,1,1]})
            d = delta.setdefault(name, {'t':Vector((0,0,0)), 'r':Quaternion(), 's':Vector((1,1,1))})
            d['t'] += Vector([x['t'][i]-n['t'][i] for i in range(3)]) * t
            for i in range(3):
                ratio = x['s'][i]/n['s'][i] if n['s'][i] else 1.0
                if ratio > 0: d['s'][i] *= ratio**t
            qx = Quaternion((x['r'][3], x['r'][0], x['r'][1], x['r'][2]))
            qn = Quaternion((n['r'][3], n['r'][0], n['r'][1], n['r'][2]))
            dq = qx @ qn.inverted()
            d['r'] = dq.slerp(Quaternion(), 1-t) @ d['r'] if False else Quaternion().slerp(dq, t) @ d['r']
    # clamp scales for clean transitions
    for d in delta.values():
        for i in range(3):
            d['s'][i] = max(0.72, min(1.65, d['s'][i]))
    return delta

def apply_delta(armatures, delta):
    for arm in armatures:
        if arm.type != 'ARMATURE': continue
        for pb in arm.pose.bones:
            d = delta.get(pb.name)
            if not d: continue
            pb.location = pb.location + d['t']
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = d['r'] @ pb.rotation_quaternion
            pb.scale = Vector([pb.scale[i]*d['s'][i] for i in range(3)])

def srgb2lin(c):
    return ((c+0.055)/1.055)**2.4 if c > 0.04045 else c/12.92

def tint_materials(objs, factor):
    # multiply skin texture by ratio NPC tone / Lucia tone (approx sRGB 0.74,0.57,0.48)
    lucia = (0.74, 0.57, 0.48)
    ratio = [factor[i]/lucia[i] for i in range(3)]
    for o in objs:
        if o.type != 'MESH': continue
        for slot in o.material_slots:
            m = slot.material
            if not m or not m.use_nodes: continue
            m = m.copy(); slot.material = m
            for node in m.node_tree.nodes:
                if node.type == 'BSDF_PRINCIPLED':
                    bc = node.inputs['Base Color']
                    if bc.links:
                        mix = m.node_tree.nodes.new('ShaderNodeMixRGB')
                        mix.blend_type = 'MULTIPLY'; mix.inputs['Fac'].default_value = 1.0
                        mix.inputs['Color2'].default_value = (ratio[0], ratio[1], ratio[2], 1)
                        src = bc.links[0].from_socket
                        m.node_tree.links.new(src, mix.inputs['Color1'])
                        m.node_tree.links.new(mix.outputs['Color'], bc)
                    else:
                        c = bc.default_value
                        bc.default_value = (srgb2lin(factor[0]), srgb2lin(factor[1]), srgb2lin(factor[2]), 1)

def read_glb(path):
    d = open(path,'rb').read(); ln = struct.unpack('<I', d[12:16])[0]
    g = json.loads(d[20:20+ln]); off = 20+ln
    bln = struct.unpack('<I', d[off:off+4])[0]
    return g, d[off+8:off+8+bln]

def accessor(g, buf, idx):
    acc = g['accessors'][idx]; bv = g['bufferViews'][acc['bufferView']]
    comp = {5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}[acc['componentType']]
    ncomp = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[acc['type']]
    stride = bv.get('byteStride')
    off = bv.get('byteOffset',0)+acc.get('byteOffset',0)
    if stride and stride != np.dtype(comp).itemsize*ncomp:
        raw = np.frombuffer(buf, dtype=np.uint8, count=stride*acc['count'], offset=off).reshape(acc['count'], stride)
        arr = raw[:, :np.dtype(comp).itemsize*ncomp].copy().view(comp).reshape(-1, ncomp)
    else:
        arr = np.frombuffer(buf, dtype=comp, count=acc['count']*ncomp, offset=off).reshape(-1,ncomp)
    return arr

def add_hair(path, name):
    g, buf = read_glb(path)
    cu = bpy.data.curves.new(name+'_hair', 'CURVE')
    cu.dimensions = '3D'; cu.bevel_depth = 0.0013; cu.bevel_resolution = 0
    cu.resolution_u = 1
    colors = []
    total = 0
    for node in g['nodes']:
        if 'mesh' not in node: continue
        tr = np.array(node.get('translation',[0,0,0]), dtype=np.float64)
        sc = np.array(node.get('scale',[1,1,1]), dtype=np.float64)
        for pr in g['meshes'][node['mesh']]['primitives']:
            pos = accessor(g, buf, pr['attributes']['POSITION']).astype(np.float64)*sc + tr
            # glTF Y-up -> Blender Z-up: (x, -z, y)
            pos = np.stack([pos[:,0], -pos[:,2], pos[:,1]], axis=1)
            col = None
            if 'COLOR_0' in pr['attributes']:
                col = accessor(g, buf, pr['attributes']['COLOR_0']).astype(np.float64)
                if col.max() > 1.01: col = col/65535.0 if col.max() > 255 else col/255.0
            if 'indices' in pr:
                idx = accessor(g, buf, pr['indices']).reshape(-1,2)
            else:
                idx = np.arange(len(pos)-1).reshape(-1,2)
            # chain segments into strands
            nxt = {}
            starts = set(idx[:,0].tolist()); ends = set(idx[:,1].tolist())
            for a,b in idx: nxt[int(a)] = int(b)
            strand_starts = [s for s in starts if s not in ends]
            for si, s in enumerate(strand_starts):
                if si % 8 != 0: continue  # half density, bevel compensates
                pts = [s]; cur = s
                while cur in nxt and len(pts) < 40:
                    cur = nxt[cur]; pts.append(cur)
                if len(pts) < 2: continue
                sp = cu.splines.new('POLY'); sp.points.add(len(pts)-1)
                for i,p in enumerate(pts):
                    sp.points[i].co = (*pos[p], 1.0)
                if col is not None: colors.append(col[s][:3])
                total += 1
    ob = bpy.data.objects.new(name+'_hair', cu)
    bpy.context.collection.objects.link(ob)
    mat = bpy.data.materials.new(name+'_hairmat'); mat.use_nodes = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    if colors:
        c = np.median(np.array(colors), axis=0)
        bsdf.inputs['Base Color'].default_value = (float(c[0]), float(c[1]), float(c[2]), 1)
    bsdf.inputs['Roughness'].default_value = 0.55
    if colors:
        img = bpy.data.images.new(name+'_hairtex', 4, 4)
        px = [float(c[0]), float(c[1]), float(c[2]), 1.0]*16
        img.pixels = px
        tex = mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = img
        mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    cu.materials.append(mat)
    print('HAIR', name, 'strands', total)
    return ob

def setup_scene():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'
    sc.display.shading.show_cavity = False; sc.display.shading.show_shadows = True
    sc.display.shading.studiolight_rotate_z = 0.6
    try: sc.eevee.taa_render_samples = 64
    except Exception: pass
    sc.render.resolution_x = 750; sc.render.resolution_y = 1125
    sc.render.film_transparent = False
    world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.10,0.10,0.12,1); bg.inputs[1].default_value = 0.9
    for loc, energy, size in [((3,-4,4),900,3),((-3,-2,3),450,3),((0,4,3),650,3),((0,-1,5),350,4)]:
        ld = bpy.data.lights.new('L','AREA'); ld.energy = energy; ld.shape='DISK'; ld.size=size
        lo = bpy.data.objects.new('L',ld); lo.location = loc
        lo.rotation_euler = (Vector((0,0,0.9))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        sc.collection.objects.link(lo)
    cam = bpy.data.cameras.new('C'); cam.lens = 55
    co = bpy.data.objects.new('C',cam); sc.collection.objects.link(co); sc.camera = co
    return co

def look_at(co, loc, target):
    co.location = loc
    co.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()

LUCIA_V2 = {'Butt: shape':0.4,'Chest: height':-0.4,'Chest: lift':0.0,'Chest: volume':1.0,'Thigh: upper width':0.7}
for p in ['back','belly','biceps','butt','calf','chest','forearm','hip','neck','obliques','shoulder','thigh','triceps','upperarm']:
    LUCIA_V2['Muscle: '+p] = 1.0
for p in ['back','belly','butt','calf','chest','forearm','hip','neck','obliques','shoulder','thigh','upperarm']:
    LUCIA_V2['Weight: '+p] = 1.0

for name, glb, hair, key, factor, donor in MODELS:
    if only and name not in only: continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    co = setup_scene()
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(BASE,'decoded',glb))
    npc_objs = [o for o in bpy.data.objects if o not in before]
    donor_objs = []
    if donor:
        before = set(bpy.data.objects)
        donor_map={'zaria_luckett':'zaria_luckett','bae_luxe':'nastydimez_baelux','roxy':'nastydimez_roxyrashad','mandy':'mandy','sexyy_red':'tal_sr','vicki':'vicki','valentina':'valentina'}
        bpy.ops.import_scene.gltf(filepath=os.path.join(BASE,'shaped2',donor_map[name]+'_donor.glb'))
        donor_objs = [o for o in bpy.data.objects if o not in before]
        # donor: keep only upper+lower body meshes (largest two) + its armature; delete head/eyes/teeth
        donor_names=[o.name for o in donor_objs]
        keep = set(o for o in donor_objs if o.type=='MESH' and any(
            (s.material and s.material.name.startswith(('5e93d7','974fad'))) for s in o.material_slots))
        for o in donor_objs:
            if o.type=='MESH' and o not in keep:
                bpy.data.objects.remove(o, do_unlink=True)
        donor_objs = [bpy.data.objects[n] for n in donor_names if n in bpy.data.objects]
        # NPC: delete cut upper/lower (meshes whose material name starts 78189 or 5e93d, and lower 974fad)
        npc_names=[o.name for o in npc_objs]
        for o in list(npc_objs):
            if o.type != 'MESH': continue
            mats = [s.material.name if s.material else '' for s in o.material_slots]
            if any(m.startswith(('78189d','5e93d7','974fad')) for m in mats):
                bpy.data.objects.remove(o, do_unlink=True)
        npc_objs = [bpy.data.objects[n] for n in npc_names if n in bpy.data.objects]
        pass # donor texture as-is; tint mismatched head
    for o in bpy.data.objects:
        if o.name.startswith('Icosphere'): o.hide_render = True
    # shape
    if key == 'LUCIA_V2':
        sliders, damp = LUCIA_V2, 0.62
    elif isinstance(key, str) and key:
        sliders, damp = npc_vals.get(key, {}), 0.55
    else:
        sliders, damp = {}, 0
    print('STAGE shape',flush=True)
    if False and sliders:
        delta = compute_delta(sliders, damp)
        apply_delta([o for o in bpy.data.objects if o.type=='ARMATURE'], delta)
        print('SHAPE', name, len(delta), 'bones damp', damp)
    # Workbench TEXTURE mode: keep only base-color image node per material, make it active
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        keep = set()
        for node in m.node_tree.nodes:
            if node.type == 'BSDF_PRINCIPLED':
                bc = node.inputs['Base Color']
                if bc.links:
                    src = bc.links[0].from_node
                    # walk back through mix/multiply to image
                    stack = [src]
                    while stack:
                        n = stack.pop()
                        if n.type == 'TEX_IMAGE': keep.add(n.name)
                        for inp in n.inputs:
                            for l in inp.links: stack.append(l.from_node)
        for node in list(m.node_tree.nodes):
            if node.type == 'TEX_IMAGE' and node.name not in keep:
                m.node_tree.nodes.remove(node)
        for node in m.node_tree.nodes:
            if node.type == 'TEX_IMAGE':
                m.node_tree.nodes.active = node
    print('STAGE hair',flush=True)
    for o in bpy.data.objects:
        if o.type=='MESH':
            for p in o.data.polygons: p.use_smooth = True
    add_hair(os.path.join(BASE,'decoded',hair), name)
    print('STAGE update',flush=True)
    center = Vector((0, 0, -0.16)); height = 1.72; dist = height*1.5
    print('MODEL', name, flush=True)
    views = {'front':(center[0],center[1]-dist,center[2]),
             'back':(center[0],center[1]+dist,center[2]),
             'side':(center[0]+dist,center[1],center[2])}
    for view, loc in views.items():
        look_at(co, loc, tuple(center))
        bpy.context.scene.render.filepath = os.path.join(OUT, f'{name}_{view}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDERED', name, view, flush=True)
print('ALL_DONE')
