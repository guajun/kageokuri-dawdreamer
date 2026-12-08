import soundfile as sf, numpy as np, scipy.signal

y, sr = sf.read(r"C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac", dtype="float32")
T0 = 0.900
BAR_S = 1.600

# Measure fine frequency balance of IntroA (B01-B08) and OutroB (B137-B144) in 12 bands
bands = [(30,60),(60,120),(120,240),(240,480),(480,960),(960,1920),(1920,3840),(3840,7680),(7680,15360)]
for name, b0, b1 in [("IntroA (B1-8)", 1, 8), ("IntroB (B9-12)", 9, 12), ("IntroB (B13-16)", 13, 16), ("OutroB (B137-144)", 137, 144)]:
    s0, s1 = int((T0+(b0-1)*BAR_S)*sr), int((T0+b1*BAR_S)*sr)
    seg = y[s0:s1]
    mid = 0.5*(seg[:,0]+seg[:,1])
    side = 0.5*(seg[:,0]-seg[:,1])
    f, Pm = scipy.signal.welch(mid, fs=sr, nperseg=4096)
    _, Ps = scipy.signal.welch(side, fs=sr, nperseg=4096)
    m_db = [round(10*np.log10(np.sum(Pm[(f>=lo)&(f<hi)])*(f[1]-f[0]) + 1e-12), 1) for lo, hi in bands]
    s_db = [round(10*np.log10(np.sum(Ps[(f>=lo)&(f<hi)])*(f[1]-f[0]) + 1e-12), 1) for lo, hi in bands]
    print(f"{name:18s} MID : {m_db}")
    print(f"{name:18s} SIDE: {s_db}")
