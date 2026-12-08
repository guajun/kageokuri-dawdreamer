import soundfile as sf
import numpy as np
import librosa

src = r'C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac'
y, sr = sf.read(src, dtype='float32')
mono = 0.5 * (y[:, 0] + y[:, 1])

T0 = 0.900
BAR_S = 1.600
BEAT_S = 0.400
STEP16_S = 0.100 # 1/16 note = 100ms EXACTLY!

# Analyze Intro Bars 1..16 (t = 0.9s .. 26.5s) at 1/16-note resolution!
# Compute high-res CQT with 1 bin per semitone (MIDI 24..108 = C1..C8)
seg = mono[int((T0 - 0.1)*sr) : int((T0 + 16*BAR_S + 0.5)*sr)]
hop = 220 # 5ms!
C = np.abs(librosa.cqt(seg, sr=sr, hop_length=hop, fmin=librosa.midi_to_hz(24), n_bins=85, bins_per_octave=12))
C_db = librosa.amplitude_to_db(C, ref=np.max)
times = librosa.frames_to_time(np.arange(C.shape[1]), sr=sr, hop_length=hop) + (T0 - 0.1)

# For each 1/16 step in Bars 1..16, find notes that have a sharp positive energy jump (attack!)
# Compare average energy in [t+5ms, t+65ms] vs [t-50ms, t-10ms]
def midi_name(m):
    names = ['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
    return f"{names[m%12]}{m//12 - 1}"

print("=== INTRO PIANO ATTACKS (Bars 1..12, per 1/16 step) ===")
for bar in range(1, 13):
    bar_events = []
    for step in range(16):
        t = T0 + (bar - 1)*BAR_S + step*STEP16_S
        i_pre0 = np.searchsorted(times, t - 0.045)
        i_pre1 = np.searchsorted(times, t - 0.010)
        i_aft0 = np.searchsorted(times, t + 0.005)
        i_aft1 = np.searchsorted(times, t + 0.060)
        pre = np.mean(C[:, i_pre0:i_pre1], axis=1) + 1e-6
        aft = np.mean(C[:, i_aft0:i_aft1], axis=1) + 1e-6
        jump_db = 20*np.log10(aft / pre)
        aft_db = 20*np.log10(aft / (np.max(C) + 1e-9))
        # Candidate notes: jump > 5 dB and level > -38 dB, and local peak in pitch (not +/-1 semitone smear)
        hits = []
        for b in range(85):
            if jump_db[b] > 5.0 and aft_db[b] > -38.0:
                left = aft[b-1] if b > 0 else 0
                right = aft[b+1] if b < 84 else 0
                if aft[b] >= left and aft[b] >= right:
                    hits.append((b + 24, aft_db[b], jump_db[b]))
        # Filter obvious pure octave/fifth harmonics ONLY visually — print all top hits!
        if hits:
            hits.sort(key=lambda x: -x[1])
            s_hits = ",".join([f"{midi_name(m)}({lvl:.0f}dB/+{j:.0f})" for m, lvl, j in hits[:6]])
            bar_events.append(f"  s{step:02d} (b{step/4+1:.2f}): {s_hits}")
    print(f"Bar {bar:2d} (t={T0+(bar-1)*BAR_S:5.2f}s):")
    for e in bar_events:
        print(e)
