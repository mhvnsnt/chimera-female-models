#!/usr/bin/env python3
"""Compose viewer pose JSONs for Lucia preset builds from Save Garage slider
pose files (assets/poses/<slider>+1.json), same damped-delta method as
render_fixed.py compute_delta (region damp, scale clamp 0.72-1.65),
base damp 0.62 (Lucia v2 value). Output: poses2/lucia_max_butt.json,
poses2/lucia_max_bust.json in viewer setPose format {bones:{t,r,s}}."""
import json, os, math
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSE = {'Butt: shape':'gcbutt','Chest: height':'gcbreastheight','Chest: lift':'gccleavage',
 'Chest: volume':'gcbreasts','Hip: height':'gchipheight','Thigh: upper width':'gchipwidth'}
for p in ['back','belly','biceps','butt','calf','chest','forearm','hip','neck','shoulder','thigh','triceps','upperarm']:
    POSE['Muscle: '+p] = 'gcmuscle'+p
POSE['Muscle: obliques'] = 'gcmusclemuffin'
for p in ['back','belly','butt','calf','chest','forearm','hip','neck','shoulder','thigh','upperarm']:
    POSE['Weight: '+p] = 'gcweight'+p
POSE['Weight: obliques'] = 'gcweightmuffin'

def load(name):
    p = os.path.join(BASE,'assets','poses',name+'.json')
    return json.load(open(p))['bones'] if os.path.exists(p) else {}
neutral = load('neutral')

def region_damp(slider, base):
    s = slider.lower()
    if any(k in s for k in ['butt','hip','thigh']): return base
    if any(k in s for k in ['belly','oblique','muffin']): return base*0.85
    if any(k in s for k in ['chest','breast','cleavage']): return base*0.9
    if 'back' in s: return base*0.9
    return base*0.75

def qmul(a,b):  # xyzw
    x1,y1,z1,w1=a; x2,y2,z2,w2=b
    return [w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2,
            w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2]
def qinv(q):
    n=sum(c*c for c in q); return [-q[0]/n,-q[1]/n,-q[2]/n,q[3]/n]
def qslerp(q,t):  # from identity
    if q[3] < 0: q=[-c for c in q]
    w=max(-1,min(1,q[3])); ang=math.acos(w)
    if ang < 1e-6: return [0,0,0,1]
    s=math.sin(ang); f=math.sin(t*ang)/s
    return [q[0]*f,q[1]*f,q[2]*f,math.cos(t*ang)]

def compose(sliders, base_damp=0.62):
    delta={}
    for slider, amt in sliders.items():
        pose=POSE.get(slider)
        if not pose or amt==0: continue
        bones=load(pose+('+1' if amt>0 else '-1')) or load(pose+'+1')
        t=abs(amt)*region_damp(slider,base_damp)
        for name,x in bones.items():
            n=neutral.get(name,{'t':[0,0,0],'r':[0,0,0,1],'s':[1,1,1]})
            d=delta.setdefault(name,{'t':[0,0,0],'r':[0,0,0,1],'s':[1,1,1]})
            for i in range(3):
                d['t'][i]+=(x['t'][i]-n['t'][i])*t
                ratio=x['s'][i]/n['s'][i] if n['s'][i] else 1.0
                if ratio>0: d['s'][i]*=ratio**t
            dq=qmul(x['r'],qinv(n['r']))
            d['r']=qmul(qslerp(dq,t),d['r'])
    out={}
    for name,d in delta.items():
        n=neutral.get(name,{'t':[0,0,0],'r':[0,0,0,1],'s':[1,1,1]})
        out[name]={'t':[n['t'][i]+d['t'][i] for i in range(3)],
                   'r':qmul(d['r'],n['r']),
                   's':[n['s'][i]*max(0.72,min(1.65,d['s'][i])) for i in range(3)]}
    return {'bones':out}

PRESETS={
 'lucia_max_butt':{'Butt: shape':1.0,'Weight: butt':1.0,'Muscle: butt':1.0,
   'Weight: hip':1.0,'Muscle: hip':1.0,'Thigh: upper width':1.0,
   'Weight: thigh':1.0,'Muscle: thigh':1.0},
 'lucia_max_bust':{'Chest: volume':1.0,'Weight: chest':1.0,'Muscle: chest':1.0,
   'Chest: lift':0.4},
}
if __name__=='__main__':
    for name,sliders in PRESETS.items():
        pose=compose(sliders)
        p=os.path.join(BASE,'poses2',name+'.json')
        json.dump(pose,open(p,'w'))
        ss=[max(b['s']) for b in pose['bones'].values()]
        print(name,'bones',len(pose['bones']),'maxscale',round(max(ss),3),'->',p)
    json.dump(PRESETS,open(os.path.join(BASE,'lane2','preset_slider_values.json'),'w'),indent=1)
