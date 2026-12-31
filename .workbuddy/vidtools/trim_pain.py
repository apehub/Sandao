"""Trim a voice sample and write it to sfx_web as WAV.

Two modes:
  trim_pain.py 0.2 pain_1 ...       keep 20% of the original length (short cries)
  trim_pain.py 100ms yell_1 ...     keep an absolute window (long cries, where a
                                     ratio still leaves hundreds of ms)

The window is anchored at the onset (first sample above 10% of the clip's
peak, minus 5ms) rather than at 0, so slow-attack clips are not silenced.
A fade-out over the last 18% (min 8ms) keeps the cut from clicking, and the
result is normalised to PEAK_DB. Output stays at the source rate; at this
length a WAV is smaller than an MP3 frame and has no encoder delay.
"""
import numpy as np, wave, sys
SRC = 'C:/WORKSPACE/Sandao/.workbuddy/sfx_src'
DST = 'C:/WORKSPACE/Sandao/.workbuddy/sfx_web'
PEAK_DB = -1.5

args = sys.argv[1:]
if not args:
    raise SystemExit('usage: trim_pain.py <0.2 | 100ms> [name ...]')
spec, names = args[0], args[1:]
abs_ms = float(spec[:-2]) if spec.endswith('ms') else None
ratio = None if abs_ms is not None else float(spec)
names = names or [f'pain_{i}' for i in (1, 5, 9, 13, 17, 21, 25, 29, 33)]

for n in names:
    w = wave.open(f'{SRC}/{n}.wav', 'rb')
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
    w.close()
    dur = len(x) / sr
    env = np.sqrt(np.convolve(x ** 2, np.ones(sr // 200) / (sr // 200), mode='same'))
    on = int(np.argmax(env > 0.1 * env.max()))
    start = max(0, on - int(.005 * sr))
    L = int(abs_ms / 1000 * sr) if abs_ms is not None else int(ratio * len(x))
    seg = x[start:start + L]
    if len(seg) < L:
        seg = np.pad(seg, (0, L - len(seg)))
    seg = seg.copy()
    f = min(len(seg), max(int(.008 * sr), int(.18 * len(seg))))
    seg[-f:] *= np.linspace(1, 0, f)
    seg *= 10 ** (PEAK_DB / 20) / max(np.abs(seg).max(), 1e-9)
    o = wave.open(f'{DST}/{n}.wav', 'wb')
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
    o.writeframes((seg * 32767).astype(np.int16).tobytes()); o.close()
    print(f'{n:10s} {dur*1000:5.0f}ms  onset {on/sr*1000:3.0f}ms  -> {len(seg)/sr*1000:4.0f}ms')
