"""Rank CC0 impact candidates by punch-feel acoustic features.

Reads every .wav/.ogg under a directory, decodes to mono, and prints a table
sorted by a "punch score" so the pick is reproducible rather than by ear alone.

Features (per clip):
  dur    total length (ms)
  onset  time to first sample above 10% of peak (ms)   -- lower = snappier
  t90    time from onset until energy falls below 10%   -- the audible body
  centroid  spectral centroid over the first 60ms (Hz) -- brightness at the hit
  low%   energy share below 200 Hz over the first 60ms -- weight/body
  crest  peak / RMS                                              -- transient sharpness

punch score = low-weighted, onset-penalised, prefers 40-150ms body, mid centroid.
A high score is "thick and snappy", which is what a fist landing on a torso is.

  python tools/audio/probe_cc0.py <dir> [<dir> ...] [--top N] [--json out.json]
"""
import os, sys, json, glob
import numpy as np
import soundfile as sf

SR = 22050


def load(path):
    x, sr = sf.read(path, dtype='float64', always_2d=True)
    x = x.mean(axis=1)
    if sr != SR:
        n = int(round(len(x) * SR / sr))
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    return x, SR


def features(x, sr):
    env = np.abs(x)
    peak = env.max() or 1e-9
    on = int(np.argmax(env > 0.1 * peak))
    win = max(1, sr // 200)
    sm = np.convolve(x ** 2, np.ones(win) / win, mode='same')
    sm_peak = sm.max() or 1e-9
    after = np.where(sm[on:] < 0.01 * sm_peak)[0]
    t90 = (after[0] if len(after) else len(sm) - on) / sr
    seg = x[on:on + int(.06 * sr)]
    if len(seg) < 8:
        seg = np.pad(seg, (0, 8 - len(seg)))
    spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    freqs = np.fft.rfftfreq(len(seg), 1 / sr)
    power = spec ** 2
    centroid = float((freqs * power).sum() / (power.sum() or 1e-9))
    low = float(power[freqs < 200].sum() / (power.sum() or 1e-9))
    rms = np.sqrt((seg ** 2).mean()) or 1e-9
    return dict(dur=len(x) / sr * 1000, onset=on / sr * 1000, t90=t90 * 1000,
                centroid=centroid, low=low, crest=peak / rms)


def score(f):
    s = 0.0
    s += min(f['low'], .6) * 4.0                      # body: low-frequency weight
    s -= max(0, f['onset'] - 5) / 40.0                # slow attack = mushy
    body = f['t90']
    s += 1.5 if 40 <= body <= 150 else (0.8 if body < 40 else max(0, 1.5 - (body - 150) / 150))
    c = f['centroid']
    s += 1.0 if 300 <= c <= 2500 else (0.6 if c < 300 else max(0, 1.0 - (c - 2500) / 3000))
    s += min(f['crest'] / 12, 1.0)                    # transient sharpness
    return s


def main(argv):
    top, out = 40, None
    dirs = []
    i = 0
    while i < len(argv):
        if argv[i] == '--top':
            top = int(argv[i + 1]); i += 2
        elif argv[i] == '--json':
            out = argv[i + 1]; i += 2
        else:
            dirs.append(argv[i]); i += 1
    rows = []
    for d in dirs:
        for p in sorted(glob.glob(os.path.join(d, '*.ogg')) + glob.glob(os.path.join(d, '*.wav'))):
            try:
                x, sr = load(p)
                f = features(x, sr)
            except Exception as e:  # noqa: BLE001
                print('skip', p, e)
                continue
            f['name'] = os.path.splitext(os.path.basename(p))[0]
            f['src'] = os.path.basename(d)
            f['score'] = score(f)
            rows.append(f)
    rows.sort(key=lambda r: -r['score'])
    print(f"{'rank':>4} {'score':>5}  {'name':28s} {'dur':>5} {'onset':>5} {'t90':>5} {'cent':>6} {'low%':>5} {'crest':>5}")
    for i, r in enumerate(rows[:top], 1):
        print(f"{i:>4} {r['score']:5.2f}  {r['name']:28s} {r['dur']:5.0f} {r['onset']:5.1f} {r['t90']:5.0f} {r['centroid']:6.0f} {r['low']*100:5.0f} {r['crest']:5.1f}")
    if out:
        json.dump(rows, open(out, 'w'), indent=1)
        print('wrote', out, len(rows), 'rows')


if __name__ == '__main__':
    main(sys.argv[1:])
