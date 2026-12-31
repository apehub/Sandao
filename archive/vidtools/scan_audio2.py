import struct, glob, os, sys
root = sys.argv[1]
mags = {
  b'FSB5':'FSB5', b'FSB4':'FSB4', b'RIFF':'RIFF/WAV', b'OggS':'Ogg', b'ID3':'MP3-ID3',
  b'\xff\xfb':'MP3', b'\xff\xf3':'MP3', b'fLaC':'FLAC', b'AWB ':'ADPCM',
}
for path in sorted(glob.glob(os.path.join(root, '*.assets'))):
    data = open(path, 'rb').read()
    hits = {}
    for m, name in mags.items():
        if name.startswith('MP3') and not name=='MP3-ID3':
            continue  # too many false positives; count separately
        c = data.count(m)
        if c: hits[name] = c
    if hits: print('%-28s %s' % (os.path.basename(path), hits))
