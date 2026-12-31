import struct, glob, os, sys
root = sys.argv[1]
# Unity AudioClip payloads are FSB5 (FMOD Studio Sample Bank) containers.
# Header: 'FSB5' + version(u32) + numSamples(u32) + sampleHeadersSize(u32) + ...
found = []
for path in sorted(glob.glob(os.path.join(root, '*.assets'))):
    data = open(path, 'rb').read()
    pos = 0
    while True:
        i = data.find(b'FSB5', pos)
        if i < 0: break
        ver, nsamp, hdrsz, namesz, dsz = struct.unpack_from('<5I', data, i+4)
        found.append((os.path.basename(path), i, ver, nsamp, hdrsz, namesz, dsz))
        pos = i + 4
print('FSB5 containers found:', len(found))
for f in found: print('  %-28s off=%9d ver=%d samples=%d hdr=%d names=%d data=%d' % f)
