"""Extract short mono AudioClips from an OFDP2 install (RESEARCH ONLY).

NOTE: the shipped game no longer uses these clips. assets/audio/ is CC0 material
(see build_cc0.py). This script is kept for mechanism research — hearing how the
original paces its hit sounds — and writes to a scratch directory, not assets/.

OFDP2 is a Unity game; its clips live as FSB5 (Vorbis) inside
`*_Data/*.resource` and are indexed by `AudioClip` objects in `*.assets`.
UnityPy resolves both, so this script only has to filter and rename.

    pip install UnityPy
    python tools/audio/extract_sfx.py "D:/Steam/steamapps/common/One Finger Death Punch 2" archive/sfx_src
"""
import os, sys, glob
import UnityPy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'archive', 'sfx_src')   # gitignored scratch, never assets/

# source clip name -> output file
WANT = {
    'player hit ball': 'player_hit_ball.wav',
    'flick': 'flick.wav',
    'splat 2': 'splat_2.wav',
    'miss': 'miss.wav',
    'delayed strike': 'delayed_strike.wav',
    'dagger legacy': 'dagger_legacy.wav',
    'scream 1': 'scream_1.wav',
    **{f'pain {i}': f'pain_{i}.wav' for i in (1, 5, 9, 13, 17, 21, 25, 29, 33)},
    **{f'yell ({i})': f'yell_{i}.wav' for i in (1, 3, 5, 7, 9, 11)},
}


def main(install, out):
    global OUT
    OUT = out
    data = os.path.join(install, 'One Finger Death Punch 2_Data')
    if not os.path.isdir(data):
        sys.exit(f'not an OFDP2 install: {install}')
    os.makedirs(OUT, exist_ok=True)
    got, seen = {}, set()
    for path in sorted(glob.glob(os.path.join(data, '*.assets'))):
        env = UnityPy.load(path)
        for obj in env.objects:
            if obj.type.name != 'AudioClip':
                continue
            d = obj.read()
            nm = d.m_Name
            if nm not in WANT:
                continue
            if d.m_Channels != 1 or d.m_Length > 8.0:
                continue
            try:
                samples = d.samples
            except Exception:
                samples = None
            if not samples:
                continue
            for _, data_bytes in samples.items():
                with open(os.path.join(OUT, WANT[nm]), 'wb') as f:
                    f.write(data_bytes)
                got[WANT[nm]] = d.m_Length
                seen.add(nm)
    missing = sorted(set(WANT) - seen)
    print(f'extracted {len(got)} clips into {os.path.relpath(OUT, ROOT)}')
    for k in sorted(got):
        print(f'  {k:22s} {got[k]:5.2f}s')
    if missing:
        print('not found in this build:', ', '.join(missing))


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(sys.argv[1], os.path.abspath(sys.argv[2]) if len(sys.argv) == 3 else OUT)
