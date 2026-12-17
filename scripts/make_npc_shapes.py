import struct, json, math, os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, '..', 'save-garage-src', 'engine'))
import charlooksnpc
bs = json.load(open(os.path.join(BASE, '..', 'save-garage-src', 'engine', 'bodysliders.json')))
kit2 = {}
for s in bs['sliders']:
    for amt, kit in s['opts']:
        kit2[kit] = (s['name'], amt)

POSE = {
 'Butt: shape':'gcbutt','Chest: height':'gcbreastheight','Chest: lift':'gccleavage',
 'Chest: volume':'gcbreasts','Hip: height':'gchipheight','Thigh: upper width':'gchipwidth',
}
for p in ['back','belly','biceps','butt','calf','chest','forearm','hip','neck','shoulder','thigh','triceps','upperarm']:
    POSE['Muscle: '+p] = 'gcmuscle'+p
POSE['Muscle: obliques'] = 'gcmusclemuffin'
for p in ['back','belly','butt','calf','chest','forearm','hip','neck','shoulder','thigh','upperarm']:
    POSE['Weight: '+p] = 'gcweight'+p
POSE['Weight: obliques'] = 'gcweightmuffin'

def load_pose(name):
    p = os.path.join(BASE, 'assets', 'poses', name + '.json')
    return json.load(open(p))['bones'] if os.path.exists(p) else {}
def qmul(a,b):
    x1,y1,z1,w1=a; x2,y2,z2,w2=b
    return [w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2]
def qinv(q): return [-q[0],-q[1],-q[2],q[3]]
def qslerp(q,t):
    w=max(-1,min(1,q[3]))
    if w<0: q=[-c for c in q]; w=-w
    ang=math.acos(w)
    if ang<1e-6: return [0,0,0,1.0]
    s=math.sin(ang*t)/math.sin(ang)
    return [q[0]*s,q[1]*s,q[2]*s,math.cos(ang*t)]

neutral = load_pose('neutral')
def apply_shape(src, out, sliders, damp=1.0):
    delta={}
    for slider, amt in sliders.items():
        pose = POSE.get(slider)
        if not pose or amt==0: continue
        bones = load_pose(pose+'+1')
        if not bones: continue
        t_amt = amt*damp
        for name,x in bones.items():
            n = neutral.get(name, {'t':[0,0,0],'r':[0,0,0,1],'s':[1,1,1]})
            d = delta.setdefault(name, {'t':[0.,0.,0.],'r':[0,0,0,1.],'s':[1.,1.,1.]})
            for i in range(3):
                d['t'][i] += (x['t'][i]-n['t'][i])*t_amt
                ratio = x['s'][i]/n['s'][i] if n['s'][i] else 1.0
                if ratio>0: d['s'][i] *= ratio**t_amt
            d['r'] = qmul(qslerp(qmul(x['r'],qinv(n['r'])), t_amt), d['r'])
    d0=open(src,'rb').read()
    ln=struct.unpack('<I',d0[12:16])[0]; g=json.loads(d0[20:20+ln]); tail=d0[20+ln:]
    for node in g['nodes']:
        name=node.get('name')
        if name in delta:
            dd=delta[name]
            t=node.get('translation',[0,0,0]); r=node.get('rotation',[0,0,0,1]); s=node.get('scale',[1,1,1])
            node['translation']=[t[i]+dd['t'][i] for i in range(3)]
            node['rotation']=qmul(dd['r'],r)
            node['scale']=[s[i]*dd['s'][i] for i in range(3)]
    js=json.dumps(g).encode(); js+=b' '*((4-len(js)%4)%4)
    total=12+8+len(js)+len(tail)
    with open(out,'wb') as f:
        f.write(b'glTF'+struct.pack('<II',2,total))
        f.write(struct.pack('<I',len(js))+b'JSON'+js)
        f.write(tail)
    return len(delta)

# NPC slider values from charlooks body kits
vals={}
for row in charlooksnpc.LOOKS:
    id_,model,who,kind,name,outfits,face,hair,body,outfit=row
    v={}
    for kit in body.split():
        k=kit.split('.')[0]
        if k in kit2: v[kit2[k][0]]=kit2[k][1]
    vals[id_]=v
# presets for mandy/vicki/tal_sr/valentina may live in charlooksdata
import charlooksdata
for pr in charlooksdata.PRESETS:
    v={}
    for kit,state in pr.get('body',[]):
        if kit in kit2: v[kit2[kit][0]]=kit2[kit][1]
    if v: vals[pr['id']]=v

TARGETS = {
 'zaria_luckett':'zaria_luckett.n1.glb','nastydimez_baelux':'nastydimez_baelux.n1.glb',
 'nastydimez_roxyrashad':'nastydimez_roxyrashad.n1.glb','mandy':'mandy.n1.glb',
 'tal_sr':'tal_sr.n1.glb','vicki':'vicki.n1.glb','valentina':'valentina.n1.glb',
}
for id_, fn in TARGETS.items():
    v = vals.get(id_, {})
    print(id_, v)
    n = apply_shape(os.path.join(BASE,'decoded',fn), os.path.join(BASE,'decoded',fn.replace('.n1.glb','_shaped.glb')), v, damp=0.35)
    print(' shaped bones', n)
json.dump({k:vals.get(k,{}) for k in TARGETS}, open(os.path.join(BASE,'npc_slider_values.json'),'w'), indent=1)
