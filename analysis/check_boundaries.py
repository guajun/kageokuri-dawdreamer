import soundfile as sf
import numpy as np
import scipy.signal

src = r'C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac'
y, sr = sf.read(src, dtype='float32')
mono = 0.5 * (y[:, 0] + y[:, 1])

# High-res onset / transient detection around key boundaries
def inspect_window(t0, t1, step_ms=25, label=""):
    print(f"\n=== {label} ({t0:.3f}s .. {t1:.3f}s) ===")
    step = int(step_ms * sr / 1000)
    sos_hi = scipy.signal.butter(4, 3000, btype='high', fs=sr, output='sos')
    sos_lo = scipy.signal.butter(4, 150, btype='low', fs=sr, output='sos')
    lo = scipy.signal.sosfilt(sos_lo, mono[int(t0*sr):int(t1*sr)])
    hi = scipy.signal.sosfilt(sos_hi, mono[int(t0*sr):int(t1*sr)])
    seg = mono[int(t0*sr):int(t1*sr)]
    for i in range(0, len(seg)-step, step):
        t = t0 + i/sr
        r_all = 20*np.log10(np.sqrt(np.mean(seg[i:i+step]**2)) + 1e-12)
        r_lo  = 20*np.log10(np.sqrt(np.mean(lo[i:i+step]**2)) + 1e-12)
        r_hi  = 20*np.log10(np.sqrt(np.mean(hi[i:i+step]**2)) + 1e-12)
        print(f"  t={t:7.3f}s (beat={t/0.4:6.2f}) | all={r_all:6.1f} | lo={r_lo:6.1f} | hi={r_hi:6.1f}")

inspect_window(0.0, 2.0, 50, "Song Start")
inspect_window(38.0, 41.0, 50, "Drop 1A Boundary")
inspect_window(76.4, 79.4, 50, "Drop 1B Boundary")
inspect_window(102.0, 105.0, 50, "Breakdown 2 Boundary")
