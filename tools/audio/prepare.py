"""Prepare assets/audio/ from freshly extracted clips.

Two operations:

  prepare.py trim  0.2   pain_1 ...   keep 20% of the original length (short cries)
  prepare.py trim  100ms yell_1 ...   keep an absolute window (long cries, where a
                                       ratio still leaves hundreds of ms)
  prepare.py norm  player_hit_ball flick splat_2
                                     resample to 22.05 kHz mono and peak-normalise
                                     non-voice impact clips (no trimming)

Both write in place under assets/audio/. Run extract_sfx.py first.

Trim windows are anchored at the onset (first sample above 10% of the clip's
peak, minus 5ms) rather than at 0, so slow-attack clips are not silenced.
A fade-out over the last 18% (min 8ms) keeps the cut from clicking. Output
stays at the source rate as 16-bit mono WAV; at these lengths a WAV is
smaller than an MP3 frame and has no encoder delay.

  python tools/audio/prepare.py trim 0.2
  python tools/audio/prepare.py trim 100ms yell_1 miss
  python tools/audio/prepare.py norm player_hit_ball flick splat_2
"""
import os, sys, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUDIO = os.path.join(ROOT, 'assets', 'audio')
PAIN = [f'pain_{i}' for i in (1, 5, 9, 13, 17, 21, 25, 29, 33)]
PEAK_DB = -1.5
TARGET_SR = 22050


def load(name):
    w = wave.open(f'{AUDIO}/{name}.wav', 'rb')
    sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
    raw = w.readframes(n)
    w.close()
    assert sw == 2, f'{name}: expected 16-bit, got {sw * 8}-bit'
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def save(name, x, sr):
    o = wave.open(f'{AUDIO}/{name}.wav', 'wb')
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
    o.writeframes(np.clip(x * 32767, -32768, 32767).astype(np.int16).tobytes()); o.close()


def normalise(x):
    return x * (10 ** (PEAK_DB / 20) / max(np.abs(x).max(), 1e-9))


def resample(x, sr, target):
    if sr == target:
        return x
    n = int(round(len(x) * target / sr))
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)


def trim(name, spec):
    x, sr = load(name)
    dur = len(x) / sr
    env = np.sqrt(np.convolve(x ** 2, np.ones(sr // 200) / (sr // 200), mode='same'))
    on = int(np.argmax(env > 0.1 * env.max()))
    start = max(0, on - int(.005 * sr))
    if spec.endswith('ms'):
        L = int(float(spec[:-2]) / 1000 * sr)
    else:
        L = int(float(spec) * len(x))
    seg = x[start:start + L]
    if len(seg) < L:
        seg = np.pad(seg, (0, L - len(seg)))
    seg = seg.copy()
    f = min(len(seg), max(int(.008 * sr), int(.18 * len(seg))))
    seg[-f:] *= np.linspace(1, 0, f)
    save(name, normalise(seg), sr)
    print(f'{name:16s} {dur*1000:5.0f}ms  onset {on/sr*1000:3.0f}ms  -> {len(seg)/sr*1000:4.0f}ms')


def norm(name):
    x, sr = load(name)
    y = resample(x, sr, TARGET_SR)
    save(name, normalise(y), TARGET_SR)
    print(f'{name:16s} {len(x)/sr*1000:5.0f}ms  {sr}Hz -> {TARGET_SR}Hz, peak {PEAK_DB}dBFS')


def main(argv):
    if len(argv) < 2 or argv[0] not in ('trim', 'norm'):
        raise SystemExit(__doc__)
    op, spec, names = argv[0], argv[1], argv[2:]
    if op == 'trim':
        for n in (names or PAIN):
            trim(n, spec)
    else:
        for n in names:
            norm(n)


if __name__ == '__main__':
    main(sys.argv[1:])
