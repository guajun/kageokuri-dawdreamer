import("stdfaust.lib");

freq_hz = hslider("freq_hz", 698.46, 80.0, 4500.0, 0.01) : si.smooth(ba.tau2pole(0.0035));
gate = hslider("gate", 0.0, 0.0, 1.0, 0.001);
vel = hslider("vel", 0.8, 0.0, 1.0, 0.01) : si.smooth(ba.tau2pole(0.004));
cutoff = hslider("cutoff", 16500.0, 400.0, 19000.0, 1.0) : si.smooth(ba.tau2pole(0.010));
vib_amt = hslider("vib_amt", 0.10, 0.0, 1.0, 0.01);

// Crisp kawaii vibrato (5.8 Hz)
vib = 2.0 ^ ((os.osc(5.8) * 0.14 * vib_amt) / 12.0);
f0 = max(80.0, min(5000.0, freq_hz * vib));
f2 = min(18000.0, f0 * 2.0);

// Cleaner, glassy bright kawaii vocal-chop bell-synth tone:
// Pure triangle+sine core at f0 + bright supersaw+pulse shimmer at 2*f0 (H2 +12dB!) + airy vocal formants!
osc_base = os.triangle(f0) * 0.36 + os.sawtooth(f0) * 0.22 + os.pulsetrain(f0, 0.24) * 0.32;
osc_octL = os.sawtooth(f2 * 0.9968) * 0.76 + os.sawtooth(f2 * 1.0032) * 0.50 + os.osc(f2) * 0.52;
osc_octR = os.sawtooth(f2 * 1.0035) * 0.76 + os.sawtooth(f2 * 0.9965) * 0.50 + os.osc(f2) * 0.52;

// Crisp vocal-chop formant EQ: clean cut below 550Hz, dip muddy 950Hz, bright 2.3kHz & 4.6kHz presence!
formant_shape = fi.highpass(2, 540.0)
              : fi.peak_eq(-2.5, 950.0, 450.0)
              : fi.peak_eq(6.5, 2300.0, 1000.0)
              : fi.peak_eq(6.8, 4600.0, 1900.0)
              : fi.high_shelf(4.5, 7800.0)
              : fi.lowpass(2, cutoff);

// Snappy vocal-chop envelope (fast attack, slight percussive bite, tight release)
env = (gate > 0.5) : en.adsr(0.003, 0.055, 0.78, 0.042);
rawL = (osc_base + osc_octL) * 0.28 * env * vel : formant_shape : *(1.25) : aa.tanh1;
rawR = (osc_base + osc_octR) * 0.28 * env * vel : formant_shape : *(1.25) : aa.tanh1;

// Crisp 3/16th stereo echo + clean Zita-Rev1 air
d_samp = 13230;
delL = rawL : de.delay(16384, d_samp) : fi.bandpass(2, 850.0, 7500.0) : *(0.20);
delR = rawR : de.delay(16384, d_samp * 2 / 3) : fi.bandpass(2, 850.0, 7500.0) : *(0.18);

dryL = rawL + delL;
dryR = rawR + delR;
rev = re.zita_rev1_stereo(18.0, 400.0, 7000.0, 1.5, 1.9, 48000.0);
wet = 0.22;
process = (dryL, dryR) <: (*(1.0 - wet), *(1.0 - wet)), (rev : *(wet), *(wet)) :> _, _;
