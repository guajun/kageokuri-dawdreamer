import soundfile as sf, numpy as np, librosa, scipy.signal, json

y_oth, sr = sf.read("analysis/stems/htdemucs_6s/other.wav", dtype="float32")
y_voc, _  = sf.read("analysis/stems/htdemucs_6s/vocals.wav", dtype="float32")
y_pia, _  = sf.read("analysis/stems/htdemucs_6s/piano.wav", dtype="float32")
y_gui, _  = sf.read("analysis/stems/htdemucs_6s/guitar.wav", dtype="float32")
y_full, _ = sf.read(r"C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac", dtype="float32")

# Combined harmonic/melodic stem (everything except drums & bass!)
y_harm = y_oth + y_voc + y_pia + y_gui
m_harm = 0.5*(y_harm[:,0] + y_harm[:,1])
m_oth  = 0.5*(y_oth[:,0] + y_oth[:,1])
m_voc  = 0.5*(y_voc[:,0] + y_voc[:,1])

T0 = 0.900
BAR_S = 1.600
STEP = 0.100

def mname(m):
    ns = ['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
    return f"{ns[m%12]}{m//12-1}"

# 1. Exact rhythmic amplitude envelope of OTHER stem in Drop 1A (B25-B40) and Drop 1B (B49-B64)
# Measure in 1/16th steps (mid-band 300-2000Hz = supersaw chords!)
sos_ch = scipy.signal.butter(4, [250, 1800], btype='bandpass', fs=sr, output='sos')
ch_sig = scipy.signal.sosfiltfilt(sos_ch, m_oth)

print("=== DROP 1A SUPERSAW CHORD ENVELOPE (dB per 1/16th, B25..B40) ===")
for bar in range(25, 41):
    vals = []
    for s in range(16):
        t = T0 + (bar-1)*BAR_S + s*STEP
        i0, i1 = int((t+0.015)*sr), int((t+0.090)*sr)
        db = 20*np.log10(np.sqrt(np.mean(ch_sig[i0:i1]**2)) + 1e-12)
        # Visual bar char
        if db > -15: c = "#"
        elif db > -20: c = "="
        elif db > -26: c = "-"
        else: c = "."
        vals.append(f"{c}({db:4.0f})")
    vis = "".join([v[0] for v in vals[:4]]) + "|" + "".join([v[0] for v in vals[4:8]]) + "|" + "".join([v[0] for v in vals[8:12]]) + "|" + "".join([v[0] for v in vals[12:16]])
    print(f"B{bar:02d}: [{vis}]  " + " ".join([f"{v[2:5]}" for v in vals]))

# 2. Extract HIGH-REGISTER MELODY (MIDI 66=Gb4 to MIDI 96=C7) via CQT on m_harm for B09..B64!
# Slice just B09..B64 (13.6s..103.5s = 90s -> super fast!)
t_start = T0 + 8*BAR_S - 0.1
t_end   = T0 + 64*BAR_S + 0.2
seg = m_harm[int(t_start*sr):int(t_end*sr)]
hop = 441 # 10ms!
# 12 bins/oct from MIDI 48 (C3) to MIDI 96 (C7) = 49 bins -> super fast!
C = np.abs(librosa.cqt(seg, sr=sr, hop_length=hop, fmin=librosa.midi_to_hz(48), n_bins=49, bins_per_octave=12))
times = librosa.frames_to_time(np.arange(C.shape[1]), sr=sr, hop_length=hop) + t_start

# Also high-pass > 700Hz and compute CQT for lead clarity (MIDI 65..96)
sos_ld = scipy.signal.butter(4, 700, btype='high', fs=sr, output='sos')
seg_ld = scipy.signal.sosfiltfilt(sos_ld, seg)
C_ld = np.abs(librosa.cqt(seg_ld, sr=sr, hop_length=hop, fmin=librosa.midi_to_hz(65), n_bins=32, bins_per_octave=12))

# Suppress harmonics in C_ld? Actually in melody register (F4..C7), look at top dominant pitch per 1/16 step
# Weight slightly toward fundamental (MIDI 68..88) vs 2nd harmonic
def dump_melody(b0, b1, title, midi_min=65, midi_max=92):
    print(f"\n=== MELODY TOP PEAKS: {title} (B{b0}..B{b1}) ===")
    for bar in range(b0, b1+1):
        row = []
        for s in range(16):
            t = T0 + (bar-1)*BAR_S + s*STEP
            f0 = np.searchsorted(times, t + 0.015)
            f1 = max(f0+1, np.searchsorted(times, t + 0.085))
            spec = np.mean(C_ld[:, f0:f1], axis=1) # bins 0..31 = MIDI 65..96
            lo_b = midi_min - 65
            hi_b = midi_max - 65
            sub = spec[lo_b:hi_b+1]
            pk = int(np.argmax(sub))
            val = sub[pk]
            # Check local max energy
            if val < np.max(C_ld)*0.035:
                row.append("  . ")
            else:
                row.append(f"{mname(midi_min + pk):>4s}")
        print(f"B{bar:02d}: " + " ".join(row[:4]) + " | " + " ".join(row[4:8]) + " | " + " ".join(row[8:12]) + " | " + " ".join(row[12:16]))

dump_melody(9, 16, "Intro B Entering Lead", 65, 92)
dump_melody(17, 24, "Build 1 Lead/Arp", 65, 92)
dump_melody(25, 40, "Drop 1A Kawaii Lead", 68, 94)
dump_melody(41, 48, "Build 2 Arp/Lead", 65, 92)
dump_melody(49, 64, "Drop 1B Anthem Lead", 68, 94)
