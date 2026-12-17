import numpy as np, os, json, math
BASE = os.path.dirname(os.path.abspath(__file__))
MODELS = ['lucia_base','lucia_v2','zaria_luckett','bae_luxe','roxy','mandy','sexyy_red','vicki','valentina','stripclub_dancers','dancer_nine1nine']

def hull_perimeter(pts):
    pts = sorted(set(map(tuple, pts)))
    if len(pts) < 3:
        return 0.0
    def cross(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lower=[]
    for p in pts:
        while len(lower)>=2 and cross(lower[-2],lower[-1],p)<=0: lower.pop()
        lower.append(p)
    upper=[]
    for p in reversed(pts):
        while len(upper)>=2 and cross(upper[-2],upper[-1],p)<=0: upper.pop()
        upper.append(p)
    hull = lower[:-1]+upper[:-1]
    return sum(math.hypot(hull[i][0]-hull[i-1][0], hull[i][1]-hull[i-1][1]) for i in range(len(hull)))

def slice_stats(arr, z, band=0.01, xmax=None):
    m = np.abs(arr[:,2]-z) < band
    if xmax is not None:
        m &= arr[:,0] > 0.01
    pts = arr[m]
    if len(pts) < 20:
        return None
    # torso only: exclude arms by |x| < 0.35 for torso slices
    return pts

def torso(arr, z, band=0.012):
    pts = slice_stats(arr, z, band)
    if pts is None: return None
    pts = pts[np.abs(pts[:,0]) < 0.35]
    # torso cluster containing x=0 (exclude arms separated by x gaps)
    order = np.argsort(pts[:,0]); pts = pts[order]
    gaps = np.where(np.diff(pts[:,0]) > 0.04)[0]
    bounds = [-1] + gaps.tolist() + [len(pts)-1]
    for i in range(len(bounds)-1):
        seg = pts[bounds[i]+1:bounds[i+1]+1]
        if len(seg) and seg[:,0].min() <= 0 <= seg[:,0].max():
            pts = seg; break
    if len(pts) < 20: return None
    w = pts[:,0].max()-pts[:,0].min(); d = pts[:,1].max()-pts[:,1].min()
    circ = hull_perimeter(pts[:,:2])
    return dict(z=float(z), width=float(w), depth=float(d), circ=float(circ), n=int(len(pts)))

results = {}
for name in MODELS:
    p = os.path.join(BASE, name+'_verts.npy')
    if not os.path.exists(p):
        print('missing', name); continue
    arr = np.load(p)
    # drop helper/outliers: keep plausible body box
    arr = arr[(np.abs(arr[:,0])<0.9)&(np.abs(arr[:,1])<0.6)]
    zmin, zmax = arr[:,2].min(), arr[:,2].max()
    H = zmax-zmin
    def scan(f0, f1, key='circ', maximize=True):
        best=None
        for f in np.arange(f0, f1, 0.005):
            s = torso(arr, zmin+f*H)
            if not s: continue
            if best is None or (s[key]>best[key] if maximize else s[key]<best[key]):
                best=s; best['frac']=float(f)
        return best
    bust = scan(0.66, 0.80, 'depth', True)
    waist = scan(0.56, 0.68, 'circ', False)
    hip = scan(0.44, 0.58, 'circ', True)
    # thigh: right leg slice at hip z - 0.12H, x>0
    thigh=None
    for f in np.arange(0.36,0.48,0.005):
        pts = slice_stats(arr, zmin+f*H, 0.02, xmax=True)
        if pts is None: continue
        pts = pts[pts[:,0]<0.32]
        if len(pts)<20: continue
        c = hull_perimeter(pts[:,:2])
        if thigh is None or c>thigh['circ']:
            thigh=dict(z=float(zmin+f*H),frac=float(f),width=float(pts[:,0].max()-pts[:,0].min()),
                       depth=float(pts[:,1].max()-pts[:,1].min()),circ=float(c),n=int(len(pts)))
    results[name]=dict(height=float(H), zmin=float(zmin), zmax=float(zmax), bust=bust, waist=waist, hip=hip, thigh=thigh)
    r=results[name]
    print(name, 'H=%.3f'%H,
          'bust W%.3f D%.3f C%.3f'%(bust['width'],bust['depth'],bust['circ']),
          'waist C%.3f'%waist['circ'],
          'hip W%.3f D%.3f C%.3f'%(hip['width'],hip['depth'],hip['circ']),
          'thigh C%.3f'%(thigh['circ'] if thigh else -1))
json.dump(results, open(os.path.join(BASE,'measurements.json'),'w'), indent=1)
