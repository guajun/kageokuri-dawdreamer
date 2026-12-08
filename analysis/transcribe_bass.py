import soundfile as sf, numpy as np, librosa, scipy.signal, json

y, sr = sf.read("analysis/stems/htdemucs_6s/bass.wav", dtype="float32")
mono = 0.5*(y[:,0] + y[:,1])

T0 = 0.900
BAR_S = 1.600
STEP_S = 0.100 # 1/16 note

# Use CQT in bass register (MIDI 24=C1=32.7Hz to MIDI 60=C4=261.6Hz) with 3 bins/semitone for slide detection!
hop = 220 # 5ms
C = np.abs(librosa.cqt(mono, sr=sr, hop_length=hop, fmin=librosa.midi_to_hz(24), n_bins=37*3, bins_per_octave=36))
times = librosa.frames_to_time(np.arange(C.shape[1]), sr=sr, hop_length=hop)

def mname(m):
    ns = ['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
    return f"{ns[m%12]}{m//12-1}"

# Also compute RMS in 1/16th steps (0..15) for each bar
# Sub-band < 120 Hz for fundamental pitch clarity!
sos_sub = scipy.signal.butter(4, 150, btype='low', fs=sr, output='sos')
sub = scipy.signal.sosfiltfilt(sos_sub, mono)
C_sub = np.abs(librosa.cqt(sub, sr=sr, hop_length=hop, fmin=librosa.midi_to_hz(24), n_bins=30*3, bins_per_octave=36))

def summarize_bars(b_start, b_end, title):
    print(f"\n=== BASS: {title} (Bars {b_start}..{b_end}) ===")
    for bar in range(b_start, b_end+1):
        row = []
        for s in range(16):
            t0 = T0 + (bar-1)*BAR_S + s*STEP_S
            t1 = t0 + STEP_S
            i0, i1 = int(t0*sr), int(t1*sr)
            rms = 20*np.log10(np.sqrt(np.mean(mono[i0:i1]**2)) + 1e-12)
            if rms < -30:
                row.append("  . ")
            else:
                f0 = np.searchsorted(times, t0 + 0.015)
                f1 = max(f0+1, np.searchsorted(times, t1 - 0.010))
                spec = np.mean(C_sub[:, f0:f1], axis=1)
                b_idx = int(np.argmax(spec))
                midi_f = 24.0 + b_idx / 3.0
                midi_i = int(round(midi_f))
                # Check if strong attack vs sustain
                row.append(f"{mname(midi_i):>4s}")
        # Compact print
        print(f"B{bar:03d}: " + " ".join(row[:4]) + " | " + " ".join(row[4:8]) + " | " + " ".join(row[8:12]) + " | " + " ".join(row[12:16]))

summarize_bars(17, 64, "Cycle 1 Build1 + Drop1A + Build2 + Drop1B")
summarize_bars(89, 104, "Cycle 2 Drop2A (check diff vs Drop1A)")
summarize_bars(113, 128, "Cycle 2 Drop2B (check diff vs Drop1B)")
