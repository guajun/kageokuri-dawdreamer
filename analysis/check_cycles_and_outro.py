import soundfile as sf, numpy as np, librosa, scipy.signal, json

y_full, sr = sf.read(r"C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac", dtype="float32")
y_oth, _ = sf.read("analysis/stems/htdemucs_6s/other.wav", dtype="float32")
y_voc, _ = sf.read("analysis/stems/htdemucs_6s/vocals.wav", dtype="float32")
y_pia, _ = sf.read("analysis/stems/htdemucs_6s/piano.wav", dtype="float32")
y_gui, _ = sf.read("analysis/stems/htdemucs_6s/guitar.wav", dtype="float32")
y_drm, _ = sf.read("analysis/stems/htdemucs_6s/drums.wav", dtype="float32")

T0 = 0.900
BAR_S = 1.600
BAR_N = 70560
T0_N = int(round(T0 * sr))

# 1. Check Cycle 1 vs Cycle 2 per section on FULL mix (magnitude STFT cosine sim & RMS diff)
print("=== CYCLE 1 vs CYCLE 2 SIMILARITY (Exact Bar-Aligned) ===")
sec_pairs = [
    ("IntroA vs Break2A (B1-8 vs B65-72)",   0, 8),
    ("IntroB vs Break2B (B9-16 vs B73-80)",  8, 16),
    ("Build1 vs Build3  (B17-24 vs B81-88)", 16, 24),
    ("Drop1A vs Drop2A  (B25-40 vs B89-104)",24, 40),
    ("Build2 vs Build4  (B41-48 vs B105-112)",40, 48),
    ("Drop1B vs Drop2B  (B49-64 vs B113-128)",48, 64),
    ("Break2A vs OutroA (B65-72 vs B129-136)",64, 72),
]
for name, b0, b1 in sec_pairs:
    s1 = y_full[T0_N + b0*BAR_N : T0_N + b1*BAR_N, 0]
    s2 = y_full[T0_N + (b0+64)*BAR_N : T0_N + (b1+64)*BAR_N, 0]
    S1 = np.abs(librosa.stft(s1, n_fft=2048, hop_length=512))
    S2 = np.abs(librosa.stft(s2, n_fft=2048, hop_length=512))
    cos = np.sum(S1*S2) / (np.linalg.norm(S1)*np.linalg.norm(S2) + 1e-12)
    rms1 = 20*np.log10(np.sqrt(np.mean(s1**2))+1e-12)
    rms2 = 20*np.log10(np.sqrt(np.mean(s2**2))+1e-12)
    diff = 20*np.log10(np.sqrt(np.mean((s1-s2)**2))+1e-12)
    print(f"  {name:42s} | STFT-Cos={cos:.4f} | RMS1={rms1:6.2f} RMS2={rms2:6.2f} | WaveDiff={diff:6.2f} dB")

# 2. Check Outro B (B137..B144) Piano Attacks!
def mname(m):
    ns = ['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
    return f"{ns[m%12]}{m//12-1}"

m_full = 0.5*(y_full[:,0]+y_full[:,1])
seg_out = m_full[int((T0 + 136*BAR_S - 0.1)*sr) : int((T0 + 145*BAR_S)*sr)]
hop = 220
C_out = np.abs(librosa.cqt(seg_out, sr=sr, hop_length=hop, fmin=librosa.midi_to_hz(24), n_bins=85, bins_per_octave=12))
t_out = librosa.frames_to_time(np.arange(C_out.shape[1]), sr=sr, hop_length=hop) + (T0 + 136*BAR_S - 0.1)

print("\n=== OUTRO B (B137..B144) PIANO CHORD ATTACKS ===")
for bar in range(137, 145):
    for s in range(16):
        t = T0 + (bar-1)*BAR_S + s*0.100
        i_pre0, i_pre1 = np.searchsorted(t_out, t-0.05), np.searchsorted(t_out, t-0.01)
        i_aft0, i_aft1 = np.searchsorted(t_out, t+0.005), np.searchsorted(t_out, t+0.07)
        pre = np.mean(C_out[:, i_pre0:i_pre1], axis=1) + 1e-6
        aft = np.mean(C_out[:, i_aft0:i_aft1], axis=1) + 1e-6
        j = 20*np.log10(aft/pre)
        lvl = 20*np.log10(aft/(np.max(C_out)+1e-9))
        hits = []
        for b in range(85):
            if j[b] > 6.0 and lvl[b] > -35.0:
                if aft[b] >= (aft[b-1] if b>0 else 0) and aft[b] >= (aft[b+1] if b<84 else 0):
                    hits.append((b+24, lvl[b], j[b]))
        if hits:
            hits.sort(key=lambda x: -x[1])
            sh = ",".join([f"{mname(m)}({l:.0f})" for m,l,_ in hits[:8]])
            print(f"  B{bar} s{s:02d}: {sh}")
