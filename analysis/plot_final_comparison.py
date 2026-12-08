"""Generate high-resolution visual comparison (Original vs DAWDreamer exp/symbolic-precision-v2)."""
from __future__ import annotations
import json
import numpy as np
import soundfile as sf
import scipy.signal
import librosa
import librosa.display
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.config import SAMPLE_RATE

ORIG_PATH = r"C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac"
BUILD_PATH = "build/Kageokuri.flac"

def main():
    yo, sr = sf.read(ORIG_PATH, dtype="float32")
    yb, _  = sf.read(BUILD_PATH, dtype="float32")
    N = min(len(yo), len(yb))
    mo = yo[:N].mean(axis=1)
    mb = yb[:N].mean(axis=1)

    with open("analysis/eval_report.json") as f:
        rep = json.load(f)
    with open("analysis/event_eval_report.json") as f:
        erep = json.load(f)

    fig = plt.figure(figsize=(16, 12), dpi=140, facecolor="#0e1117")
    gs = fig.add_gridspec(3, 2, height_ratios=[1.0, 1.1, 1.0], hspace=0.35, wspace=0.22)

    def style_ax(ax, title):
        ax.set_facecolor("#161b22")
        ax.set_title(title, color="#f0f6fc", fontsize=11, fontweight="bold", pad=8)
        ax.tick_params(colors="#c9d1d9", labelsize=8.5)
        for sp in ax.spines.values():
            sp.set_color("#30363d")

    # 1. Full-track RMS envelope overlay (0..235.2s)
    ax0 = fig.add_subplot(gs[0, :])
    style_ax(ax0, f"Full-Track RMS Envelope Overlay — EnvCor = {rep['full']['env_corr']:.4f} | MelCos = {rep['full']['mel_cos']:.4f} | RMS diff = {rep['full']['rms_build_db'] - rep['full']['rms_orig_db']:+.2f} dB")
    hop = 2205 # 50ms
    eo = librosa.feature.rms(y=mo, frame_length=4410, hop_length=hop)[0]
    eb = librosa.feature.rms(y=mb, frame_length=4410, hop_length=hop)[0]
    t = np.arange(len(eo)) * hop / sr
    ax0.plot(t, 20*np.log10(eo + 1e-6), color="#58a6ff", lw=1.1, alpha=0.88, label="Original Kageokuri.flac")
    ax0.plot(t, 20*np.log10(eb + 1e-6), color="#f78166", lw=1.0, alpha=0.82, label="DAWDreamer Pure Synthesis (exp/symbolic-precision-v2)")
    ax0.set_xlim(0, 235.2)
    ax0.set_ylim(-52, 0)
    ax0.set_ylabel("RMS (dBFS)", color="#c9d1d9", fontsize=9)
    ax0.set_xlabel("Time (s)", color="#c9d1d9", fontsize=9)
    ax0.legend(loc="lower center", ncol=2, frameon=False, labelcolor="#f0f6fc", fontsize=9)
    ax0.grid(color="#30363d", alpha=0.45, ls="--")

    # 2. Mel Spectrogram Original vs Build (0..105s = Full Cycle 1 incl. Build2 01:11-01:16)
    n_c1 = int(105.0 * sr)
    So = librosa.power_to_db(librosa.feature.melspectrogram(y=mo[:n_c1], sr=sr, n_fft=2048, hop_length=512, n_mels=80, fmax=16000), ref=np.max)
    Sb = librosa.power_to_db(librosa.feature.melspectrogram(y=mb[:n_c1], sr=sr, n_fft=2048, hop_length=512, n_mels=80, fmax=16000), ref=np.max)
    ax1 = fig.add_subplot(gs[1, 0])
    style_ax(ax1, "Original Cycle 1 Log-Mel Spectrogram (0–105s)")
    librosa.display.specshow(So, sr=sr, hop_length=512, x_axis="time", y_axis="mel", fmax=16000, ax=ax1, cmap="magma")
    ax1.set_xlabel("Time (s)", color="#c9d1d9", fontsize=9)
    ax1.set_ylabel("Hz", color="#c9d1d9", fontsize=9)

    ax2 = fig.add_subplot(gs[1, 1])
    style_ax(ax2, "DAWDreamer Build Cycle 1 Log-Mel Spectrogram (0–105s)")
    librosa.display.specshow(Sb, sr=sr, hop_length=512, x_axis="time", y_axis="mel", fmax=16000, ax=ax2, cmap="magma")
    ax2.set_xlabel("Time (s)", color="#c9d1d9", fontsize=9)
    ax2.set_ylabel("Hz", color="#c9d1d9", fontsize=9)

    # 3. Welch Power Spectral Density comparison
    ax3 = fig.add_subplot(gs[2, 0])
    style_ax(ax3, f"Full-Track Welch PSD (6-Band MAE = {rep['full']['band_mae_db']:.2f} dB)")
    fo, Po = scipy.signal.welch(mo, fs=sr, nperseg=8192)
    fb, Pb = scipy.signal.welch(mb, fs=sr, nperseg=8192)
    ax3.semilogx(fo[1:], 10*np.log10(Po[1:] + 1e-12), color="#58a6ff", lw=1.3, label="Original")
    ax3.semilogx(fb[1:], 10*np.log10(Pb[1:] + 1e-12), color="#f78166", lw=1.2, alpha=0.88, label="DAWDreamer Build")
    ax3.set_xlim(25, 18000)
    ax3.set_ylim(-95, -22)
    ax3.set_xlabel("Frequency (Hz)", color="#c9d1d9", fontsize=9)
    ax3.set_ylabel("PSD (dB/Hz)", color="#c9d1d9", fontsize=9)
    ax3.legend(frameon=False, labelcolor="#f0f6fc", fontsize=9)
    ax3.grid(color="#30363d", alpha=0.45, ls="--", which="both")

    # 4. Symbolic Event-Level Metrics Bar Chart
    ax4 = fig.add_subplot(gs[2, 1])
    style_ax(ax4, "Event-Level Symbolic Precision & Stem ADSR Alignment")
    dcls = erep.get("drums", {}).get("drumsep_classes", {})
    bsyn = erep.get("bass_synth", {})
    labels = [
        "Kick F1", "Snare F1", "HiHat F1",
        "Drop1A BassEnv", "Drop2A BassEnv", "Drop1B BassChr",
        "Build2 SynEnv", "Drop1A SynEnv", "Drop1B SynEnv",
    ]
    vals = [
        dcls.get("kick", {}).get("f1", 0),
        dcls.get("snare", {}).get("f1", 0),
        dcls.get("hh", {}).get("f1", 0),
        bsyn.get("bass", {}).get("Drop1A", {}).get("env_corr", 0),
        bsyn.get("bass", {}).get("Drop2A", {}).get("env_corr", 0),
        bsyn.get("bass", {}).get("Drop1B", {}).get("chroma", 0),
        bsyn.get("synth", {}).get("Build2", {}).get("env_corr", 0),
        bsyn.get("synth", {}).get("Drop1A", {}).get("env_corr", 0),
        bsyn.get("synth", {}).get("Drop1B", {}).get("env_corr", 0),
    ]
    colors = ["#3fb950", "#3fb950", "#3fb950", "#58a6ff", "#58a6ff", "#58a6ff", "#d2a8ff", "#d2a8ff", "#d2a8ff"]
    y_pos = np.arange(len(labels))
    bars = ax4.barh(y_pos, vals, color=colors, height=0.62, alpha=0.88)
    ax4.set_yticks(y_pos)
    ax4.set_yticklabels(labels, color="#c9d1d9", fontsize=8.5)
    ax4.invert_yaxis()
    ax4.set_xlim(0, 1.08)
    ax4.set_xlabel("Score / Correlation", color="#c9d1d9", fontsize=9)
    for bar, v in zip(bars, vals):
        ax4.text(v + 0.015, bar.get_y() + bar.get_height()/2, f"{v:.3f}", va="center", color="#f0f6fc", fontsize=8.5)
    ax4.grid(color="#30363d", alpha=0.45, ls="--", axis="x")

    fig.suptitle("Kageokuri — Pure DAWDreamer + Faust DSP Symbolic Reverse-Engineering (exp/symbolic-precision-v2)", color="#f0f6fc", fontsize=13, fontweight="bold", y=0.98)
    plt.savefig("analysis/final_comparison.png", dpi=140, bbox_inches="tight", facecolor=fig.get_facecolor())
    print("Saved analysis/final_comparison.png")

if __name__ == "__main__":
    main()
