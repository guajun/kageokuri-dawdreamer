import soundfile as sf, numpy as np, librosa, scipy.signal, json

y_oth, sr = sf.read("analysis/stems/htdemucs_6s/other.wav", dtype="float32")
y_voc, _  = sf.read("analysis/stems/htdemucs_6s/vocals.wav", dtype="float32")
y_pia, _  = sf.read("analysis/stems/htdemucs_6s/piano.wav", dtype="float32")
y_gui, _  = sf.read("analysis/stems/htdemucs_6s/guitar.wav", dtype="float32")

# Note: In stereo EDM mixes, the LEAD melody is usually CENTER (MID), while supersaw chords are WIDE (SIDE)!
# WAIT A SECOND! Subtracting Side from Mid (or taking Center-panned harmonic signal via Wiener mask on Mid vs Side)
# isolates the CENTER LEAD from the WIDE SUPERSAW CHORDS!! Let's check Mid vs Side of y_oth!
y_harm = y_oth + y_voc + y_gui
mid  = 0.5 * (y_harm[:, 0] + y_harm[:, 1])
side = 0.5 * (y_harm[:, 0] - y_harm[:, 1])

T0 = 0.900
BAR_S = 1.600
STEP = 0.100

def mname(m):
    ns = ['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
    return f"{ns[m%12]}{m//12-1}"

# Compute STFT of mid and side on Cycle 1 (B09..B64: 13.5s..104.0s)
t0_s = T0 + 8*BAR_S - 0.1
t1_s = T0 + 64*BAR_S + 0.2
s0, s1 = int(t0_s*sr), int(t1_s*sr)

Nfft = 4096
hop = 441 # 10ms
Sm = np.abs(librosa.stft(mid[s0:s1], n_fft=Nfft, hop_length=hop))
Ss = np.abs(librosa.stft(side[s0:s1], n_fft=Nfft, hop_length=hop))
# Center-isolated magnitude: max(0, |M| - alpha*|S|) enhances center-panned lead over wide supersaw!
Sc = np.maximum(0.0, Sm - 0.85 * Ss)
freqs = librosa.fft_frequencies(sr=sr, n_fft=Nfft)
times = librosa.frames_to_time(np.arange(Sm.shape[1]), sr=sr, hop_length=hop) + t0_s

# Db major scale MIDI pitch classes: {1, 3, 5, 6, 8, 10, 0} = Db, Eb, F, Gb, Ab, Bb, C
DB_MAJ = {0, 1, 3, 5, 6, 8, 10}

def spec_at_hz(spec_col, f):
    if f >= sr/2 - 50 or f < 20: return 0.0
    idx = f * Nfft / sr
    i0 = int(idx)
    frac = idx - i0
    # Max in +/- 1 bin window to handle slight vibrato/detune
    lo = max(0, i0 - 1)
    hi = min(len(spec_col)-1, i0 + 2)
    return float(np.max(spec_col[lo:hi+1]))

def harmonic_salience(spec_col, m_lo, m_hi, prefer_diatonic=True):
    best_m, best_sc = -1, -1.0
    scores = {}
    for m in range(m_lo, m_hi+1):
        f0 = 440.0 * (2.0 ** ((m - 69) / 12.0))
        a1 = spec_at_hz(spec_col, f0)
        a2 = spec_at_hz(spec_col, 2*f0)
        a3 = spec_at_hz(spec_col, 3*f0)
        a4 = spec_at_hz(spec_col, 4*f0)
        # Must have real energy at fundamental!
        if a1 < 1e-4:
            sc = 0.0
        else:
            # Penalize if half-frequency (octave below) is strong (meaning m is actually 2nd harmonic!)
            a_sub = spec_at_hz(spec_col, 0.5*f0) if m >= 62 else 0.0
            sc = a1 + 0.45*a2 + 0.25*a3 + 0.15*a4 - 0.55*a_sub
            if prefer_diatonic and (m % 12) not in DB_MAJ:
                sc *= 0.72
        scores[m] = sc
        if sc > best_sc:
            best_sc = sc
            best_m = m
    return best_m, best_sc, scores

def transcribe_lead_section(b0, b1, title, m_lo, m_hi, use_center=True, thresh_rel=0.08):
    S = Sc if use_center else Sm
    print(f"\n=== LEAD ({title}, B{b0}..B{b1}, range {mname(m_lo)}..{mname(m_hi)}) ===")
    # Compute section max energy in lead band (f >= f(m_lo))
    f_min = 440.0 * (2.0 ** ((m_lo - 69)/12.0))
    b_min = int(f_min * Nfft / sr)
    t_a, t_b = T0 + (b0-1)*BAR_S, T0 + b1*BAR_S
    fa, fb = np.searchsorted(times, t_a), np.searchsorted(times, t_b)
    sec_max = np.percentile(np.max(S[b_min:, fa:fb], axis=0), 95) + 1e-9

    results = {}
    for bar in range(b0, b1+1):
        row = []
        bar_notes = []
        for st in range(16):
            t = T0 + (bar-1)*BAR_S + st*STEP
            f0 = np.searchsorted(times, t + 0.015)
            f1 = max(f0+1, np.searchsorted(times, t + 0.085))
            col = np.mean(S[:, f0:f1], axis=1)
            m, sc, _ = harmonic_salience(col, m_lo, m_hi)
            if sc < sec_max * thresh_rel:
                row.append("  . ")
                bar_notes.append(None)
            else:
                row.append(f"{mname(m):>4s}")
                bar_notes.append(int(m))
        results[bar] = bar_notes
        print(f"B{bar:02d}: " + " ".join(row[:4]) + " | " + " ".join(row[4:8]) + " | " + " ".join(row[8:12]) + " | " + " ".join(row[12:16]))
    return results

out = {}
out["intro_b"] = transcribe_lead_section(9, 16, "Intro B Entering Lead", 68, 92, use_center=True, thresh_rel=0.10)
out["build_1"] = transcribe_lead_section(17, 24, "Build 1 Lead", 68, 92, use_center=True, thresh_rel=0.10)
out["drop_1a"] = transcribe_lead_section(25, 40, "Drop 1A Kawaii Lead", 68, 93, use_center=True, thresh_rel=0.10)
out["build_2"] = transcribe_lead_section(41, 48, "Build 2 Arp", 68, 93, use_center=False, thresh_rel=0.08)
out["drop_1b"] = transcribe_lead_section(49, 64, "Drop 1B Anthem Lead", 68, 92, use_center=True, thresh_rel=0.10)

with open("analysis/leads_salience.json", "w") as f:
    json.dump(out, f, indent=2)
