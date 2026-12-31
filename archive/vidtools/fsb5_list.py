import struct, sys, os
# FSB5 layout (FMOD Studio): header -> sample headers (extra + base) -> name table -> data chunk
FMT = {1:'PCM8',2:'PCM16',3:'PCM24',4:'PCM32',5:'PCMFLOAT',6:'GCADPCM',7:'IMAADPCM',8:'VAG',9:'HEVAG',10:'XMA',11:'MPEG',12:'CELT',13:'AT9',14:'XWMA',15:'VORBIS'}
def parse(path):
    d = open(path,'rb').read()
    out=[]; pos=0
    while True:
        i = d.find(b'FSB5', pos)
        if i<0: break
        pos=i+4
        ver,nsamp,hdrsz,namesz,dsz = struct.unpack_from('<5I', d, i+4)
        mode, = struct.unpack_from('<I', d, i+24)
        # version 1: sample headers = extra(u32) + base structs; base size is version-specific
        off = i+60  # skip header (60 bytes for v1)
        hdr_start = off
        base_sizes={0:30,1:52,2:60}
        # read extra headers length for all samples
        extra_total=0
        base_sz = 52
        # names begin after hdrsz bytes from hdr_start
        names_off = hdr_start + hdrsz
        names = d[names_off:names_off+namesz].split(b'\x00')
        data_off = names_off + namesz
        # Parse base headers: each = u32 extra size, then u32 base size? In FSB5: extra headers block comes FIRST, concatenated per sample
        p = hdr_start
        # Extra header for each sample: u32 size, then that many bytes (first 4 bytes = dub version, next = name hash)
        samples=[]
        dp = data_off
        for k in range(nsamp):
            esz, = struct.unpack_from('<I', d, p)
            # within extra: dubVersion(4) nameHash(4) ... then extra chunks
            chunks = d[p+8:p+esz]
            # find basic chunk 'basic' header inside extra
            # FSB5 extra chunk format: 4CC + u32 size; first chunk is usually basic
            cc, csz = struct.unpack_from('<4sI', chunks, 0)
            if cc==b'basic':
                # basic chunk: u64 samples? Actually: u32 frames? use known layout:
                # (after 'basic'+size) : u32? ... we parse with FSB5 spec:
                # basic: u32 frequency? we read: u32 extraFlags? Let's use FSB5 docs:
                # 2frequencies u32, channels u32, dataLength u32, loopStart.. etc
                pass
            p += 4 + esz
        # Fallback: just list names
        for nm in names:
            if nm: samples.append(nm.decode('latin1'))
        out.append((i, nsamp, samples, dsz))
    return out
if __name__=='__main__':
    for path in sys.argv[1:]:
        for (off,n,names,dsz) in parse(path):
            print(f'{os.path.basename(path)} @ {off} samples={n} data={dsz}')
            for nm in names[:400]: print('   ', nm)
