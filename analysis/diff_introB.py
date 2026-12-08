import soundfile as sf, numpy as np, scipy.signal, librosa

y_full, sr = sf.read(r"C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac", dtype="float32")
T0 = 0.900
BAR_S = 1.600

# Subtract IntroA (B5-8) from IntroB (B9-12) to see EXACTLY what enters at B9!
s_a = y_full[int((T0+4*BAR_S)*sr):int((T0+8*BAR_S)*sr)]
s_b = y_full[int((T0+8*BAR_S)*sr):int((T0+12*BAR_S)*sr)]
diff = s_b - s_a
dm = 0.5*(diff[:,0]+diff[:,1])
print("RMS of (B9-12 minus B5-8):", round(20*np.log10(np.sqrt(np.mean(dm**2))+1e-12), 2), "dB")
# CQT of diff to see EXACT notes that enter in B9-12!
C = np.abs(librosa.cqt(dm, sr=sr, hop_length=441, fmin=librosa.midi_to_hz(36), n_bins=60, bins_per_octave=12))
names = ['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
def mname(m): return f"{names[m%12]}{m//12-1}"
for bar_i in range(4):
    f0 = int(bar_i * 1.6 / 0.01)
    f1 = int((bar_i + 1) * 1.6 / 0.01)
    spec = np.mean(C[:, f0:f1], axis=1)
    top = np.argsort(spec)[::-1][:8]
    print(f"  B{9+bar_i} new notes:", ", ".join([f"{mname(36+i)}({20*np.log10(spec[i]/(np.max(C)+1e-9)):.0f}dB)" for i in top]))
