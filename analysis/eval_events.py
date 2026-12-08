"""Event-level symbolic & ADSR evaluation harness comparing our DAWDreamer score/stems against separated target stems."""
from __future__ import annotations
import os, glob, json
import numpy as np
import soundfile as sf
import scipy.signal
import librosa
import mir_eval

from src.config import SAMPLE_RATE, T0_SEC, BAR_SEC, STEP16_SEC
from src.score.drums_score import build_drum_hits
from src.score.piano_score import build_piano_chords_score, build_piano_ostinato_score
from src.score.theory import bar_time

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

def _sec_slice(b0: int, b1: int, sr: int = SAMPLE_RATE):
    return int(round((T0_SEC + (b0 - 1) * BAR_SEC) * sr)), int(round((T0_SEC + b1 * BAR_SEC) * sr))

def _env_corr(a: np.ndarray, b: np.ndarray, hop: int = 441) -> float:
    ra = librosa.feature.rms(y=a, frame_length=1024, hop_length=hop)[0]
    rb = librosa.feature.rms(y=b, frame_length=1024, hop_length=hop)[0]
    if np.std(ra) < 1e-7 or np.std(rb) < 1e-7:
        return 0.0
    return float(np.corrcoef(ra, rb)[0, 1])

def _onset_corr(a: np.ndarray, b: np.ndarray, sr: int = SAMPLE_RATE) -> float:
    oa = librosa.onset.onset_strength(y=a, sr=sr, hop_length=512)
    ob = librosa.onset.onset_strength(y=b, sr=sr, hop_length=512)
    if np.std(oa) < 1e-7 or np.std(ob) < 1e-7:
        return 0.0
    return float(np.corrcoef(oa, ob)[0, 1])

def _chroma_cos(a: np.ndarray, b: np.ndarray, sr: int = SAMPLE_RATE) -> float:
    ca = librosa.feature.chroma_stft(y=a, sr=sr, n_fft=4096, hop_length=512)
    cb = librosa.feature.chroma_stft(y=b, sr=sr, n_fft=4096, hop_length=512)
    return float(np.sum(ca * cb) / (np.linalg.norm(ca) * np.linalg.norm(cb) + 1e-12))

def _detect_drum_onsets(y: np.ndarray, sr: int, delta: float = 0.08, wait_ms: float = 45.0, min_rms_db: float = -36.0) -> np.ndarray:
    hop = 256
    oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    if np.max(oenv) < 1e-6:
        return np.array([], dtype=np.float64)
    oenv_norm = oenv / (np.max(oenv) + 1e-9)
    wait = max(1, int(round((wait_ms / 1000.0) * sr / hop)))
    peaks = librosa.util.peak_pick(oenv_norm, pre_max=3, post_max=3, pre_avg=5, post_avg=5, delta=delta, wait=wait)
    times = librosa.frames_to_time(peaks, sr=sr, hop_length=hop)
    # Filter quiet bleed hits
    valid = []
    win = int(0.035 * sr)
    for t in times:
        idx = int(t * sr)
        seg = y[max(0, idx - int(0.005 * sr)):min(len(y), idx + win)]
        rms_db = 20.0 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12)
        if rms_db >= min_rms_db:
            valid.append(float(t))
    return np.array(valid, dtype=np.float64)

def eval_drums() -> dict:
    res = {}
    drumsep_dir = "analysis/stems/drumsep"
    ft_drums_path = "analysis/stems/htdemucs_ft/Kageokuri/drums.wav"
    if not os.path.exists(ft_drums_path):
        ft_drums_path = "analysis/stems/htdemucs_6s/drums.wav"
    build_drums_path = "analysis/stems/build/drums.wav"

    hits = build_drum_hits()
    # Map our symbolic drum classes to DrumSep 6 stems
    class_map = {
        "kick":  ["kick"],
        "snare": ["snare", "clap", "bsnare"],
        "toms":  ["tom"],
        "hh":    ["ch", "oh"],
        "ride":  ["ride"],
        "crash": ["crash"],
    }

    if os.path.isdir(drumsep_dir):
        print("\n=== DRUMSEP SYMBOLIC EVENT F1 (±35ms) ===")
        print(f"{'Class':8s} | {'RefHits':7s} | {'EstHits':7s} | {'Prec':6s} | {'Rec':6s} | {'F1':6s}")
        print("-" * 56)
        res["drumsep_classes"] = {}
        for cls, our_keys in class_map.items():
            matches = glob.glob(os.path.join(drumsep_dir, f"*({cls})*.wav"))
            if not matches:
                continue
            y, sr = sf.read(matches[0], dtype="float32")
            y = y.mean(axis=1) if y.ndim > 1 else y
            thr = {"kick": -28.0, "snare": -28.0, "toms": -30.0, "hh": -34.0, "ride": -32.0, "crash": -26.0}[cls]
            dlt = {"kick": 0.10, "snare": 0.08, "toms": 0.12, "hh": 0.07, "ride": 0.10, "crash": 0.14}[cls]
            ref_t = _detect_drum_onsets(y, sr, delta=dlt, wait_ms=45.0, min_rms_db=thr)
            est_t = sorted(set(round(bar_time(b, s), 4) for k in our_keys for b, s, _ in hits[k]))
            est_t = np.array(est_t, dtype=np.float64)
            if len(ref_t) > 0 and len(est_t) > 0:
                f1, prec, rec = mir_eval.onset.f_measure(ref_t, est_t, window=0.035)
            else:
                f1 = prec = rec = 0.0
            res["drumsep_classes"][cls] = {
                "ref_hits": int(len(ref_t)), "est_hits": int(len(est_t)),
                "precision": round(float(prec), 4), "recall": round(float(rec), 4), "f1": round(float(f1), 4),
            }
            print(f"{cls:8s} | {len(ref_t):7d} | {len(est_t):7d} | {prec:6.4f} | {rec:6.4f} | {f1:6.4f}")

    if os.path.exists(ft_drums_path) and os.path.exists(build_drums_path):
        yd_o, _ = sf.read(ft_drums_path, dtype="float32")
        yd_b, _ = sf.read(build_drums_path, dtype="float32")
        mo, mb = yd_o.mean(axis=1), yd_b.mean(axis=1)
        print("\n=== DRUM STEM ADSR/ONSET ALIGNMENT BY SECTION ===")
        print(f"{'Section':8s} | {'DrumEnv':7s} | {'DrumOns':7s}")
        print("-" * 30)
        res["drum_sections"] = {}
        for name, b0, b1 in SECTIONS:
            if name in ("IntroA", "IntroB", "Break2A", "Break2B", "OutroA", "OutroB"):
                continue
            i0, i1 = _sec_slice(b0, b1)
            ec = _env_corr(mo[i0:i1], mb[i0:i1])
            oc = _onset_corr(mo[i0:i1], mb[i0:i1])
            res["drum_sections"][name] = {"env_corr": round(ec, 4), "onset_corr": round(oc, 4)}
            print(f"{name:8s} | {ec:7.4f} | {oc:7.4f}")
    return res

def eval_piano() -> dict:
    kong_path = "analysis/transcriptions/kong_piano.json"
    if not os.path.exists(kong_path):
        return {}
    with open(kong_path) as f:
        kong = json.load(f)

    ours = build_piano_chords_score() + build_piano_ostinato_score()
    print("\n=== PIANO SYMBOLIC NOTE F1 (vs Kong High-Res Transcription) ===")
    print(f"{'Section':12s} | {'RefN':5s} | {'EstN':5s} | {'OnsF1':6s} | {'OnsOffF1':8s}")
    print("-" * 50)
    res = {}
    ranges = [
        ("intro_orig",  "IntroA",  1, 8),
        ("intro_orig",  "IntroB",  9, 16),
        ("break2_orig", "Break2A", 65, 72),
        ("break2_orig", "Break2B", 73, 80),
        ("outro_orig",  "OutroA",  129, 136),
        ("outro_orig",  "OutroB",  137, 144),
    ]
    for src_key, name, b0, b1 in ranges:
        if src_key not in kong:
            continue
        t0 = T0_SEC + (b0 - 1) * BAR_SEC - 0.05
        t1 = T0_SEC + b1 * BAR_SEC + 0.05
        ref_notes = [n for n in kong[src_key]["notes"] if t0 <= n["onset"] <= t1]
        est_notes = [n for n in ours if t0 <= n.start_sec <= t1]
        if not ref_notes or not est_notes:
            continue
        ref_int = np.array([[n["onset"], max(n["onset"] + 0.05, n["offset"])] for n in ref_notes], dtype=np.float64)
        ref_pit = np.array([librosa.midi_to_hz(n["midi"]) for n in ref_notes], dtype=np.float64)
        est_int = np.array([[n.start_sec, max(n.start_sec + 0.05, n.start_sec + n.dur_sec)] for n in est_notes], dtype=np.float64)
        est_pit = np.array([librosa.midi_to_hz(n.pitch) for n in est_notes], dtype=np.float64)
        _, _, f1_ons, _ = mir_eval.transcription.precision_recall_f1_overlap(
            ref_int, ref_pit, est_int, est_pit, onset_tolerance=0.05, offset_ratio=None
        )
        _, _, f1_off, _ = mir_eval.transcription.precision_recall_f1_overlap(
            ref_int, ref_pit, est_int, est_pit, onset_tolerance=0.05, offset_ratio=0.35
        )
        res[name] = {
            "ref_notes": len(ref_notes), "est_notes": len(est_notes),
            "onset_f1": round(float(f1_ons), 4), "onset_offset_f1": round(float(f1_off), 4),
        }
        print(f"{name:12s} | {len(ref_notes):5d} | {len(est_notes):5d} | {f1_ons:6.4f} | {f1_off:8.4f}")
    return res

def eval_bass_and_synth() -> dict:
    res = {"bass": {}, "synth": {}}
    ft_dir = "analysis/stems/htdemucs_ft/Kageokuri"
    if not os.path.isdir(ft_dir):
        ft_dir = "analysis/stems/htdemucs_6s"
    b_dir = "analysis/stems/build"
    if not os.path.isdir(b_dir):
        return res

    # Bass comparison
    bo, _ = sf.read(os.path.join(ft_dir, "bass.wav"), dtype="float32")
    bb, _ = sf.read(os.path.join(b_dir, "bass.wav"), dtype="float32")
    bmo, bmb = bo.mean(axis=1), bb.mean(axis=1)
    print("\n=== BASS STEM GATE/ADSR & CHROMA BY SECTION ===")
    print(f"{'Section':8s} | {'BassEnv':7s} | {'BassChr':7s} | {'OrigRMS':7s} | {'BldRMS':7s}")
    print("-" * 50)
    for name, b0, b1 in SECTIONS:
        if name not in ("Build1", "Drop1A", "Build2", "Drop1B", "Drop2A", "Drop2B"):
            continue
        i0, i1 = _sec_slice(b0, b1)
        ec = _env_corr(bmo[i0:i1], bmb[i0:i1])
        cc = _chroma_cos(bmo[i0:i1], bmb[i0:i1])
        ro = 20 * np.log10(np.sqrt(np.mean(bmo[i0:i1]**2)) + 1e-12)
        rb = 20 * np.log10(np.sqrt(np.mean(bmb[i0:i1]**2)) + 1e-12)
        res["bass"][name] = {"env_corr": round(ec, 4), "chroma": round(cc, 4), "orig_rms": round(float(ro), 1), "build_rms": round(float(rb), 1)}
        print(f"{name:8s} | {ec:7.4f} | {cc:7.4f} | {ro:7.1f} | {rb:7.1f}")

    # Synth/Harmonic comparison (other + vocals vs our synth stem)
    oo, _ = sf.read(os.path.join(ft_dir, "other.wav"), dtype="float32")
    vo, _ = sf.read(os.path.join(ft_dir, "vocals.wav"), dtype="float32")
    sb, _ = sf.read(os.path.join(b_dir, "synth.wav"), dtype="float32")
    smo = (oo + vo).mean(axis=1)
    smb = sb.mean(axis=1)
    print("\n=== SYNTH/LEAD/CHORDS GATE/ONSET/CHROMA BY SECTION ===")
    print(f"{'Section':8s} | {'SynEnv':7s} | {'SynOns':7s} | {'SynChr':7s}")
    print("-" * 40)
    for name, b0, b1 in SECTIONS:
        if name not in ("IntroB", "Build1", "Drop1A", "Build2", "Drop1B", "Build3", "Drop2A", "Build4", "Drop2B"):
            continue
        i0, i1 = _sec_slice(b0, b1)
        ec = _env_corr(smo[i0:i1], smb[i0:i1])
        oc = _onset_corr(smo[i0:i1], smb[i0:i1])
        cc = _chroma_cos(smo[i0:i1], smb[i0:i1])
        res["synth"][name] = {"env_corr": round(ec, 4), "onset_corr": round(oc, 4), "chroma": round(cc, 4)}
        print(f"{name:8s} | {ec:7.4f} | {oc:7.4f} | {cc:7.4f}")
    return res

def main():
    report = {
        "drums": eval_drums(),
        "piano": eval_piano(),
        "bass_synth": eval_bass_and_synth(),
    }
    with open("analysis/event_eval_report.json", "w") as f:
        json.dump(report, f, indent=2)
    print("\nSaved analysis/event_eval_report.json")

if __name__ == "__main__":
    main()
