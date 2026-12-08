import("stdfaust.lib");

noise_amp  = hslider("noise_amp",  0.0, 0.0, 1.0, 0.001) : si.smooth(ba.tau2pole(0.008));
noise_freq = hslider("noise_freq", 1000.0, 120.0, 16000.0, 1.0) : si.smooth(ba.tau2pole(0.010));
pitch_amp  = hslider("pitch_amp",  0.0, 0.0, 1.0, 0.001) : si.smooth(ba.tau2pole(0.008));
pitch_hz   = hslider("pitch_hz",   740.0, 200.0, 5000.0, 1.0) : si.smooth(ba.tau2pole(0.006));
t_impact   = hslider("t_impact",   0.0, 0.0, 1.0, 0.001);

nL = no.multinoise(2) : _, !;
nR = no.multinoise(2) : !, _;

pdecay(tau, tr) = loop ~ _
with {
    c = exp(-1.0 / (max(0.0005, tau) * ma.SR));
    loop(y) = ba.if(tr > 0.5, 1.0, y * c);
};
perc(att, tau, tr) = pdecay(tau, tr) : si.smooth(ba.tau2pole(max(0.0002, att)));

// 1. Stereo resonant bandpass/highpass white-noise sweep (Pre-roll 0..0.9s, Build risers, Downlifters!)
fc = max(140.0, min(16000.0, noise_freq));
swL = (nL : fi.highpass(2, max(100.0, fc * 0.45)) : fi.resonlp(fc, 1.6, 1.0)) * noise_amp * 0.65;
swR = (nR : fi.highpass(2, max(100.0, fc * 0.45)) : fi.resonlp(fc, 1.6, 1.0)) * noise_amp * 0.65;

// 2. Diagonal 2-octave bright supersaw pitch riser (B16, B23-24, B39-40, B47-48, B63-64!)
fp = max(200.0, min(5500.0, pitch_hz));
prL = (os.sawtooth(fp) + os.sawtooth(fp * 0.992) + os.sawtooth(fp * 1.008) * 0.5 + os.sawtooth(min(18000.0, fp * 2.0)) * 0.6)
    * 0.14 * pitch_amp : fi.highpass(2, 400.0);
prR = (os.sawtooth(fp) + os.sawtooth(fp * 1.008) + os.sawtooth(fp * 0.992) * 0.5 + os.sawtooth(min(18000.0, fp * 2.006)) * 0.6)
    * 0.14 * pitch_amp : fi.highpass(2, 400.0);

// 3. Sub Impact Boom + Air Splash (Drop 1A, Drop 1B, Breakdown 2, Outro!)
im_tr = (t_impact > 0.03) & (t_impact' <= 0.03);
im_v  = ba.sAndH(im_tr, t_impact);
im_sub = os.hs_oscsin(34.0 + 75.0 * pdecay(0.28, im_tr), im_tr) * perc(0.002, 0.85, im_tr) * im_v * 0.72;
im_airL = (nL : fi.bandpass(2, 900.0, 11000.0)) * perc(0.003, 1.35, im_tr) * im_v * 0.42;
im_airR = (nR : fi.bandpass(2, 950.0, 11500.0)) * perc(0.003, 1.35, im_tr) * im_v * 0.42;

rawL = swL + prL + im_sub + im_airL;
rawR = swR + prR + im_sub + im_airR;

rev = re.zita_rev1_stereo(18.0, 360.0, 7200.0, 1.8, 2.2, 48000.0);
wet = 0.26;
process = (rawL, rawR) <: (*(1.0 - wet), *(1.0 - wet)), (rev : *(wet), *(wet)) :> _, _;
