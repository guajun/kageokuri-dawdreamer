import soundfile as sf, numpy as np, scipy.signal, json

y_drm, sr = sf.read("analysis/stems/htdemucs_6s/drums.wav", dtype="float32")
y_full, _ = sf.read(r"C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac", dtype="float32")
y_oth, _  = sf.read("analysis/stems/htdemucs_6s/other.wav", dtype="float32")
y_bas, _  = sf.read("analysis/stems/htdemucs_6s/bass.wav", dtype="float32")

T0 = 0.900
BAR_S = 1.600

# 1. Analyze KICK from Drop 1B B49 s00 (t=77.700s) and B50 s00 (t=79.300s) — average 8 clean kicks!
kicks = []
for b in [49, 50, 51, 52, 53, 54, 55, 56]:
    s0 = int(round((T0 + (b-1)*BAR_S)*sr))
    kicks.append(y_drm[s0:s0+int(0.25*sr)])
kick_avg = np.mean(kicks, axis=0)
km = 0.5*(kick_avg[:,0]+kick_avg[:,1])
# Measure kick envelope and instantaneous frequency via Hilbert on lowpass < 300Hz
sos = scipy.signal.butter(4, 350, btype='low', fs=sr, output='sos')
kl = scipy.signal.sosfilt(sos, km)
analytic = scipy.signal.hilbert(kl)
inst_amp = np.abs(analytic)
inst_freq = np.diff(np.unwrap(np.angle(analytic))) * sr / (2*np.pi)
print("=== KICK PROFILE (averaged B49-56 beat 1) ===")
for ms in [2, 5, 10, 20, 35, 50, 80, 120, 160, 200]:
    idx = int(ms*sr/1000)
    f_med = np.median(inst_freq[max(0,idx-40):idx+40])
    a_db = 20*np.log10(np.sqrt(np.mean(km[max(0,idx-40):idx+40]**2)) + 1e-12)
    print(f"  t={ms:3d}ms | amp={a_db:6.1f} dB | pitch={f_med:6.1f} Hz")
# Kick spectrum by octave bands
K_fft = np.abs(np.fft.rfft(km[:int(0.15*sr)] * np.hanning(int(0.15*sr))))
K_f = np.fft.rfftfreq(int(0.15*sr), 1/sr)
print("  Kick band energy (dB):", {f"{lo}-{hi}Hz": round(20*np.log10(np.sqrt(np.mean(K_fft[(K_f>=lo)&(K_f<hi)]**2))+1e-12),1)
      for lo, hi in [(30,80),(80,200),(200,600),(600,2000),(2000,6000),(6000,15000)]})

# 2. Analyze SNARE from Drop 1A B25 s08, B26 s08, B29 s08, B30 s08 (beat 3 = +0.800s!)
snares = []
for b in [25, 26, 29, 30, 33, 34, 37, 38]:
    s0 = int(round((T0 + (b-1)*BAR_S + 0.800)*sr))
    snares.append(y_drm[s0:s0+int(0.30*sr)])
snare_avg = np.mean(snares, axis=0)
sm = 0.5*(snare_avg[:,0]+snare_avg[:,1])
ss = 0.5*(snare_avg[:,0]-snare_avg[:,1])
print("\n=== SNARE PROFILE (Drop 1A beat 3, averaged) ===")
for ms in [2, 5, 10, 20, 40, 70, 110, 160, 220]:
    idx = int(ms*sr/1000)
    am = 20*np.log10(np.sqrt(np.mean(sm[max(0,idx-40):idx+40]**2)) + 1e-12)
    as_ = 20*np.log10(np.sqrt(np.mean(ss[max(0,idx-40):idx+40]**2)) + 1e-12)
    print(f"  t={ms:3d}ms | mid={am:6.1f} dB | side={as_:6.1f} dB")
S_fft = np.abs(np.fft.rfft(sm[:int(0.15*sr)] * np.hanning(int(0.15*sr))))
S_f = np.fft.rfftfreq(int(0.15*sr), 1/sr)
# Find resonant snare body peak in 120..400 Hz
mask_b = (S_f >= 120) & (S_f <= 400)
f_body = S_f[mask_b][np.argmax(S_fft[mask_b])]
print(f"  Snare body resonant peak: {f_body:.1f} Hz")
print("  Snare band energy (dB):", {f"{lo}-{hi}Hz": round(20*np.log10(np.sqrt(np.mean(S_fft[(S_f>=lo)&(S_f<hi)]**2))+1e-12),1)
      for lo, hi in [(80,160),(160,300),(300,800),(800,2500),(2500,7000),(7000,16000)]})

# 3. Also check Drop 1B Beat 3 (B49-56 +0.800s) — is it Kick+Clap/Snare layered?!
d1b_b3 = np.mean([y_drm[int(round((T0+(b-1)*BAR_S+0.800)*sr)):int(round((T0+(b-1)*BAR_S+0.800+0.25)*sr))] for b in [49,50,51,52,53,54,55,56]], axis=0)
d3m = 0.5*(d1b_b3[:,0]+d1b_b3[:,1])
D3_fft = np.abs(np.fft.rfft(d3m[:int(0.15*sr)] * np.hanning(int(0.15*sr))))
print("\n=== DROP 1B BEAT 3 DRUM BAND ENERGY (Check Kick + Snare layer) ===")
print("  B3 band energy (dB):", {f"{lo}-{hi}Hz": round(20*np.log10(np.sqrt(np.mean(D3_fft[(K_f>=lo)&(K_f<hi)]**2))+1e-12),1)
      for lo, hi in [(30,80),(80,200),(200,600),(600,2000),(2000,6000),(6000,15000)]})

# 4. Measure EXACT sidechain envelope in Drop 1B (B49-56, beat 1..2 = 0..800ms) from y_oth!
sc_segs = []
for b in range(49, 57):
    for bt_off in [0.0, 0.8]:
        s0 = int(round((T0 + (b-1)*BAR_S + bt_off)*sr))
        seg = 0.5*(y_oth[s0:s0+int(0.8*sr),0] + y_oth[s0:s0+int(0.8*sr),1])
        sc_segs.append(seg**2)
sc_rms = np.sqrt(np.mean(sc_segs, axis=0))
print("\n=== DROP 1B SIDECHAIN PUMP CURVE (0..400ms after Beat 1 / Beat 3) ===")
ref_sc = np.max(sc_rms) + 1e-12
for ms in [0, 10, 20, 40, 60, 80, 100, 125, 150, 175, 200, 250, 300, 350, 400, 500, 600, 750]:
    idx = int(ms*sr/1000)
    v = np.mean(sc_rms[max(0,idx-100):min(len(sc_rms),idx+100)])
    print(f"  +{ms:3d}ms: {20*np.log10(v/ref_sc + 1e-12):6.1f} dB (lin={v/ref_sc:.3f})")

# 5. Master Spectral Tilt (1/3-octave bands) for Drop 1A and Drop 1B and Intro A!
bands = [(20,40),(40,80),(80,160),(160,320),(320,640),(640,1280),(1280,2560),(2560,5120),(5120,10240),(10240,18000)]
print("\n=== MASTER OCTAVE-BAND SPECTRAL PROFILE (dB) ===")
for name, b0, b1 in [("IntroA",1,8), ("Build1",17,24), ("Drop1A",25,40), ("Build2",41,48), ("Drop1B",49,64)]:
    s0, s1 = int((T0+(b0-1)*BAR_S)*sr), int((T0+b1*BAR_S)*sr)
    seg = 0.5*(y_full[s0:s1,0]+y_full[s0:s1,1])
    f, Pxx = scipy.signal.welch(seg, fs=sr, nperseg=4096)
    vals = []
    for lo, hi in bands:
        p = np.sum(Pxx[(f>=lo)&(f<hi)]) * (f[1]-f[0])
        vals.append(f"{10*np.log10(p+1e-12):5.1f}")
    print(f"  {name:7s}: " + " | ".join(vals))
print("  Bands  : " + " | ".join([f"{lo//1000}k" if lo>=1000 else f"{lo:3d}" for lo,_ in bands]))
