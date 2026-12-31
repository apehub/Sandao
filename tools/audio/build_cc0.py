"""Build assets/audio/ from CC0 impact clips.

Sources (all Creative Commons Zero, see assets/audio/LICENSE.txt):
  Kenney Impact Sounds 1.0   https://kenney.nl/assets/impact-sounds
  Kenney Foley Sounds 1.0    https://kenney.nl/assets/foley-sounds
  Thwack Sounds 1.0          https://opengameart.org/content/thwack-sounds

Each output clip is: decoded to mono, anchored at its onset (first sample above
10% of peak, minus 5ms) so the sound starts on the contact tick, capped to a
maximum body length with an 18% fade so the cut does not click, resampled to
22.05 kHz and peak-normalised to PEAK_DB. The result is a 16-bit mono WAV that
pack.py embeds as a data URL.

Usage:
  python tools/audio/build_cc0.py <kenney_impact_dir> <kenney_foley_dir> [<thwack_pcm_dir>]
                                 [--out assets/audio] [--dry]
"""
import os, sys, wave, argparse, shutil
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PEAK_DB = -1.5
TARGET_SR = 22050

# key -> (source file, max body ms, gain trim dB, note)
PLAN = {
    'hit':     ('impactSoft_medium_000.ogg', 120, 0.0, 'light hit: 100% low-end thud, 35ms body'),
    'splat':   ('impactPunch_heavy_002.ogg', 220, 0.0, 'heavy hit: 88% low-end, 94ms body'),
    'flick':   ('thwack-10.wav',             200, -3.0, 'finisher top layer: bright 1.4kHz crack'),
    'thud':    ('impactPunch_heavy_003.ogg', 260, 0.0, 'player hurt: heavy, distinct from splat'),
    'miss':    ('woosh1.ogg',                260, -4.0, 'whiff: short air, onset trimmed to the gust'),
}
THWACK_FALLBACK = 'impactGeneric_light_001.ogg'   # if the Thwack pack is absent


def normalise(x, extra_db=0.0):
    g = 10 ** ((PEAK_DB + extra_db) / 20)
    return x * (g / max(np.abs(x).max(), 1e-9))


def resample(x, sr, target=TARGET_SR):
    if sr == target:
        return x
    n = int(round(len(x) * target / sr))
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)


def find(name, dirs):
    for d in dirs:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None


def process(src, max_ms, extra_db, is_whoosh):
    x, sr = sf.read(src, dtype='float64', always_2d=True)
    x = x.mean(axis=1)
    env = np.abs(x)
    peak = env.max() or 1e-9
    on = int(np.argmax(env > 0.1 * peak))
    start = max(0, on - int(.005 * sr))
    if is_whoosh:
        # A whoosh is the gust itself, not a transient: keep a little pre-roll
        # so the rise is audible, then cut once it has peaked and faded.
        start = max(0, on - int(.03 * sr))
    L = int(max_ms / 1000 * sr)
    seg = x[start:start + L].copy()
    if len(seg) < L:
        seg = np.pad(seg, (0, L - len(seg)))
    f = min(len(seg), max(int(.008 * sr), int(.18 * len(seg))))
    seg[-f:] *= np.linspace(1, 0, f)
    seg = resample(seg, sr)
    return normalise(seg, extra_db)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('dirs', nargs='+')
    ap.add_argument('--out', default=os.path.join(ROOT, 'assets', 'audio'))
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args(argv)
    dirs = [os.path.abspath(d) for d in a.dirs]
    os.makedirs(a.out, exist_ok=True)
    for key, (fn, max_ms, db, note) in PLAN.items():
        src = find(fn, dirs)
        if src is None and key == 'flick':
            src = find(THWACK_FALLBACK, dirs)
            if src:
                print(f'  (thwack pack not found; flick falls back to {THWACK_FALLBACK})')
        if src is None:
            raise SystemExit(f'missing source for {key}: {fn} (searched {dirs})')
        y = process(src, max_ms, db, key == 'miss')
        out = os.path.join(a.out, key + '.wav')
        if a.dry:
            print(f'  [dry] {key:6s} <- {os.path.basename(src):28s} {len(y)/TARGET_SR*1000:4.0f}ms')
            continue
        o = wave.open(out, 'wb')
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(TARGET_SR)
        o.writeframes(np.clip(y * 32767, -32768, 32767).astype(np.int16).tobytes()); o.close()
        print(f'  {key:6s} <- {os.path.basename(src):28s} {len(y)/TARGET_SR*1000:4.0f}ms  {os.path.getsize(out)/1024:4.1f}KB  {note}')
    if not a.dry:
        print('wrote', a.out)


if __name__ == '__main__':
    main(sys.argv[1:])
