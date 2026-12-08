import soundfile as sf, numpy as np, scipy.signal

y_oth, sr = sf.read("analysis/stems/htdemucs_6s/other.wav", dtype="float32")
m = 0.5*(y_oth[:,0]+y_oth[:,1])
T0, BAR_S, STEP = 0.900, 1.600, 0.100

# 1. Exact Build 2 (B41-B48) 1/16th amplitude envelope!
print("=== BUILD 2 (B41-B48) EXACT 1/16th GATED PLUCK ENVELOPE ===")
for bar in range(41, 49):
    vals = []
    for s in range(16):
        t = T0 + (bar-1)*BAR_S + s*STEP
        i0, i1 = int((t+0.005)*sr), int((t+0.085)*sr)
        db = 20*np.log10(np.sqrt(np.mean(m[i0:i1]**2)) + 1e-12)
        c = "#" if db > -13 else ("=" if db > -17 else ("-" if db > -22 else "."))
        vals.append((c, db))
    vis = "".join(v[0] for v in vals[:4]) + "|" + "".join(v[0] for v in vals[4:8]) + "|" + "".join(v[0] for v in vals[8:12]) + "|" + "".join(v[0] for v in vals[12:16])
    print(f"B{bar:02d}: [{vis}]  " + " ".join(f"{v[1]:4.0f}" for v in vals))

# 2. Exact Build 1 (B17-B24) 1/16th amplitude envelope!
print("\n=== BUILD 1 (B17-B24) EXACT 1/16th OTHER ENVELOPE ===")
for bar in range(17, 25):
    vals = []
    for s in range(16):
        t = T0 + (bar-1)*BAR_S + s*STEP
        i0, i1 = int((t+0.005)*sr), int((t+0.085)*sr)
        db = 20*np.log10(np.sqrt(np.mean(m[i0:i1]**2)) + 1e-12)
        c = "#" if db > -11 else ("=" if db > -15 else ("-" if db > -20 else "."))
        vals.append((c, db))
    vis = "".join(v[0] for v in vals[:4]) + "|" + "".join(v[0] for v in vals[4:8]) + "|" + "".join(v[0] for v in vals[8:12]) + "|" + "".join(v[0] for v in vals[12:16])
    print(f"B{bar:02d}: [{vis}]  " + " ".join(f"{v[1]:4.0f}" for v in vals))
