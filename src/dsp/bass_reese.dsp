import("stdfaust.lib");

freq_hz = hslider("freq_hz", 46.25, 24.0, 260.0, 0.01) : si.smooth(ba.tau2pole(0.005));
gate = hslider("gate", 0.0, 0.0, 1.0, 0.001);
vel = hslider("vel", 0.9, 0.0, 1.0, 0.01) : si.smooth(ba.tau2pole(0.005));
cutoff = hslider("cutoff", 520.0, 120.0, 3500.0, 1.0) : si.smooth(ba.tau2pole(0.010));

env = (gate > 0.5) : en.adsr(0.005, 0.04, 0.96, 0.055);
f = max(24.0, min(280.0, freq_hz));

// Pure mono sine sub + rich 2nd/3rd harmonics for 90-220Hz weight
sub = (os.osc(f) * 0.88 + os.osc(2.0 * f) * 0.24 + os.osc(3.0 * f) * 0.18) : fi.lowpass(2, 240.0);

// Warm slightly-detuned stereo Reese mid layer (100Hz..cutoff)
mL = (os.sawtooth(f * 0.996) + os.sawtooth(f * 1.004) * 0.65 + os.sawtooth(2.0 * f * 0.997) * 0.55) * 0.26;
mR = (os.sawtooth(f * 1.004) + os.sawtooth(f * 0.996) * 0.65 + os.sawtooth(2.0 * f * 1.003) * 0.55) * 0.26;
midL = mL : fi.highpass(2, 95.0) : fi.lowpass(2, cutoff) : *(1.75) : aa.tanh1;
midR = mR : fi.highpass(2, 95.0) : fi.lowpass(2, cutoff) : *(1.75) : aa.tanh1;

outL = (sub + midL * 0.55) * 0.72 * env * vel : fi.highpass(2, 26.0);
outR = (sub + midR * 0.55) * 0.72 * env * vel : fi.highpass(2, 26.0);
process = outL, outR;
