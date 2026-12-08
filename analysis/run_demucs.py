import os, time, torch, soundfile as sf, numpy as np
from demucs.pretrained import get_model
from demucs.apply import apply_model

t0 = time.time()
torch.set_num_threads(24)
src = r'C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac'
y, sr = sf.read(src, dtype='float32') # (N, 2)
wav = torch.from_numpy(y.T).unsqueeze(0) # (1, 2, N)

print("Loading htdemucs_6s...")
model = get_model("htdemucs_6s")
model.eval()
print("Sources:", model.sources, "Model SR:", model.samplerate)

# Normalize as demucs does
ref = wav.mean(1)
wav_n = (wav - ref.mean()) / (ref.std() + 1e-8)

print("Separating...")
with torch.no_grad():
    sources = apply_model(model, wav_n, shifts=1, split=True, overlap=0.25, progress=True)[0]
sources = sources * (ref.std() + 1e-8) + ref.mean()

out_dir = "analysis/stems/htdemucs_6s"
for name, s in zip(model.sources, sources):
    arr = s.cpu().numpy().T
    rms_db = 20 * np.log10(np.sqrt(np.mean(arr**2)) + 1e-12)
    sf.write(f"{out_dir}/{name}.wav", arr, sr, subtype="FLOAT")
    print(f"Saved {name}.wav | RMS: {rms_db:.2f} dB")
print(f"Done in {time.time()-t0:.1f}s")
