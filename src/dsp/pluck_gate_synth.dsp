import("stdfaust.lib");

freq = hslider("freq", 440, 20, 20000, 0.01);
gain = hslider("gain", 0.5, 0, 1, 0.01);
gate = button("gate");
cutoff = hslider("cutoff", 2800.0, 300.0, 18000.0, 1.0) : si.smooth(ba.tau2pole(0.008));

f_eff = max(30.0, min(18000.0, freq));
// Tight snappy 5-voice detuned saw+pulse pluck with bright 1/16th sparkle
sL = os.sawtooth(f_eff) * 0.72 + os.sawtooth(f_eff * 0.993) * 0.82 + os.sawtooth(f_eff * 1.007) * 0.35 + os.pulsetrain(f_eff, 0.32) * 0.42;
sR = os.sawtooth(f_eff) * 0.72 + os.sawtooth(f_eff * 1.007) * 0.82 + os.sawtooth(f_eff * 0.993) * 0.35 + os.pulsetrain(f_eff, 0.32) * 0.42;

aenv = en.adsr(0.0015, 0.055, 0.12, 0.045, gate) * (gain * 0.24);
fenv = en.adsr(0.0010, 0.065, 0.0,  0.040, gate);
fc = max(300.0, min(18500.0, cutoff * (0.48 + 1.55 * fenv)));

process = (sL * aenv, sR * aenv) : par(i, 2, fi.highpass(2, 130.0) : fi.resonlp(fc, 1.45, 1.0) : fi.high_shelf(4.5, 3500.0));

rev = re.zita_rev1_stereo(18.0, 320.0, 6200.0, 1.4, 1.7, 48000.0);
wet = 0.20;
effect = _, _ <: (*(1.0 - wet), *(1.0 - wet)), (rev : *(wet), *(wet)) :> _, _;
