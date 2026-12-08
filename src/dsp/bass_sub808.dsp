import("stdfaust.lib");

freq_hz = hslider("freq_hz", 58.27, 24.0, 260.0, 0.01) : si.smooth(ba.tau2pole(0.004));
gate = hslider("gate", 0.0, 0.0, 1.0, 0.001);
vel = hslider("vel", 0.9, 0.0, 1.0, 0.01) : si.smooth(ba.tau2pole(0.004));

env = (gate > 0.5) : en.adsr(0.003, 0.025, 0.96, 0.060);
// Matched to measured Drop1A Sub Bass Db2: ultra-clean sine + subtle H2(-29dB), H3(-35dB) warmth
f = max(24.0, min(280.0, freq_hz));
raw = (os.osc(f) + 0.095 * os.osc(2.0 * f) + 0.032 * os.osc(3.0 * f)) * 0.74 * env * vel;
sub = raw : *(1.24) : aa.tanh1 : fi.highpass(2, 26.0) : fi.lowpass(2, 260.0);
process = sub <: _, _;
