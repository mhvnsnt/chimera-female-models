import struct, json, math, os
BASE = os.path.dirname(os.path.abspath(__file__))
# slider -> (pose name at +1, amount applied v2); negative uses -1 pose if exists
SLIDERS = {
 'Butt: shape': ('gcbutt', 0.4),
 'Chest: height': ('gcbreastheight', -0.4),
 'Chest: lift': ('gccleavage', 0.0),
 'Chest: volume': ('gcbreasts', 1.0),
 'Thigh: upper width': ('gchipwidth', 0.7),
}
for part in ['back','belly','biceps','butt','calf','chest','forearm','hip','neck','shoulder','thigh','triceps','upperarm']:
    SLIDERS['Muscle: '+part] = ('gcmuscle'+part, 1.0)
for part in ['back','belly','butt','calf','chest','forearm','hip','neck','shoulder','thigh','upperarm']:
    SLIDERS['Weight: '+part] = ('gcweight'+part, 1.0)

def load_pose(name):
    p = os.path.join(BASE, 'assets', 'poses', name + '.json')
    return json.load(open(p))['bones'] if os.path.exists(p) else {}

def qmul(a, b):
    x1,y1,z1,w1 = a; x2,y2,z2,w2 = b
    return [w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2,
            w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2]
def qinv(q):
    return [-q[0],-q[1],-q[2],q[3]]
def qslerp(q, t):
    # interpolate identity -> q by t
    w = max(-1.0, min(1.0, q[3]))
    if w < 0:
        q = [-c for c in q]; w = -w
    ang = math.acos(w)
    if ang < 1e-6:
        return [0,0,0,1.0]
    s = math.sin(ang*t)/math.sin(ang)
    return [q[0]*s, q[1]*s, q[2]*s, math.cos(ang*t)]

SLIDERS['Muscle: obliques']=('gcmusclemuffin',1.0)
SLIDERS['Weight: obliques']=('gcweightmuffin',1.0)
# key build sliders only: full 29-slider delta stacking compounds parent-bone scales and explodes the mesh;
# game applies kits, viewer applies one shape pose. This is a visual approximation of the v2 build.
KEEP={'Butt: shape','Thigh: upper width','Muscle: butt','Muscle: hip','Muscle: thigh','Weight: butt','Weight: hip','Weight: thigh'}
SLIDERS={k:v for k,v in SLIDERS.items() if k in KEEP}
neutral = load_pose('neutral')
# combined delta per bone
delta = {}
used, missing = [], []
for slider, (pose, amt) in SLIDERS.items():
    if amt == 0:
        continue
    sign = '+1'
    bones = load_pose(pose + sign)
    if not bones:
        missing.append((slider, pose+sign)); continue
    used.append((slider, pose+sign, amt))
    t_amt = amt*0.6
    for name, x in bones.items():
        n = neutral.get(name, {'t':[0,0,0],'r':[0,0,0,1],'s':[1,1,1]})
        d = delta.setdefault(name, {'t':[0.0,0.0,0.0], 'r':[0,0,0,1.0], 's':[1.0,1.0,1.0]})
        for i in range(3):
            d['t'][i] += (x['t'][i] - n['t'][i]) * t_amt
            ratio = x['s'][i] / n['s'][i] if n['s'][i] else 1.0
            d['s'][i] *= ratio ** t_amt
        dq = qmul(x['r'], qinv(n['r']))
        d['r'] = qmul(qslerp(dq, t_amt), d['r'])
print('used', used)
print('missing', missing)

src = os.path.join(BASE, 'decoded', 'base.n1.glb')
d = open(src, 'rb').read()
ln = struct.unpack('<I', d[12:16])[0]
g = json.loads(d[20:20+ln])
rest = len(d) - (20+ln)
tail = d[20+ln:]
applied = 0
for node in g['nodes']:
    name = node.get('name')
    if name in delta:
        dd = delta[name]
        t = node.get('translation', [0,0,0]); r = node.get('rotation', [0,0,0,1]); s = node.get('scale', [1,1,1])
        node['translation'] = [t[i] + dd['t'][i] for i in range(3)]
        node['rotation'] = qmul(dd['r'], r)
        node['scale'] = [s[i] * dd['s'][i] for i in range(3)]
        applied += 1
print('bones applied', applied, 'of', len(delta))
js = json.dumps(g).encode()
js += b' ' * ((4 - len(js) % 4) % 4)
total = 12 + 8 + len(js) + rest
out = os.path.join(BASE, 'decoded', 'lucia_v2.glb')
with open(out, 'wb') as f:
    f.write(b'glTF' + struct.pack('<II', 2, total))
    f.write(struct.pack('<I', len(js)) + b'JSON' + js)
    f.write(tail)
print('wrote', out)
