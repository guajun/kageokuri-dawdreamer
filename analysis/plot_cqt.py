import soundfile as sf, numpy as np, librosa, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

y_oth, sr = sf.read("analysis/stems/htdemucs_6s/other.wav", dtype="float32")
y_voc, _  = sf.read("analysis/stems/htdemucs_6s/vocals.wav", dtype="float32")
y_pia, _  = sf.read("analysis/stems/htdemucs_6s/piano.wav", dtype="float32")
y_gui, _  = sf.read("analysis/stems/htdemucs_6s/guitar.wav", dtype="float32")
y_harm = y_oth + y_voc + y_pia + y_gui
mid  = 0.5*(y_harm[:,0] + y_harm[:,1])
side = 0.5*(y_harm[:,0] - y_harm[:,1])

T0 = 0.900
BAR_S = 1.600
NAMES = ['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
def mname(m): return f"{NAMES[m%12]}{m//12-1}"

def plot_section(b_start, b_end, fname, title, midi_lo=48, midi_hi=96, mode="mid"):
    t0 = T0 + (b_start - 1)*BAR_S
    t1 = T0 + b_end*BAR_S
    s0, s1 = int(t0*sr), int(t1*sr)
    hop = 220 # 5ms
    n_bins = (midi_hi - midi_lo + 1) * 2 # 24 bins/oct (quarter-tone res for glides!)
    if mode == "center":
        Cm = np.abs(librosa.cqt(mid[s0:s1], sr=sr, hop_length=hop, fmin=librosa.midi_to_hz(midi_lo), n_bins=n_bins, bins_per_octave=24))
        Cs = np.abs(librosa.cqt(side[s0:s1], sr=sr, hop_length=hop, fmin=librosa.midi_to_hz(midi_lo), n_bins=n_bins, bins_per_octave=24))
        C = np.maximum(1e-5, Cm - 0.7 * Cs)
    elif mode == "side":
        C = np.abs(librosa.cqt(side[s0:s1], sr=sr, hop_length=hop, fmin=librosa.midi_to_hz(midi_lo), n_bins=n_bins, bins_per_octave=24))
    else:
        C = np.abs(librosa.cqt(mid[s0:s1], sr=sr, hop_length=hop, fmin=librosa.midi_to_hz(midi_lo), n_bins=n_bins, bins_per_octave=24))
    C_db = librosa.amplitude_to_db(C, ref=np.max)

    fig, ax = plt.subplots(figsize=(20, 9), dpi=130)
    extent = [b_start, b_end + 1, midi_lo - 0.25, midi_hi + 0.75]
    ax.imshow(C_db, origin="lower", aspect="auto", extent=extent, cmap="magma", vmin=-42, vmax=0)
    # Horizontal lines for Db major diatonic notes!
    diatonic = {0, 1, 3, 5, 6, 8, 10}
    yticks, ylabels = [], []
    for m in range(midi_lo, midi_hi + 1):
        if m % 12 in diatonic:
            yticks.append(m)
            ylabels.append(mname(m))
            lw = 0.7 if m % 12 in (1, 10) else 0.35
            col = "cyan" if m % 12 == 1 else ("lime" if m % 12 == 10 else "white")
            ax.axhline(m, color=col, alpha=0.35, linewidth=lw)
    ax.set_yticks(yticks)
    ax.set_yticklabels(ylabels, fontsize=8)
    # Vertical grid: strong bar lines, lighter beat lines, faint 1/8 lines
    xticks = []
    for b in range(b_start, b_end + 2):
        ax.axvline(b, color="yellow", alpha=0.8, linewidth=1.1)
        xticks.append(b)
        if b <= b_end:
            for bt in range(1, 4):
                ax.axvline(b + bt*0.25, color="white", alpha=0.35, linewidth=0.5, linestyle="--")
    ax.set_xticks(xticks)
    ax.set_xticklabels([f"B{b}" for b in xticks], fontsize=9)
    ax.set_title(title, fontsize=13)
    ax.set_xlabel("Musical Bar (1 bar = 4 beats = 1.6s at 150 BPM)")
    plt.tight_layout()
    plt.savefig(f"analysis/plots/{fname}", dpi=130)
    plt.close(fig)
    print("Saved", fname)

plot_section(9, 16,  "01_introB_lead.png",   "Intro B (B09-B16) Mid CQT [C4..C7]", 60, 96, "mid")
plot_section(17, 24, "02_build1_lead.png",   "Build 1 (B17-B24) Mid CQT [C4..C7]", 60, 96, "mid")
plot_section(25, 32, "03_drop1a_p1.png",     "Drop 1A Part 1 (B25-B32) Center-Isolated CQT [C4..C7]", 60, 96, "center")
plot_section(33, 40, "04_drop1a_p2.png",     "Drop 1A Part 2 (B33-B40) Center-Isolated CQT [C4..C7]", 60, 96, "center")
plot_section(41, 48, "05_build2_arp.png",    "Build 2 (B41-B48) Mid CQT [C4..C7]", 60, 96, "mid")
plot_section(49, 56, "06_drop1b_p1.png",     "Drop 1B Part 1 (B49-B56) Mid CQT [C4..C7]", 60, 96, "mid")
plot_section(57, 64, "07_drop1b_p2.png",     "Drop 1B Part 2 (B57-B64) Mid CQT [C4..C7]", 60, 96, "mid")
plot_section(25, 32, "08_drop1a_chords.png", "Drop 1A (B25-B32) Side/Chords CQT [C3..C6]", 48, 84, "side")
plot_section(49, 64, "09_drop1b_chords.png", "Drop 1B (B49-B64) Side/Chords CQT [C3..C6]", 48, 84, "side")
