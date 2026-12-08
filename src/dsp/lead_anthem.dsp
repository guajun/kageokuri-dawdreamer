import("stdfaust.lib");

freq_hz = hslider("freq_hz", 466.16, 80.0, 4500.0, 0.01) : si.smooth(ba.tau2pole(0.005));
gate = hslider("gate", 0.0, 0.0, 1.0, 0.001);
vel = hslider("vel", 0.85, 0.0, 1.0, 0.01) : si.smooth(ba.tau2pole(0.005));
cutoff = hslider("cutoff", 18000.0, 500.0, 19000.0, 1.0) : si.smooth(ba.tau2pole(0.010));

vib = 2.0 ^ ((os.osc(5.5) * 0.13) / 12.0);
// Shift soaring anthem core cleanly up to f1 = f0*2 (Bb4->Bb5) + shimmering octave layer f2 = f0*4 (with warm f0 body!)
// Matches original Drop 1B where soaring bright lead floats clearly ABOVE the supersaw chords!
f0 = max(80.0, min(3500.0, freq_hz * vib));
f1 = min(14000.0, f0 * 2.0);
f2 = min(18000.0, f0 * 4.0);

saw5L(f) = os.sawtooth(f)*0.75 + os.sawtooth(f*0.994)*0.70 + os.sawtooth(f*1.006)*0.40 + os.sawtooth(f*0.988)*0.55 + os.sawtooth(f*1.013)*0.25;
saw5R(f) = os.sawtooth(f)*0.75 + os.sawtooth(f*1.006)*0.70 + os.sawtooth(f*0.994)*0.40 + os.sawtooth(f*1.012)*0.55 + os.sawtooth(f*0.987)*0.25;

env = (gate > 0.5) : en.adsr(0.005, 0.04, 0.94, 0.075);
sigL = (saw5L(f0) * 0.34 + saw5L(f1) * 0.82 + os.pulsetrain(f1, 0.35) * 0.30 + os.osc(f2) * 0.18) * 0.24 * env * vel;
sigR = (saw5R(f0) * 0.34 + saw5R(f1) * 0.82 + os.pulsetrain(f1, 0.35) * 0.30 + os.osc(f2) * 0.18) * 0.24 * env * vel;

eq = fi.highpass(2, 340.0) : fi.peak_eq(4.5, 3200.0, 1800.0) : fi.high_shelf(5.0, 6200.0) : fi.lowpass(2, cutoff) : aa.tanh1;
outL = sigL : eq;
outR = sigR : eq;

rev = re.zita_rev1_stereo(20.0, 380.0, 7500.0, 1.8, 2.2, 48000.0);
wet = 0.24;
process = (outL, outR) <: (*(1.0 - wet), *(1.0 - wet)), (rev : *(wet), *(wet)) :> _, _;
