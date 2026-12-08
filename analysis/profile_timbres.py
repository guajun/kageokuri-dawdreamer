import soundfile as sf, numpy as np, scipy.signal, librosa

y_full, sr = sf.read(r"C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac", dtype="float32")
y_oth, _ = sf.read("analysis/stems/htdemucs_6s/other.wav", dtype="float32")
y_drm, _ = sf.read("analysis/stems/htdemucs_6s/drums.wav", dtype="float32")
y_bas, _ = sf.read("analysis/stems/htdemucs_6s/bass.wav", dtype="float32")

T0 = 0.900
BAR_S = 1.600
m_full = 0.5*(y_full[:,0]+y_full[:,1])
m_oth  = 0.5*(y_oth[:,0]+y_oth[:,1])
m_drm  = 0.5*(y_drm[:,0]+y_drm[:,1])
m_bas  = 0.5*(y_bas[:,0]+y_bas[:,1])

def harmonic_profile(sig, t_start, dur, f0, label, n_harm=10):
    i0, i1 = int(t_start*sr), int((t_start+dur)*sr)
    seg = sig[i0:i1] * np.hanning(i1-i0)
    N = 65536
    S = np.abs(np.fft.rfft(seg, n=N))
    freqs = np.fft.rfftfreq(N, 1/sr)
    print(f"\n=== HARMONIC PROFILE: {label} (f0={f0:.2f} Hz, t={t_start:.2f}s) ===")
    amps = []
    for k in range(1, n_harm+1):
        fk = k * f0
        if fk > sr/2 - 100: break
        mask = (freqs >= fk*0.97) & (freqs <= fk*1.03)
        a = float(np.max(S[mask]))
        amps.append(a)
    ref = amps[0] + 1e-12
    print("  Harmonic rel dB:", [f"H{k+1}:{20*np.log10(a/ref+1e-12):+5.1f}" for k, a in enumerate(amps)])

# 1. Piano single high note Db6 (1108.7 Hz) at B138 s08 (t = 0.9 + 137*1.6 + 0.8 = 220.9s) and Bb5 (932.3 Hz) at B1 s04 (t=1.30s)
harmonic_profile(m_full, 220.92, 0.25, 1108.73, "Outro Piano Db6")
harmonic_profile(m_full, 1.31, 0.15, 932.33, "Intro Ostinato Bb5")
harmonic_profile(m_full, 0.92, 0.30, 92.50, "Intro Piano Low Gb2", n_harm=8)
# Measure piano decay of Bb5 over 0..400ms
t_bb = 1.30
sos_bb = scipy.signal.butter(4, [900, 965], btype='bandpass', fs=sr, output='sos')
bb_sig = scipy.signal.sosfilt(sos_bb, m_full[int(1.25*sr):int(1.85*sr)])
print("  Piano Bb5 decay:", [f"{ms}ms:{20*np.log10(np.sqrt(np.mean(bb_sig[int((0.05+ms/1000)*sr):int((0.06+ms/1000)*sr)]**2))+1e-12):.1f}dB" for ms in [5,20,50,100,150,200,250]])

# 2. Kawaii Lead F5 (698.46 Hz) at B18 s04 (Build1) and B26 s01 (Drop1A)
harmonic_profile(m_oth, T0 + 17*BAR_S + 0.25, 0.25, 698.46, "Build1 Kawaii Lead F5")
harmonic_profile(m_oth, T0 + 25*BAR_S + 0.10, 0.25, 698.46, "Drop1A Kawaii Lead F5")

# 3. Drop 1B Anthem Lead Bb4 (466.16 Hz) at B49 s02 and F5 (698.46 Hz) at B55 s02
harmonic_profile(m_oth, T0 + 48*BAR_S + 0.25, 0.35, 466.16, "Drop1B Anthem Lead Bb4+Bb5")
harmonic_profile(m_oth, T0 + 54*BAR_S + 0.25, 0.35, 698.46, "Drop1B Anthem Lead F5+F6")

# 4. Bass harmonic profile in Drop 1A (B26 Db2=73.42Hz) and Drop 1B (B49 Gb1=46.25Hz)
harmonic_profile(m_bas, T0 + 25*BAR_S + 0.60, 0.35, 73.42, "Drop1A Sub Bass Db2", n_harm=8)
harmonic_profile(m_bas, T0 + 48*BAR_S + 0.30, 0.35, 46.25, "Drop1B Reese/Sub Bass Gb1", n_harm=8)

# 5. Build 1 (B21..B24) and Build 2 (B45..B48) Snare Roll 1/32nd onset & pitch tracking!
def analyze_build_roll(b0, b1, title):
    print(f"\n=== BUILD SNARE ROLL ({title}, B{b0}..B{b1}) ===")
    sos_sn = scipy.signal.butter(4, [180, 1200], btype='bandpass', fs=sr, output='sos')
    for bar in range(b0, b1+1):
        t_b = T0 + (bar-1)*BAR_S
        # Check 32 subdivisions (50ms each)
        hits = []
        for s32 in range(32):
            t = t_b + s32 * 0.050
            seg = m_drm[int(t*sr):int((t+0.045)*sr)]
            rms = 20*np.log10(np.sqrt(np.mean(seg**2))+1e-12)
            # Dominant pitch in 150..900 Hz
            bp = scipy.signal.sosfilt(sos_sn, seg)
            S = np.abs(np.fft.rfft(bp * np.hanning(len(bp)), n=4096))
            f = np.fft.rfftfreq(4096, 1/sr)
            mask = (f >= 160) & (f <= 900)
            fpk = f[mask][np.argmax(S[mask])]
            hits.append((s32, rms, fpk))
        # Print hits above -18 dB
        active = [(s, round(r,1), int(fp)) for s,r,fp in hits if r > -17.0]
        print(f"  B{bar:02d} ({len(active):2d} hits): " + " ".join([f"{s:02d}@{fp}Hz" for s,_,fp in active[:16]]))
        if len(active) > 16:
            print("               " + " ".join([f"{s:02d}@{fp}Hz" for s,_,fp in active[16:]]))

analyze_build_roll(21, 24, "Build 1")
analyze_build_roll(45, 48, "Build 2")
