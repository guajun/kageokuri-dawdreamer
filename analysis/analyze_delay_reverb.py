import soundfile as sf, numpy as np, librosa

src = r'C:\Users\Young\Desktop\Miscellaneous\Kageokuri.flac'
y, sr = sf.read(src, dtype='float32')
T0 = 0.900
# Check L vs R energy of the Bb5 (932.33 Hz) ostinato hits at s04 (t=1.30s) and its delay echo at s07 (t=1.60s)!
# Bandpass around Bb5 (932 Hz +/- 30Hz)
import scipy.signal
sos = scipy.signal.butter(4, [900, 965], btype='bandpass', fs=sr, output='sos')
seg = y[int(0.8*sr):int(7.5*sr)]
fL = scipy.signal.sosfilt(sos, seg[:, 0])
fR = scipy.signal.sosfilt(sos, seg[:, 1])

print("=== Bb5 (932Hz) L vs R level per 1/16 step in Bar 1-2 ===")
for step in range(32):
    t_rel = 0.1 + step * 0.100 # since seg starts at 0.8s, T0=0.9s is at 0.1s
    i0, i1 = int((t_rel+0.005)*sr), int((t_rel+0.085)*sr)
    eL = 20*np.log10(np.sqrt(np.mean(fL[i0:i1]**2)) + 1e-12)
    eR = 20*np.log10(np.sqrt(np.mean(fR[i0:i1]**2)) + 1e-12)
    if max(eL, eR) > -50:
        print(f"  Bar {step//16+1} s{step%16:02d} (t={0.9+step*0.1:4.1f}s): L={eL:6.1f} dB | R={eR:6.1f} dB | L-R={eL-eR:+5.1f} dB")

# Also check reverb decay at the very end of the track (230s..235s) to measure exact RT60!
tail = y[int(230.0*sr):]
print("\n=== Outro Reverb Tail Decay (230.0s .. 235.0s) ===")
for k in range(0, 50, 2):
    t = 230.0 + k*0.1
    i0, i1 = int(k*0.1*sr), int((k+2)*0.1*sr)
    rL = 20*np.log10(np.sqrt(np.mean(tail[i0:i1,0]**2)) + 1e-12)
    rR = 20*np.log10(np.sqrt(np.mean(tail[i0:i1,1]**2)) + 1e-12)
    print(f"  t={t:5.1f}s: L={rL:6.1f} dB | R={rR:6.1f} dB")
