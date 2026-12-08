import soundfile as sf, numpy as np, scipy.signal, json

y, sr = sf.read("analysis/stems/htdemucs_6s/bass.wav", dtype="float32")
mono = 0.5*(y[:,0] + y[:,1])

T0 = 0.900
BAR_S = 1.600
STEP = 0.100 # 1/16 note

# Fast exact fundamental detection via zero-padded FFT (N=16384 -> 2.7Hz resolution, interpolated peak!) in 30-160Hz band!
def mname(m):
    ns = ['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
    return f"{ns[m%12]}{m//12-1}"

def get_bass_pitch(seg, sr):
    # Windowed zero-padded FFT
    w = np.hanning(len(seg))
    Nfft = 32768
    spec = np.abs(np.fft.rfft(seg * w, n=Nfft))
    freqs = np.fft.rfftfreq(Nfft, 1.0/sr)
    # Search 30..160 Hz (B0..Eb3)
    mask = (freqs >= 30) & (freqs <= 160)
    idx_off = np.where(mask)[0][0]
    sub = spec[mask]
    pk = int(np.argmax(sub)) + idx_off
    # Parabolic interpolation
    if 0 < pk < len(spec)-1:
        a, b, c = spec[pk-1], spec[pk], spec[pk+1]
        delta = 0.5*(a - c) / (a - 2*b + c + 1e-12)
    else:
        delta = 0.0
    f0 = (pk + delta) * sr / Nfft
    midi = 69.0 + 12.0 * np.log2(max(f0, 1e-6) / 440.0)
    return f0, midi

def dump_bass(b0, b1, title):
    print(f"\n=== BASS ({title}, B{b0}..B{b1}) ===")
    for bar in range(b0, b1+1):
        row = []
        for s in range(16):
            t = T0 + (bar-1)*BAR_S + s*STEP
            i0, i1 = int((t+0.010)*sr), int((t+0.095)*sr)
            seg = mono[i0:i1]
            rms = 20*np.log10(np.sqrt(np.mean(seg**2)) + 1e-12)
            if rms < -26:
                row.append("  . ")
            else:
                f0, mf = get_bass_pitch(seg, sr)
                mi = int(round(mf))
                # Show slide indicator if >0.25 semitones off!
                diff = mf - mi
                tag = "^" if diff > 0.25 else ("v" if diff < -0.25 else "")
                row.append(f"{mname(mi)+tag:>4s}")
        print(f"B{bar:03d}: " + " ".join(row[:4]) + " | " + " ".join(row[4:8]) + " | " + " ".join(row[8:12]) + " | " + " ".join(row[12:16]))

dump_bass(25, 40, "Drop 1A")
dump_bass(49, 64, "Drop 1B")
dump_bass(89, 104, "Drop 2A")
dump_bass(113, 128, "Drop 2B")
