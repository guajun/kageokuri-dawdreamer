import soundfile as sf, numpy as np, scipy.signal, json

y, sr = sf.read("analysis/stems/htdemucs_6s/drums.wav", dtype="float32")
mono = 0.5*(y[:,0] + y[:,1])
side = 0.5*(y[:,0] - y[:,1])

T0 = 0.900
BAR_S = 1.600
STEP16 = 0.100

# Frequency bands for drum classification:
# Kick: 40-110 Hz
# Snare body: 170-320 Hz + snare crack/noise 1.5-6 kHz (stereo/mid)
# Hi-hat / cymbal: 7-16 kHz
sos_k  = scipy.signal.butter(4, [38, 110], btype='bandpass', fs=sr, output='sos')
sos_sb = scipy.signal.butter(4, [160, 340], btype='bandpass', fs=sr, output='sos')
sos_sn = scipy.signal.butter(4, [1500, 6000], btype='bandpass', fs=sr, output='sos')
sos_hh = scipy.signal.butter(4, [7500, 16000], btype='bandpass', fs=sr, output='sos')

b_k  = scipy.signal.sosfiltfilt(sos_k, mono)
b_sb = scipy.signal.sosfiltfilt(sos_sb, mono)
b_sn = scipy.signal.sosfiltfilt(sos_sn, mono)
b_hh = scipy.signal.sosfiltfilt(sos_hh, mono)

# Attack energy at each 1/16 step: first 35ms after step onset vs 20ms before step onset
def step_energy(sig, t, pre_ms=20, post_ms=35):
    i0 = max(0, int((t - pre_ms/1000)*sr))
    i1 = max(i0+1, int((t - 2/1000)*sr))
    j0 = int(t*sr)
    j1 = min(len(sig), int((t + post_ms/1000)*sr))
    e_pre = np.sqrt(np.mean(sig[i0:i1]**2)) + 1e-9
    e_post = np.sqrt(np.mean(sig[j0:j1]**2)) + 1e-9
    return 20*np.log10(e_post), 20*np.log10(e_post / e_pre)

# Compute grid for Bars 15..66 and 79..130
drum_grid = {}
for b_start, b_end, label in [(16, 65, "Cycle 1 (B16-B65)"), (80, 129, "Cycle 2 (B80-B129)")]:
    print(f"\n=== DRUM GRID: {label} (K=Kick, S=Snare/Clap, H=Hat, .=none) ===")
    for bar in range(b_start, b_end+1):
        k_str, s_str, h_str = [], [], []
        bar_ev = {"K": [], "S": [], "H": []}
        for st in range(16):
            t = T0 + (bar-1)*BAR_S + st*STEP16
            kl, kj = step_energy(b_k, t, 25, 45)
            sbl, sbj = step_energy(b_sb, t, 20, 40)
            snl, snj = step_energy(b_sn, t, 20, 45)
            hhl, hhj = step_energy(b_hh, t, 15, 30)
            # Kick: strong sub energy + jump
            is_k = (kl > -22 and kj > 3.5) or (kl > -15 and kj > 1.5)
            # Snare/Clap: strong mid/crack energy + jump (and not pure kick bleed)
            is_s = (snl > -21 and snj > 4.0) or (sbl > -22 and snl > -20 and sbj > 3.0)
            # Hat/Crash: high band jump
            is_h = (hhl > -28 and hhj > 2.5)
            k_str.append("K" if is_k else ".")
            s_str.append("S" if is_s else ".")
            h_str.append("H" if is_h else ".")
            if is_k: bar_ev["K"].append((st, round(kl, 1)))
            if is_s: bar_ev["S"].append((st, round(snl, 1)))
            if is_h: bar_ev["H"].append((st, round(hhl, 1)))
        drum_grid[bar] = bar_ev
        def grp(arr): return "".join(arr[:4]) + "|" + "".join(arr[4:8]) + "|" + "".join(arr[8:12]) + "|" + "".join(arr[12:16])
        print(f"B{bar:03d}: K[{grp(k_str)}]  S[{grp(s_str)}]  H[{grp(h_str)}]")

with open("analysis/drum_grid.json", "w") as f:
    json.dump(drum_grid, f, indent=2)
