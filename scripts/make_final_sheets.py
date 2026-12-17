#!/usr/bin/env python3
"""Final presentation: large labeled individual images (front/back/side per
model, name + hip/thigh/bust burned in big) + 3 comparison sheets with big
readable labels, correct aspect (no squish). Source: fixed_final/*.png
832x1248 renders. Output: final/individual/, final/comparison_sheet_*.png"""
import json, os
from PIL import Image, ImageDraw, ImageFont
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, 'fixed_final')
HQ = os.path.join(BASE, 'source_true', 'hq')
def srcpath(key, view):
    hq = os.path.join(HQ, f'{key}_{view}.png')
    return hq if os.path.exists(hq) else os.path.join(SRC, f'{key}_{view}.png')
OUT = os.path.join(BASE, 'final'); IND = os.path.join(OUT, 'individual')
os.makedirs(IND, exist_ok=True)
meas = json.load(open(os.path.join(BASE, 'measurements.json')))
MODELS = [
 ('lucia_base','Lucia base'),('lucia_v2','Lucia v2 (your save build)'),
 ('lucia_max_butt','Lucia MAX-BUTT preset'),('lucia_max_bust','Lucia MAX-BUST preset'),
 ('zaria_luckett','Zaria Luckett'),('bae_luxe','Bae-Luxe'),('roxy','Roxy'),
 ('mandy','Mandy'),('sexyy_red','Sexyy Red'),('vicki','Vicki'),
 ('valentina','Valentina'),('stripclub_dancers','Strip Club Dancers'),
 ('dancer_nine1nine','Dancer Nine1Nine')]
def font(sz):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', sz)
def stats(key):
    m = meas.get(key)
    if not m: return ''
    return (f"HIP {m['hip']['circ']*100:.1f}  THIGH {m['thigh']['circ']*100:.1f}  "
            f"BUST-D {m['bust']['depth']*100:.1f} cm")
missing = []
for key, name in MODELS:
    for view in ['front','back','side']:
        p = srcpath(key, view)
        if not os.path.exists(p): missing.append(p); continue
        im = Image.open(p).convert('RGBA')
        bg = Image.new('RGBA', im.size, (35,35,40,255)); bg.alpha_composite(im)
        im = bg.convert('RGB').resize((960,1440), Image.LANCZOS)
        W, H = im.size
        bar = 150
        canvas = Image.new('RGB', (W, H+bar), (18,18,22))
        canvas.paste(im, (0,0)); d = ImageDraw.Draw(canvas)
        d.text((24, H+14), f'{name} — {view.upper()}', fill=(255,255,255), font=font(44))
        d.text((24, H+78), stats(key), fill=(255,220,120), font=font(40))
        canvas.save(os.path.join(IND, f'{key}_{view}.png'))
# sheets: 5/4/4 models, front+back pairs at native aspect, big labels
groups = [MODELS[0:5], MODELS[5:9], MODELS[9:13]]
for si, group in enumerate(groups):
    cell_w, cell_h, bar = 416, 624, 205  # half-scale native 832x1248, aspect kept
    sheet = Image.new('RGB', (len(group)*cell_w*2, cell_h+bar), (18,18,22))
    d = ImageDraw.Draw(sheet)
    for i,(key,name) in enumerate(group):
        for j,view in enumerate(['front','back']):
            p = srcpath(key, view)
            if not os.path.exists(p): continue
            _im = Image.open(p).convert('RGBA')
            _bg = Image.new('RGBA', _im.size, (35,35,40,255)); _bg.alpha_composite(_im)
            im = _bg.convert('RGB').resize((cell_w,cell_h), Image.LANCZOS)
            sheet.paste(im, ((i*2+j)*cell_w, 0))
        x = i*cell_w*2
        d.text((x+16, cell_h+12), name, fill=(255,255,255), font=font(40))
        d.text((x+16, cell_h+70), stats(key).replace('  ','\n'), fill=(255,220,120), font=font(34), spacing=4)
    out = os.path.join(OUT, f'comparison_sheet_{si+1}.png')
    sheet.save(out); print(out, sheet.size)
print('missing:', missing)
print('individuals:', len(os.listdir(IND)))
