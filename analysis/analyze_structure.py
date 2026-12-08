import soundfile as sf
import numpy as np
import librosa
import scipy.signal

src = r'C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac'
y, sr = sf.read(src, dtype='float32')
mono = 0.5 * (y[:, 0] + y[:, 1])
N = len(mono)
print(f"Total samples: {N}, Duration: {N/sr:.6f}s")

# 1. Exact BPM search via onset strength & autocorrelation + kick transient peak intervals
# Focus on a loud rhythmic section (40s to 100s)
seg = mono[40*sr:100*sr]
# Low-pass < 120Hz to isolate kicks
sos = scipy.signal.butter(4, 120, btype='low', fs=sr, output='sos')
low = scipy.signal.sosfiltfilt(sos, seg)
env = np.abs(scipy.signal.hilbert(low))
# Downsample envelope to 1000 Hz
env_ds = scipy.signal.resample_poly(env, 1000, sr)
# Autocorrelation for lags corresponding to BPM 60..200 (multi-beat lags up to 16 beats for ultra precision!)
env_c = env_ds - np.mean(env_ds)
ac = scipy.signal.correlate(env_c, env_c, mode='full')[len(env_c)-1:]
ac /= ac[0]

print("\n=== Candidate BPMs (from kick-band autocorrelation at 1..16 beat lags) ===")
best_scores = []
for bpm_10 in range(1000, 2001): # 100.0 to 200.0 in 0.1 steps
    bpm = bpm_10 / 10.0
    beat_ms = 60000.0 / bpm
    score = 0.0
    for k in [1, 2, 4, 8, 12, 16]:
        lag = int(round(k * beat_ms))
        if lag < len(ac):
            score += ac[lag]
    best_scores.append((score, bpm))
best_scores.sort(reverse=True)
for sc, bpm in best_scores[:15]:
    print(f"  BPM {bpm:6.1f} | score {sc:.4f} | total_beats={N/sr * bpm / 60:.4f} | total_bars={N/sr * bpm / 240:.4f}")

# 2. Check exact cross-correlation between first half and second half!
# Try lag around 100s - 115s on downsampled RMS envelope (100 Hz)
hop = 441 # 100 Hz
rms = librosa.feature.rms(y=mono, frame_length=1024, hop_length=hop)[0]
rms_c = rms - np.mean(rms)
ac_rms = scipy.signal.correlate(rms_c, rms_c, mode='full')[len(rms_c)-1:]
ac_rms /= ac_rms[0]
# Find top peaks above 50s lag
lags_s = np.arange(len(ac_rms)) * hop / sr
mask = lags_s > 20.0
peaks, props = scipy.signal.find_peaks(ac_rms[mask], height=0.35, distance=500)
print("\n=== Major structural repeat lags (>20s) ===")
peak_list = sorted([(ac_rms[mask][p], lags_s[mask][p]) for p in peaks], reverse=True)
for val, lag in peak_list[:15]:
    print(f"  Lag: {lag:8.4f}s | RMS corr: {val:.4f}")

# 3. Key / Chroma analysis on clean intro (0-20s) and full track
chroma_intro = librosa.feature.chroma_cqt(y=mono[:20*sr], sr=sr)
chroma_full = librosa.feature.chroma_cqt(y=mono, sr=sr)
notes = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
print("\n=== Chroma distribution (Intro 0-20s) ===")
ci = np.mean(chroma_intro, axis=1)
for n, v in sorted(zip(notes, ci), key=lambda x: -x[1]):
    print(f"  {n:2s}: {v:.3f}")
print("\n=== Chroma distribution (Full track) ===")
cf = np.mean(chroma_full, axis=1)
for n, v in sorted(zip(notes, cf), key=lambda x: -x[1]):
    print(f"  {n:2s}: {v:.3f}")
