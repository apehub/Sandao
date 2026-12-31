"""Trim each pain cry to KEEP of its original length, anchored at the onset.

A naive head-trim loses clips whose attack is slower than 20% of their body,
so the window starts a few ms before the first loud sample instead. A short
fade-out keeps the cut from clicking. Output stays at the source rate; at
this length a WAV is smaller than an MP3 frame and has no encoder delay.
"""
import numpy as np, wave, sys
SRC = 'C:/WORKSPACE/Sandao/.workbuddy/sfx_src'
DST = 'C:/WORKSPACE/Sandao/.workbuddy/sfx_web'
KEEP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.20
IDS = [1, 5, 9, 13, 17, 21, 25, 29, 33]
PEAK_DB = -1.5

for i in IDS:
    w = wave.open(f'{SRC}/pain_{i}.wav', 'rb')
    sr, n = w.getframerate(), w.getnframes()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64) / 32768
    w.close()
    dur = len(x) / sr
    # Onset = first sample above 10% of the clip's peak.
    on = int(np.argmax(np.abs(x) > 0.1 * np.abs(x).max()))
    start = max(0, on - int(.005 * sr))
    L = int(KEEP * len(x))
    seg = x[start:start + L]
    if len(seg) < L:
        seg = np.pad(seg, (0, L - len(seg)))
    seg = seg.copy()
    # Fade-out over the last 18% (at least 8ms) so the cut is inaudible.
    f = min(len(seg), max(int(.008 * sr), int(.18 * len(seg))))
    seg[-f:] *= np.linspace(1, 0, f)
    seg *= 10 ** (PEAK_DB / 20) / max(np.abs(seg).max(), 1e-9)
    out = (seg * 32767).astype(np.int16)
    o = wave.open(f'{DST}/pain_{i}.wav', 'wb')
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
    o.writeframes(out.tobytes()); o.close()
    print(f'pain_{i:<2d} {dur*1000:4.0f}ms  onset {on/sr*1000:3.0f}ms  -> {len(seg)/sr*1000:3.0f}ms')
