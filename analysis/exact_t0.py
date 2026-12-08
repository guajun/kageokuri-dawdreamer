import soundfile as sf
import numpy as np

src = r'C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac'
y, sr = sf.read(src, dtype='float32')
mono = 0.5 * (y[:, 0] + y[:, 1])

# Inspect exact waveform around t=39.300s (Drop 1A kick) and t=77.700s (Drop 1B kick) and t=103.300s (Impact)
for label, t_est in [("Intro Bar 1 (piano)", 0.900), ("Drop 1A Bar 25 (kick)", 39.300), ("Drop 1B Bar 49 (kick)", 77.700), ("Breakdown 2 Bar 65 (impact)", 103.300), ("Drop 2A Bar 89 (kick)", 141.700), ("Drop 2B Bar 113 (kick)", 180.100), ("Outro Bar 129 (impact)", 205.700)]:
    c = int(round(t_est * sr))
    w = mono[c - 2205 : c + 2205] # +/- 50ms
    # Find abrupt rise in 5ms rolling RMS
    rms5 = np.sqrt(np.convolve(w**2, np.ones(220)/220, mode='same'))
    # Compute derivative of log RMS
    d = np.diff(np.log(rms5 + 1e-6))
    pk = np.argmax(d)
    # Also first sample exceeding 15% of local max
    t_pk = (c - 2205 + pk) / sr
    # Refine exact transient start using 1ms step
    s_pk = c - 2205 + pk
    print(f"{label:28s}: est={t_est:7.3f}s | max-dLogRMS at {t_pk:9.5f}s (sample {s_pk}, diff={(t_pk-t_est)*1000:+6.2f} ms)")

# Check difference between Bar 1..64 and Bar 65..128 aligned at T0=0.900s!
T0 = int(round(0.900 * sr))
BAR_N = 70560
print("\n=== Aligned Cycle 1 (bars 1..64) vs Cycle 2 (bars 65..128) ===")
# Check if there is any micro-sample shift between Cycle 1 and Cycle 2
seg1 = mono[T0 + 4*BAR_N : T0 + 8*BAR_N]
seg2 = mono[T0 + 68*BAR_N : T0 + 72*BAR_N]
xc = np.correlate(seg2, seg1, mode='full')
# Actually use FFT cross-correlation around zero lag
N = len(seg1)
X = np.fft.rfft(seg1, 2*N)
Y = np.fft.rfft(seg2, 2*N)
cc = np.fft.irfft(Y * np.conj(X))
# Check lags -500..+500
lags = np.arange(-500, 501)
vals = [cc[l % (2*N)] for l in lags]
best_lag = lags[int(np.argmax(vals))]
print(f"Best micro-lag between Bars 5-8 and Bars 69-72: {best_lag} samples ({best_lag/sr*1000:.3f} ms)")
# Also check Drop 1B vs Drop 2B
seg1 = mono[T0 + 48*BAR_N : T0 + 64*BAR_N]
seg2 = mono[T0 + 112*BAR_N : T0 + 128*BAR_N]
N = len(seg1)
cc = np.fft.irfft(np.fft.rfft(seg2, 2*N) * np.conj(np.fft.rfft(seg1, 2*N)))
vals = [cc[l % (2*N)] for l in lags]
best_lag2 = lags[int(np.argmax(vals))]
print(f"Best micro-lag between Drop 1B and Drop 2B: {best_lag2} samples ({best_lag2/sr*1000:.3f} ms)")
