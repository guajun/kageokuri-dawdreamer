import("stdfaust.lib");

freq = hslider("freq", 932.33, 100, 20000, 0.01);
gain = hslider("gain", 0.5, 0, 1, 0.01);
gate = button("gate");
delay_wet = hslider("delay_wet", 0.46, 0, 1, 0.01);
reverb_wet = hslider("reverb_wet", 0.36, 0, 1, 0.01);

// TRUE PERCUSSIVE BELL-FELT HIGH PIANO (en.adsr sustain=0 -> crisp attack + exact 180ms decay!)
env1 = en.adsr(0.0015, 0.24, 0.0, 0.26, gate);
env2 = en.adsr(0.0010, 0.09, 0.0, 0.10, gate);
env3 = en.adsr(0.0008, 0.04, 0.0, 0.05, gate);
env_h = en.adsr(0.0006, 0.012, 0.0, 0.010, gate);

// Ostinato (F5-Bb5, <1020Hz) warm bell-felt; Outro B sparkle (>1020Hz) slightly gentler & airy into 5-14kHz!
is_spark = max(0.0, min(1.0, (freq - 1020.0) / 180.0));
sig = (os.osc(freq) * 0.96 + os.osc(freq * 1.0003) * 0.24) * env1
    + os.osc(min(18500.0, freq * 2.0012)) * (0.16 + 0.08 * is_spark) * env2
    + os.osc(min(18500.0, freq * 3.0040)) * (0.065 + 0.06 * is_spark) * env3
    + os.osc(min(18500.0, freq * 4.0090)) * (0.055 * is_spark) * env3
    + (no.noise : fi.bandpass(2, 1200.0, 9500.0)) * env_h * (0.075 + 0.05 * is_spark);

fc_ost = 5600.0 + 7500.0 * is_spark;
lvl_ost = 0.76 * (1.0 - 0.22 * is_spark);
voice = sig * (lvl_ost * (gain ^ 1.15)) : fi.highpass(1, 320.0) : fi.lowpass(2, fc_ost);
panL = 0.74 * (1.0 - is_spark) + 0.44 * is_spark;
panR = 0.66 * (1.0 - is_spark) + 0.88 * is_spark;
process = voice <: *(panL), *(panR);

// Exact 3/16th (300.0ms = 13230 samples at 44100Hz, 150 BPM) Stereo Ping-Pong Delay!
d_samp = 13230;
fb = 0.45;
pingpong(l, r) = (l_out, r_out)
with {
    mono_in = 0.5 * (l + r) : fi.lowpass(2, 2900.0) : fi.highpass(1, 320.0);
    l_del  = mono_in : de.delay(16384, d_samp);
    r_del  = l_del   : de.delay(16384, d_samp) : fi.lowpass(1, 2500.0) : *(fb);
    l_del2 = r_del   : de.delay(16384, d_samp) : fi.lowpass(1, 2200.0) : *(fb);
    r_del2 = l_del2  : de.delay(16384, d_samp) : fi.lowpass(1, 1900.0) : *(fb);
    l_out = l + delay_wet * (l_del * 0.90 + l_del2 * 0.72);
    r_out = r + delay_wet * (r_del * 0.84 + r_del2 * 0.65);
};

rev = re.zita_rev1_stereo(20.0, 260.0, 3000.0, 2.5, 3.0, 48000.0);
effect = pingpong <: (*(1.0 - reverb_wet), *(1.0 - reverb_wet)), (rev : *(reverb_wet), *(reverb_wet)) :> _, _;
