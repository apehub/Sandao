import UnityPy, os, glob, sys
root = "D:/SteamLibrary/steamapps/common/One Finger Death Punch 2/One Finger Death Punch 2_Data"
outdir = "D:/SteamLibrary/steamapps/common/One Finger Death Punch 2/One Finger Death Punch 2_Data"
outdir = "C:/WORKSPACE/Sandao/.workbuddy/ofdp_sfx"
os.makedirs(outdir, exist_ok=True)
n = 0; skipped = 0; errs = 0
for p in sorted(glob.glob(root + "/*.assets")):
    env = UnityPy.load(p)
    base = os.path.basename(p).replace('.assets','')
    for obj in env.objects:
        if obj.type.name != "AudioClip": continue
        try:
            d = obj.read()
            if d.m_Channels != 1 or d.m_Length > 8.0: skipped += 1; continue
            # UnityPy exposes .samples (dict name->bytes) for AudioClip
            try:
                smp = d.samples
            except Exception:
                smp = None
            if not smp:
                errs += 1; continue
            for nm, data in smp.items():
                fn = os.path.join(outdir, f"{base}_{obj.path_id:06d}_{nm}.wav")
                open(fn,'wb').write(data); n += 1
        except Exception as e:
            errs += 1
print("extracted", n, "skipped(mono>8s or stereo)", skipped, "errors", errs)
