import("stdfaust.lib");

freq = hslider("freq", 440, 20, 20000, 0.01);
gain = hslider("gain", 0.5, 0, 1, 0.01);
gate = button("gate");
bend = hslider("bend", 0.0, -24.0, 24.0, 0.01) : si.smooth(ba.tau2pole(0.004));
cutoff = hslider("cutoff", 15500.0, 150.0, 19000.0, 1.0) : si.smooth(ba.tau2pole(0.008));
detune = hslider("detune", 0.38, 0.0, 1.0, 0.01);
noise_amt = hslider("noise_amt", 0.08, 0.0, 0.3, 0.005);
rel_sec = hslider("rel_sec", 0.06, 0.01, 0.8, 0.01);

f_eff = max(25.0, min(18000.0, freq * (2.0 ^ (bend / 12.0))));

// 9 asymmetric detuned sawtooth voices (JP-8000 ratios, wide stereo spread)
d = detune * 0.032;
s0 = os.sawtooth(f_eff);
sL1 = os.sawtooth(f_eff * (1.0 - 0.19 * d));
sR1 = os.sawtooth(f_eff * (1.0 + 0.20 * d));
sL2 = os.sawtooth(f_eff * (1.0 - 0.48 * d));
sR2 = os.sawtooth(f_eff * (1.0 + 0.51 * d));
sL3 = os.sawtooth(f_eff * (1.0 - 0.82 * d));
sR3 = os.sawtooth(f_eff * (1.0 + 0.85 * d));
sL4 = os.sawtooth(f_eff * (1.0 - 1.15 * d));
sR4 = os.sawtooth(f_eff * (1.0 + 1.18 * d));

// Crisp stereo white-noise air layer (gated strictly by env so zero idle noise!)
nL = no.multinoise(2) : _, ! : fi.highpass(2, 5000.0) : *(noise_amt);
nR = no.multinoise(2) : !, _ : fi.highpass(2, 5000.0) : *(noise_amt);

env = en.adsr(0.003, 0.035, 0.90, rel_sec, gate) * (gain * 0.16);

left  = (s0 * 0.72 + sL1 * 0.85 + sR1 * 0.25 + sL2 * 0.85 + sR2 * 0.20 + sL3 * 0.80 + sL4 * 0.68 + nL) * env;
right = (s0 * 0.72 + sR1 * 0.85 + sL1 * 0.25 + sR2 * 0.85 + sL2 * 0.20 + sR3 * 0.80 + sR4 * 0.68 + nR) * env;

// Lower HP to 115Hz to keep warm 120-220Hz fullness while cutting sub mud
process = (left, right) : par(i, 2, fi.highpass(2, 115.0) : fi.lowpass(2, cutoff));

// Bright shimmering Future Bass EQ (tighten 250-550Hz mud, warm 140-200Hz punch, crisp 3-10kHz air!)
rev = re.zita_rev1_stereo(16.0, 300.0, 6500.0, 1.3, 1.6, 48000.0);
wet = 0.15;
eq = fi.peak_eq(3.2, 165.0, 95.0)
   : fi.peak_eq(-4.4, 380.0, 260.0)
   : fi.peak_eq(1.8, 1300.0, 800.0)
   : fi.peak_eq(3.6, 3200.0, 2200.0)
   : fi.high_shelf(5.2, 6000.0)
   : aa.tanh1;
effect = par(i, 2, eq) <: (*(1.0 - wet), *(1.0 - wet)), (rev : *(wet), *(wet)) :> _, _;
