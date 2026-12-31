import numpy as np, glob, os, struct, wave, sys
sys.path.insert(0, 'C:/WORKSPACE/Sandao/.workbuddy/vidtools')
from PIL import Image  # noqa (ensures vidtools path is active)
files = sorted(glob.glob('C:/WORKSPACE/Sandao/.workbuddy/ofdp_sfx/*.wav'))
rows = []
for f in files:
    try:
        w = wave.open(f,'rb'); n = w.getnframes(); sr = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
        raw = w.readframes(n); w.close()
        if sw != 2: continue
        x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        dur = n / sr
        # envelope: 50-sample RMS
        win = max(1, sr//200)
        env = np.sqrt(np.convolve(x**2, np.ones(win)/win, mode='same'))
        peak = env.max() if len(env) else 0
        if peak <= 0: continue
        # attack time: time to reach 90% of peak
        idx = np.argmax(env >= 0.9*peak); atk = idx / sr
        # decay: from peak to 10%
        pk = int(np.argmax(env)); tail = env[pk:]; d10 = np.where(tail < 0.1*peak)[0]
        dec = (d10[0]/sr) if len(d10) else (len(tail)/sr)
        # spectral centroid
        spec = np.abs(np.fft.rfft(x[:min(len(x), sr//2)] * np.hanning(min(len(x), sr//2))))
        freqs = np.fft.rfftfreq(min(len(x), sr//2), 1/sr)
        cen = (spec*freqs).sum()/ (spec.sum()+1e-9)
        # low band ratio (<400Hz) vs high (>2kHz)
        lo = spec[freqs<400].sum()/(spec.sum()+1e-9); hi = spec[freqs>2000].sum()/(spec.sum()+1e-9)
        rows.append((os.path.basename(f), dur, atk*1000, dec*1000, cen, lo, hi))
    except Exception as e:
        pass
print('analyzed', len(rows))
print('%-36s %6s %7s %7s %7s %6s %6s' % ('file','dur','atk_ms','dec_ms','cen_Hz','lo<400','hi>2k'))
# sort by duration then attack
for r in sorted(rows, key=lambda r:(r[1], r[2]))[:200]:
    print('%-36s %6.2f %7.1f %7.1f %7.0f %6.2f %6.2f' % r)
