import UnityPy, os, sys, glob
root = "D:/SteamLibrary/steamapps/common/One Finger Death Punch 2/One Finger Death Punch 2_Data"
clips = []
for p in sorted(glob.glob(root + "/*.assets")):
    try:
        env = UnityPy.load(p)
    except Exception as e:
        print("skip", os.path.basename(p), e); continue
    for obj in env.objects:
        if obj.type.name != "AudioClip": continue
        try:
            d = obj.read()
            nm = d.m_Name
            ch = getattr(d, 'm_Channels', 0)
            freq = getattr(d, 'm_Frequency', 0)
            length = getattr(d, 'm_Length', 0)
            src = getattr(d, 'm_Source', None)
            off = getattr(src, 'm_Offset', -1) if src else -1
            sz = getattr(src, 'm_Size', -1) if src else -1
            clips.append((os.path.basename(p), nm, length, freq, ch, off, sz))
        except Exception as e:
            clips.append((os.path.basename(p), "<err %s>" % e, 0, 0, 0, 0, 0))
print("AudioClips:", len(clips))
clips.sort(key=lambda c: (c[0], c[1]))
for c in clips:
    print("%-26s | %-40s | %6.2fs %6dHz ch=%d off=%d sz=%d" % c)
