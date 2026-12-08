import soundfile as sf
import numpy as np
import librosa
import scipy.signal
import json

src = r'C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac'
y, sr = sf.read(src, dtype='float32')
mono = 0.5 * (y[:, 0] + y[:, 1])

BPM = 150.0
BEAT_S = 60.0 / BPM        # 0.4s
BAR_S = 4 * BEAT_S         # 1.6s
BEAT_N = int(round(BEAT_S * sr)) # 17640
BAR_N = int(round(BAR_S * sr))   # 70560
N_BARS = len(mono) // BAR_N      # 147

print(f"BAR_N={BAR_N}, N_BARS={N_BARS}, remainder={len(mono) - N_BARS*BAR_N} samples")

# 1. Check phase offset of beat 1 (is beat 1 literally at sample 0, or offset by some ms?)
# Take kick-band envelope across bars 25..65 (40s..104s) and fold modulo BEAT_N!
sos = scipy.signal.butter(4, [40, 120], btype='bandpass', fs=sr, output='sos')
low = scipy.signal.sosfiltfilt(sos, mono[24*BAR_N:64*BAR_N])
# Rectify & smooth slightly
env = scipy.ndimage.uniform_filter1d(np.abs(low), size=220) if hasattr(scipy, 'ndimage') else np.abs(low)
import scipy.ndimage
env = scipy.ndimage.uniform_filter1d(np.abs(low), size=220)
folded_bar = env.reshape(-1, BAR_N).mean(axis=0)
# Find peaks in folded bar
for b in range(4):
    sub = folded_bar[b*BEAT_N:(b+1)*BEAT_N]
    pk = np.argmax(sub)
    # Also find rise onset (50% of peak before peak)
    pre = sub[:pk+1]
    ons = np.where(pre > 0.3 * sub[pk])[0][0]
    print(f"Beat {b}: peak at +{pk} samp ({pk/sr*1000:.2f} ms), 30%-rise at +{ons} samp ({ons/sr*1000:.2f} ms), val={sub[pk]:.4f}")

# Also check very start of song (first 50ms)
for s in range(0, 2000, 100):
    amp = np.max(np.abs(y[s:s+100]))
    if amp > 1e-3:
        print(f"First >1e-3 sample around {s}..{s+100} ({s/sr*1000:.2f} ms): max={amp:.5f}")
        break

# 2. Per-bar features: RMS (dB), Low (<150Hz), Mid (150-2k), High (>2k), Centroid, Side/Mid
sos_lo = scipy.signal.butter(4, 150, btype='low', fs=sr, output='sos')
sos_mid = scipy.signal.butter(4, [150, 2000], btype='bandpass', fs=sr, output='sos')
sos_hi = scipy.signal.butter(4, 2000, btype='high', fs=sr, output='sos')
y_lo = scipy.signal.sosfilt(sos_lo, mono)
y_mid = scipy.signal.sosfilt(sos_mid, mono)
y_hi = scipy.signal.sosfilt(sos_hi, mono)

bar_info = []
print("\nBar | Time(s) | RMS(dB) | Low(dB) | Mid(dB) | Hi(dB)  | Side/Mid | Diff vs Bar-64 | Diff vs Bar-66 | Diff vs Bar-68")
for i in range(N_BARS):
    s0, s1 = i*BAR_N, (i+1)*BAR_N
    seg = y[s0:s1]
    m = mono[s0:s1]
    side = 0.5*(seg[:,0] - seg[:,1])
    rms = 20*np.log10(np.sqrt(np.mean(m**2)) + 1e-12)
    rlo = 20*np.log10(np.sqrt(np.mean(y_lo[s0:s1]**2)) + 1e-12)
    rmd = 20*np.log10(np.sqrt(np.mean(y_mid[s0:s1]**2)) + 1e-12)
    rhi = 20*np.log10(np.sqrt(np.mean(y_hi[s0:s1]**2)) + 1e-12)
    sm = np.sqrt(np.mean(side**2)) / (np.sqrt(np.mean(m**2)) + 1e-12)
    # Waveform correlation with bar i-64, i-66, i-68
    corrs = []
    for off in [64, 66, 68]:
        if i >= off:
            prev = mono[(i-off)*BAR_N:(i-off+1)*BAR_N]
            c = np.dot(m, prev) / (np.linalg.norm(m)*np.linalg.norm(prev) + 1e-12)
            # Also check magnitude spectrum correlation (phase-invariant!)
            sm1 = np.abs(np.fft.rfft(m))
            sm2 = np.abs(np.fft.rfft(prev))
            sc = np.dot(sm1, sm2) / (np.linalg.norm(sm1)*np.linalg.norm(sm2) + 1e-12)
            corrs.append(f"{c:+.2f}/{sc:.2f}")
        else:
            corrs.append("   ---   ")
    bar_info.append({"bar": i, "time": round(i*BAR_S, 3), "rms": round(float(rms), 2), "lo": round(float(rlo), 2), "mid": round(float(rmd), 2), "hi": round(float(rhi), 2)})
    print(f"{i:3d} | {i*BAR_S:7.2f} | {rms:7.2f} | {rlo:7.2f} | {rmd:7.2f} | {rhi:7.2f} | {sm:8.3f} | {corrs[0]:14s} | {corrs[1]:14s} | {corrs[2]:14s}")

with open("analysis/bar_summary.json", "w") as f:
    json.dump(bar_info, f, indent=2)
