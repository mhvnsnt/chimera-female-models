import struct, json, sys, os
import meshoptimizer as mo
import numpy as np

def read_glb(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'glTF'
    ln = struct.unpack('<I', d[12:16])[0]
    g = json.loads(d[20:20+ln])
    off = 20 + ln
    bln = struct.unpack('<I', d[off:off+4])[0]
    buf = d[off+8:off+8+bln]
    return g, buf

def decode(path, out):
    g, buf = read_glb(path)
    # build decoded buffer for fallback buffer 1
    fallback = None
    for i, b in enumerate(g['buffers']):
        if b.get('extensions', {}).get('EXT_meshopt_compression', {}).get('fallback'):
            fallback = i
    if fallback is None:
        open(out, 'wb').write(open(path, 'rb').read()); return
    decoded = bytearray(g['buffers'][fallback]['byteLength'])
    for bv in g['bufferViews']:
        ext = bv.get('extensions', {}).get('EXT_meshopt_compression')
        if not ext or bv['buffer'] != fallback:
            continue
        src = buf[ext['byteOffset']:ext['byteOffset']+ext['byteLength']]
        count, stride = ext['count'], ext['byteStride']
        if ext['mode'] == 'ATTRIBUTES':
            dec = mo.decode_vertex_buffer(count, stride, src, dtype=np.uint8)
            filt = ext.get('filter')
            if filt == 'EXPONENTIAL':
                dec = mo.decode_filter_exp(dec, count, stride)
            elif filt == 'OCTAHEDRAL':
                dec = mo.decode_filter_oct(dec, count, stride)
            elif filt == 'QUATERNION':
                dec = mo.decode_filter_quat(dec, count, stride)
        elif ext['mode'] == 'TRIANGLES':
            dec = mo.decode_index_buffer(count, stride, src, dtype=np.uint8)
        elif ext['mode'] == 'INDICES':
            dec = mo.decode_index_sequence(count, stride, src, dtype=np.uint8)
        else:
            raise ValueError(ext['mode'])
        dec = dec.tobytes() if hasattr(dec,'tobytes') else dec
        assert len(dec) == bv['byteLength'], (len(dec), bv['byteLength'])
        decoded[bv['byteOffset']:bv['byteOffset']+bv['byteLength']] = dec
        del bv['extensions']
    # non-meshopt views pointing at buffer 0 stay; merge: new buffer = buf + decoded, shift fallback views
    base = len(buf)
    for bv in g['bufferViews']:
        if bv['buffer'] == fallback:
            bv['buffer'] = 0
            bv['byteOffset'] = bv.get('byteOffset', 0) + base
    newbuf = buf + bytes(decoded)
    g['buffers'] = [{'byteLength': len(newbuf)}]
    for k in ('extensionsUsed', 'extensionsRequired'):
        if k in g:
            g[k] = [e for e in g[k] if e != 'EXT_meshopt_compression']
    js = json.dumps(g).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    bb = newbuf + b'\x00' * ((4 - len(newbuf) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(bb)
    with open(out, 'wb') as f:
        f.write(b'glTF' + struct.pack('<II', 2, total))
        f.write(struct.pack('<I', len(js)) + b'JSON' + js)
        f.write(struct.pack('<I', len(bb)) + b'BIN\x00' + bb)

if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True)
    for name in os.listdir(sys.argv[1]):
        if name.endswith('.glb'):
            decode(os.path.join(sys.argv[1], name), os.path.join(sys.argv[2], name))
            print('decoded', name)
