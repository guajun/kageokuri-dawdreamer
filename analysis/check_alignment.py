import soundfile as sf
import numpy as np
import scipy.signal

src = r'C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac'
y, sr = sf.read(src, dtype='float32')
mono = 0.5 * (y[:, 0] + y[:, 1])

# Check exact kick peaks around 25.0s..28.0s and 39.5s..42.5s and 77.5s..81.5s
sos_k = scipy.signal.butter(4, [35, 110], btype='bandpass', fs=sr, output='sos')
low = scipy.signal.sosfiltfilt(sos_k, mono)

def show_peaks(t0, t1, name):
    s0, s1 = int(t0*sr), int(t1*sr)
    seg = np.abs(low[s0:s1])
    # Envelope
    env = scipy.signal.savgol_filter(seg, 441, 2) if len(seg) > 441 else seg
    pks, props = scipy.signal.find_peaks(env, height=np.max(env)*0.35, distance=int(0.15*sr))
    print(f"\n=== Low-band peaks in {name} ({t0}s..{t1}s) ===")
    for p in pks[:20]:
        t = (s0 + p) / sr
        beat = t / 0.4
        bar = t / 1.6
        print(f"  t={t:8.4f}s | beat={beat:7.3f} | bar={bar:7.3f} | amp={env[p]:.4f}")

show_peaks(24.8, 28.8, "Build 1 start")
show_peaks(38.0, 43.2, "Drop 1A start")
show_peaks(76.8, 82.0, "Drop 1B start")

# Check onsets in 0.0s .. 6.4s (piano hits)
import librosa
o_frames = librosa.onset.onset_detect(y=mono[:int(8*sr)], sr=sr, units='time', backtrack=True)
print("\n=== Onsets in 0..8s ===")
for t in o_frames:
    print(f"  t={t:7.4f}s | beat={t/0.4:6.3f} | bar={t/1.6:6.3f}")

# Check exact sample-level difference between Cycle 1 and Cycle 2 (shifted by 64 bars = 102.4s)
BAR_N = 70560
print("\n=== Cycle 1 vs Cycle 2 (Bar b vs Bar b+64) RMS diff ===")
for b in range(1, 65):
    a = y[b*BAR_N:(b+1)*BAR_N]
    c = y[(b+64)*BAR_N:(b+65)*BAR_N]
    diff_rms = 20*np.log10(np.sqrt(np.mean((a - c)**2)) + 1e-12)
    sig_rms = 20*np.log10(np.sqrt(np.mean(a**2)) + 1e-12)
    if b in [1,2,3,4,5,8,9,12,15,16,17,24,25,26,32,33,40,41,42,48,49,50,56,63,64]:
        print(f"  Bar {b:2d} vs {b+64:3d}: sig={sig_rms:6.2f} dB, diff={diff_rms:6.2f} dB (SNR={sig_rms-diff_rms:5.2f} dB)")
