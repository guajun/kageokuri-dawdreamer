"""Quantitative & perceptual evaluation harness comparing rendered build vs original Kageokuri.flac."""
from __future__ import annotations
import os, sys, json, subprocess
import numpy as np
import soundfile as sf
import scipy.signal
import librosa
import imageio_ffmpeg

from src.config import SAMPLE_RATE, T0_SEC, BAR_SEC, TOTAL_SAMPLES

ORIG_PATH = r"C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac"
BUILD_PATH = "build/Kageokuri.flac"

SECTIONS = [
    ("IntroA",  1, 8),
    ("IntroB",  9, 16),
    ("Build1",  17, 24),
    ("Drop1A",  25, 40),
    ("Build2",  41, 48),
    ("Drop1B",  49, 64),
    ("Break2A", 65, 72),
    ("Break2B", 73, 80),
    ("Build3",  81, 88),
    ("Drop2A",  89, 104),
    ("Build4",  105, 112),
    ("Drop2B",  113, 128),
    ("OutroA",  129, 136),
    ("OutroB",  137, 144),
]

def log_mel_cosine(a: np.ndarray, b: np.ndarray, sr: int) -> float:
    ma = librosa.feature.melspectrogram(y=a, sr=sr, n_fft=2048, hop_length=512, n_mels=80, fmin=30, fmax=16000)
    mb = librosa.feature.melspectrogram(y=b, sr=sr, n_fft=2048, hop_length=512, n_mels=80, fmin=30, fmax=16000)
    la = np.log1p(10.0 * ma)
    lb = np.log1p(10.0 * mb)
    return float(np.sum(la * lb) / (np.linalg.norm(la) * np.linalg.norm(lb) + 1e-12))

def chroma_cosine(a: np.ndarray, b: np.ndarray, sr: int) -> float:
    ca = librosa.feature.chroma_stft(y=a, sr=sr, n_fft=4096, hop_length=512)
    cb = librosa.feature.chroma_stft(y=b, sr=sr, n_fft=4096, hop_length=512)
    return float(np.sum(ca * cb) / (np.linalg.norm(ca) * np.linalg.norm(cb) + 1e-12))

def onset_corr(a: np.ndarray, b: np.ndarray, sr: int) -> float:
    oa = librosa.onset.onset_strength(y=a, sr=sr, hop_length=512)
    ob = librosa.onset.onset_strength(y=b, sr=sr, hop_length=512)
    if np.std(oa) < 1e-8 or np.std(ob) < 1e-8:
        return 0.0
    return float(np.corrcoef(oa, ob)[0, 1])

def rms_env_corr(a: np.ndarray, b: np.ndarray, sr: int) -> float:
    ra = librosa.feature.rms(y=a, frame_length=1024, hop_length=441)[0]
    rb = librosa.feature.rms(y=b, frame_length=1024, hop_length=441)[0]
    if np.std(ra) < 1e-8 or np.std(rb) < 1e-8:
        return 0.0
    return float(np.corrcoef(ra, rb)[0, 1])

def band_rms_err(a: np.ndarray, b: np.ndarray, sr: int) -> tuple[float, dict]:
    bands = [(30, 90), (90, 220), (220, 600), (600, 1800), (1800, 5000), (5000, 14000)]
    fa, Pa = scipy.signal.welch(a, fs=sr, nperseg=4096)
    fb, Pb = scipy.signal.welch(b, fs=sr, nperseg=4096)
    errs = {}
    for lo, hi in bands:
        m = (fa >= lo) & (fa < hi)
        da = 10.0 * np.log10(np.sum(Pa[m]) + 1e-12)
        db = 10.0 * np.log10(np.sum(Pb[m]) + 1e-12)
        errs[f"{lo}-{hi}"] = round(float(db - da), 2)
    mae = float(np.mean([abs(v) for v in errs.values()]))
    return mae, errs

def evaluate(orig_path: str = ORIG_PATH, build_path: str = BUILD_PATH, export_ab: bool = False):
    yo, sr_o = sf.read(orig_path, dtype="float32")
    yb, sr_b = sf.read(build_path, dtype="float32")
    assert sr_o == sr_b == SAMPLE_RATE, f"SR mismatch: {sr_o} vs {sr_b}"
    N = min(len(yo), len(yb))
    yo, yb = yo[:N], yb[:N]

    mo = 0.5 * (yo[:, 0] + yo[:, 1])
    mb = 0.5 * (yb[:, 0] + yb[:, 1])
    so = 0.5 * (yo[:, 0] - yo[:, 1])
    sb = 0.5 * (yb[:, 0] - yb[:, 1])

    print(f"Samples: orig={len(yo)} build={len(yb)} | Peak: orig={np.max(np.abs(yo)):.4f} build={np.max(np.abs(yb)):.4f}")
    rms_o = 20 * np.log10(np.sqrt(np.mean(mo**2)) + 1e-12)
    rms_b = 20 * np.log10(np.sqrt(np.mean(mb**2)) + 1e-12)
    sm_o = np.sqrt(np.mean(so**2)) / (np.sqrt(np.mean(mo**2)) + 1e-12)
    sm_b = np.sqrt(np.mean(sb**2)) / (np.sqrt(np.mean(mb**2)) + 1e-12)
    print(f"Full Mix RMS: orig={rms_o:.2f} dB, build={rms_b:.2f} dB (diff={rms_b-rms_o:+.2f} dB) | Side/Mid: orig={sm_o:.3f}, build={sm_b:.3f}")

    print(f"\n{'Section':8s} | {'MelCos':6s} | {'Chroma':6s} | {'Onset':6s} | {'EnvCor':6s} | {'RMSdiff':7s} | {'BandMAE':7s} | Band Diffs (dB: 30-90, 90-220, 220-600, 600-1.8k, 1.8-5k, 5-14k)")
    print("-" * 128)

    report = {"sections": {}}
    mels, chromas, onsets, envs, maes = [], [], [], [], []
    for name, b0, b1 in SECTIONS:
        i0 = int(round((T0_SEC + (b0 - 1) * BAR_SEC) * SAMPLE_RATE))
        i1 = int(round((T0_SEC + b1 * BAR_SEC) * SAMPLE_RATE))
        ao, ab = mo[i0:i1], mb[i0:i1]
        mc = log_mel_cosine(ao, ab, SAMPLE_RATE)
        cc = chroma_cosine(ao, ab, SAMPLE_RATE)
        oc = onset_corr(ao, ab, SAMPLE_RATE)
        ec = rms_env_corr(ao, ab, SAMPLE_RATE)
        ro = 20 * np.log10(np.sqrt(np.mean(ao**2)) + 1e-12)
        rb = 20 * np.log10(np.sqrt(np.mean(ab**2)) + 1e-12)
        mae, berr = band_rms_err(ao, ab, SAMPLE_RATE)
        mels.append(mc); chromas.append(cc); onsets.append(oc); envs.append(ec); maes.append(mae)
        report["sections"][name] = {
            "mel_cos": round(float(mc), 4), "chroma_cos": round(float(cc), 4), "onset_corr": round(float(oc), 4),
            "env_corr": round(float(ec), 4), "rms_diff_db": round(float(rb - ro), 2), "band_mae_db": round(float(mae), 2),
            "band_diffs_db": berr,
        }
        bstr = " ".join([f"{v:+5.1f}" for v in berr.values()])
        print(f"{name:8s} | {mc:6.4f} | {cc:6.4f} | {oc:6.4f} | {ec:6.4f} | {rb-ro:+6.2f}dB | {mae:5.2f}dB | {bstr}")

    full_mel = log_mel_cosine(mo, mb, SAMPLE_RATE)
    full_chr = chroma_cosine(mo, mb, SAMPLE_RATE)
    full_ons = onset_corr(mo, mb, SAMPLE_RATE)
    full_env = rms_env_corr(mo, mb, SAMPLE_RATE)
    full_mae, full_berr = band_rms_err(mo, mb, SAMPLE_RATE)
    print("-" * 128)
    print(f"{'FULL':8s} | {full_mel:6.4f} | {full_chr:6.4f} | {full_ons:6.4f} | {full_env:6.4f} | {rms_b-rms_o:+6.2f}dB | {full_mae:5.2f}dB | " + " ".join([f"{v:+5.1f}" for v in full_berr.values()]))

    report["full"] = {
        "mel_cos": round(float(full_mel), 4), "chroma_cos": round(float(full_chr), 4),
        "onset_corr": round(float(full_ons), 4), "env_corr": round(float(full_env), 4),
        "rms_orig_db": round(float(rms_o), 2), "rms_build_db": round(float(rms_b), 2),
        "side_mid_orig": round(float(sm_o), 4), "side_mid_build": round(float(sm_b), 4),
        "band_mae_db": round(float(full_mae), 2), "band_diffs_db": full_berr,
    }
    os.makedirs("analysis", exist_ok=True)
    with open("analysis/eval_report.json", "w") as f:
        json.dump(report, f, indent=2)

    if export_ab:
        os.makedirs("analysis/ab_clips", exist_ok=True)
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        # Export side-by-side A/B clips (Original 4 bars -> Build 4 bars, or full section build!)
        ab_specs = [
            ("ab_introA",  0.0,  13.7),
            ("ab_introB",  13.7, 26.5),
            ("ab_build1",  26.5, 39.3),
            ("ab_drop1A",  39.3, 52.1),
            ("ab_build2",  64.9, 77.7),
            ("ab_drop1B",  77.7, 90.5),
            ("ab_drop1B2", 90.5, 103.3),
            ("ab_outroB",  218.5, 235.2),
        ]
        for cname, t0, t1 in ab_specs:
            i0, i1 = int(t0 * SAMPLE_RATE), min(N, int(t1 * SAMPLE_RATE))
            gap = np.zeros((int(0.4 * SAMPLE_RATE), 2), dtype=np.float32)
            # Concatenate Original then Build for instant A/B perceptual listening!
            cat = np.concatenate([yo[i0:i1], gap, yb[i0:i1]], axis=0)
            tmp_wav = f"analysis/ab_clips/{cname}.wav"
            out_mp3 = f"analysis/ab_clips/{cname}.mp3"
            sf.write(tmp_wav, cat, SAMPLE_RATE, subtype="PCM_16")
            subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", tmp_wav, "-b:a", "128k", out_mp3], check=True)
            os.remove(tmp_wav)
        print("Exported A/B comparison clips to analysis/ab_clips/*.mp3")

if __name__ == "__main__":
    export_ab = "--ab" in sys.argv
    evaluate(export_ab=export_ab)
