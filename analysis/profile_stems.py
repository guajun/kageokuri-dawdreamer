import soundfile as sf, numpy as np, subprocess, imageio_ffmpeg

stems = ['drums', 'bass', 'other', 'piano', 'vocals', 'guitar']
data = {}
for s in stems:
    y, sr = sf.read(f"analysis/stems/htdemucs_6s/{s}.wav", dtype='float32')
    data[s] = y

T0 = 0.900
BAR_S = 1.600
sections = [
    ("IntroA  (B01-08)", 1, 8),
    ("IntroB  (B09-16)", 9, 16),
    ("Build1  (B17-24)", 17, 24),
    ("Drop1A  (B25-40)", 25, 40),
    ("Build2  (B41-48)", 41, 48),
    ("Drop1B  (B49-64)", 49, 64),
    ("Break2A (B65-72)", 65, 72),
    ("Break2B (B73-80)", 73, 80),
    ("Build3  (B81-88)", 81, 88),
    ("Drop2A  (B89-104)", 89, 104),
    ("Build4  (B105-112)", 105, 112),
    ("Drop2B  (B113-128)", 113, 128),
    ("OutroA  (B129-136)", 129, 136),
    ("OutroB  (B137-144)", 137, 144),
]

print(f"{'Section':20s} | " + " | ".join([f"{s:7s}" for s in stems]))
print("-" * 80)
for name, b0, b1 in sections:
    i0 = int(round((T0 + (b0-1)*BAR_S)*sr))
    i1 = int(round((T0 + b1*BAR_S)*sr))
    vals = []
    for s in stems:
        seg = data[s][i0:i1]
        db = 20*np.log10(np.sqrt(np.mean(seg**2)) + 1e-12)
        vals.append(f"{db:7.1f}")
    print(f"{name:20s} | " + " | ".join(vals))

# Export Cycle 1 stem listening clips (13s..104s covers IntroB, Build1, Drop1A, Build2, Drop1B)
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
clips = [
    ("drums_drop1a_1b", "drums", 25.5, 78.0),
    ("bass_drop1a_1b",  "bass",  25.5, 78.0),
    ("other_build1_drop1a", "other", 13.5, 52.0),
    ("other_build2_drop1b", "other", 64.5, 40.0),
    ("vocals_full_c1", "vocals", 13.5, 90.0),
    ("piano_c1", "piano", 0.0, 104.0),
]
for cname, stem, ss, dur in clips:
    src_wav = f"analysis/stems/htdemucs_6s/{stem}.wav"
    out_mp3 = f"analysis/stem_clips/{cname}.mp3"
    subprocess.run([ffmpeg, '-y', '-loglevel', 'error', '-ss', str(ss), '-t', str(dur), '-i', src_wav, '-b:a', '128k', out_mp3], check=True)
print("Exported stem listening clips.")
