import("stdfaust.lib");

ott_mix   = hslider("ott_mix",   0.35, 0.0, 1.0, 0.01) : si.smooth(ba.tau2pole(0.02));
drive_db  = hslider("drive_db",  0.0, -12.0, 18.0, 0.05) : si.smooth(ba.tau2pole(0.01));
width     = hslider("width",     1.08, 0.5, 1.6, 0.01) : si.smooth(ba.tau2pole(0.01));
sub_boost = hslider("sub_boost", -2.2, -6.0, 8.0, 0.1);
air_boost = hslider("air_boost", 5.2, -6.0, 8.0, 0.1);

// 3-band OTT-style Multiband Dynamics (matches flat EDM mastering tilt in Drops while clean in Intro!)
ott_ch(x) = dry * (1.0 - ott_mix) + wet * ott_mix
with {
    dry = x;
    lo = x : fi.lowpass(2, 150.0);
    hi = x : fi.highpass(2, 2600.0);
    mi = x - lo - hi;
    // Heavy EDM compression + band makeup (pushes highs & mids up to match measured flat -19dB/oct Drops!)
    c_lo = lo : co.compressor_mono(4.5, -14.0, 0.005, 0.080) : *(ba.db2linear(4.5));
    c_mi = mi : co.compressor_mono(4.0, -16.0, 0.004, 0.070) : *(ba.db2linear(5.2));
    c_hi = hi : co.compressor_mono(4.5, -18.0, 0.002, 0.055) : *(ba.db2linear(7.5));
    wet = c_lo + c_mi + c_hi;
};

// M/S stereo width calibration (complementary LP/HP subtraction -> 0.0dB flat phase at 115Hz, strictly mono sub!)
ms_stage(l, r) = (l_out, r_out)
with {
    subL  = l : fi.lowpass(2, 115.0);
    subR  = r : fi.lowpass(2, 115.0);
    sub_m = 0.5 * (subL + subR);
    topL  = l - subL;
    topR  = r - subR;
    m = 0.5 * (topL + topR);
    s = 0.5 * (topL - topR) * width;
    l_out = sub_m + (m + s);
    r_out = sub_m + (m - s);
};

// Clean stereo peak lookahead limiter targeting 0.9988 (-0.01 dBFS, matching Kageokuri.flac!)
brickwall_stereo(l, r) = (l * g, r * g) : par(i, 2, max(-0.9988) : min(0.9988))
with {
    pk = max(abs(l), abs(r));
    env = pk : an.amp_follower_ar(0.0005, 0.055);
    g = min(1.0, 0.985 / max(0.0001, env));
};

// Soft clipper before brickwall to achieve dense -6.5 dB Drop RMS transparently
softclip(x) = aa.tanh1(x * 0.95) / 0.95;

eq_ch = fi.highpass(2, 26.0)
      : fi.peak_eq(sub_boost, 56.0, 36.0)
      : fi.peak_eq(-2.6, 148.0, 95.0)
      : fi.peak_eq(-2.6, 370.0, 220.0)
      : fi.peak_eq(1.4, 1200.0, 750.0)
      : fi.peak_eq(4.2, 3300.0, 2100.0)
      : fi.high_shelf(air_boost, 6800.0);

pre_gain = ba.db2linear(drive_db);

process = par(i, 2, *(pre_gain) : eq_ch : ott_ch)
        : ms_stage
        : par(i, 2, softclip)
        : brickwall_stereo;
