import("stdfaust.lib");

// Trigger + velocity lanes (0 = off, >0.03 = rising-edge trigger with amplitude = value)
t_kick   = hslider("t_kick",   0, 0, 1, 0.001);
t_snare  = hslider("t_snare",  0, 0, 1, 0.001);
t_clap   = hslider("t_clap",   0, 0, 1, 0.001);
t_bsnare = hslider("t_bsnare", 0, 0, 1, 0.001);
bs_pitch = hslider("bs_pitch", 200.0, 140.0, 950.0, 1.0) : si.smooth(ba.tau2pole(0.004));
t_ch     = hslider("t_ch",     0, 0, 1, 0.001);
t_oh     = hslider("t_oh",     0, 0, 1, 0.001);
t_crash  = hslider("t_crash",  0, 0, 1, 0.001);
t_ride   = hslider("t_ride",   0, 0, 1, 0.001);
t_perc   = hslider("t_perc",   0, 0, 1, 0.001);
t_tom    = hslider("t_tom",    0, 0, 1, 0.001);
tom_pitch = hslider("tom_pitch", 140.0, 75.0, 420.0, 1.0) : si.smooth(ba.tau2pole(0.004));

// Sample-accurate rising-edge trigger, latched velocity, and FULL-PEAK percussive decay envelope!
edge(x) = (x > 0.03) & (x' <= 0.03);
vlat(x) = ba.sAndH(edge(x), x);

pdecay(tau, tr) = loop ~ _
with {
    c = exp(-1.0 / (max(0.0005, tau) * ma.SR));
    loop(y) = ba.if(tr > 0.5, 1.0, y * c);
};
perc(att, tau, tr) = pdecay(tau, tr) : si.smooth(ba.tau2pole(max(0.00015, att)));
gate_ms(ms, tr) = ba.countdown(int(ms * ma.SR / 1000.0), tr) > 0;

// Independent stereo white noises
nL = no.multinoise(2) : _, !;
nR = no.multinoise(2) : !, _;
nM = 0.5 * (nL + nR);

// --- 1. FUTURE BASS PUNCHY KICK (EXACT measured B49-56 physics: fast drop -> HUGE 15..98ms sub body -> clean cutoff before +150ms!) ---
k_tr = edge(t_kick);
k_v  = vlat(t_kick);
k_penv1 = pdecay(0.008, k_tr);
k_penv2 = pdecay(0.024, k_tr);
k_freq  = 52.0 + 125.0 * k_penv2 + 220.0 * k_penv1;
// Finite 98ms gate + 30ms release: peaks +25..95ms (-4.6dB!), drops to -11dB at +125ms, -240dB at +150ms!
k_aenv  = gate_ms(98.0, k_tr) : en.adsr(0.015, 0.020, 0.92, 0.030);
k_body  = os.hs_oscsin(k_freq, k_tr) * k_aenv * 1.48;
// Crisp top click (2-15kHz) + heavy 110-200Hz punch knock (restores crisp Drop1B Onset & 90-220Hz punch!)
k_click = (nM : fi.bandpass(2, 2200.0, 15500.0)) * perc(0.0002, 0.009, k_tr) * 0.80
        + os.hs_oscsin(125.0 + 185.0 * pdecay(0.020, k_tr), k_tr) * perc(0.001, 0.048, k_tr) * 1.15;
kick_m  = (k_body + k_click) * k_v * 1.54 : aa.tanh1 : fi.highpass(1, 28.0);

// --- 2. FUTURE BASS LAYERED SNARE + WIDE STEREO CLAP BLOOM (Fitted to measured Drop 1A snare!) ---
s_tr = edge(t_snare);
s_v  = vlat(t_snare);
s_p1 = 175.0 + 150.0 * pdecay(0.022, s_tr);
s_p2 = 355.0 + 115.0 * pdecay(0.015, s_tr);
s_body = (os.hs_oscsin(s_p1, s_tr) * 1.65 + os.hs_oscsin(s_p2, s_tr) * 0.72) * perc(0.0004, 0.078, s_tr);
s_snap = (nM : fi.bandpass(2, 1100.0, 14500.0)) * perc(0.0003, 0.036, s_tr) * 1.02;
// Wide stereo bloom (micro-flammed clap + stereo tail peaking ~45ms, Side > Mid at 70ms!)
s_tr_d1 = s_tr : de.delay(2048, 520);  // +11.8ms
s_tr_d2 = s_tr : de.delay(2048, 1080); // +24.5ms
s_bloomL = (nL : fi.bandpass(2, 1300.0, 15000.0)) * (perc(0.002, 0.095, s_tr_d1) * 0.65 + perc(0.014, 0.135, s_tr_d2) * 0.90);
s_bloomR = (nR : fi.bandpass(2, 1350.0, 15500.0)) * (perc(0.002, 0.098, s_tr_d1) * 0.65 + perc(0.012, 0.140, s_tr_d2) * 0.90);
snareL = ((s_body + s_snap) * 1.05 + s_bloomL * 0.98) * s_v * 1.38 : aa.tanh1;
snareR = ((s_body + s_snap) * 1.05 + s_bloomR * 0.98) * s_v * 1.38 : aa.tanh1;

// --- 3. CRISP STEREO CLAP (Build-up & syncopated accents) ---
c_tr = edge(t_clap);
c_v  = vlat(t_clap);
c_burst = perc(0.0003, 0.011, c_tr)
        + perc(0.0003, 0.011, c_tr : de.delay(1024, 440)) * 0.85
        + perc(0.0003, 0.013, c_tr : de.delay(2048, 880)) * 0.75
        + perc(0.002,  0.115, c_tr : de.delay(2048, 1100)) * 0.70;
clapL = (nL : fi.bandpass(2, 950.0, 9500.0)) * c_burst * c_v * 0.75;
clapR = (nR : fi.bandpass(2, 1000.0, 9800.0)) * c_burst * c_v * 0.75;

// --- 4. PUNCHY EDM BUILD SNARE (Fitted to measured B45-B47: huge 215->178Hz body + crisp 0..8ms snap; high-passes cleanly at B48!) ---
bs_tr = edge(t_bsnare);
bs_v  = vlat(t_bsnare);
bs_f  = max(140.0, min(1150.0, bs_pitch));
// Exact measured pitch drop (~215Hz -> 178Hz when bs_f=183Hz) + finite 72ms punch body peaking +35..50ms, clean cut by +100ms!
bs_f_inst = bs_f * (0.97 + 0.24 * pdecay(0.022, bs_tr));
bs_benv   = gate_ms(66.0, bs_tr) : en.adsr(0.012, 0.018, 0.94, 0.024);
// Attenuate tonal body smoothly when bs_pitch sweeps up into B48's high-passed >700Hz roll!
bs_body_w = max(0.18, min(1.0, (680.0 - bs_f) / 420.0));
bs_body   = os.hs_oscsin(bs_f_inst, bs_tr) * bs_benv * 1.25 * bs_body_w;
// Crisp 0..10ms snare transient snap + stereo wire tail
bs_snap   = (nM : fi.bandpass(2, 1300.0, 13500.0)) * perc(0.0002, 0.014, bs_tr) * 0.92;
bs_noiL   = (nL : fi.bandpass(2, max(1100.0, bs_f * 2.2), 14000.0)) * perc(0.0005, 0.068, bs_tr) * 0.72;
bs_noiR   = (nR : fi.bandpass(2, max(1150.0, bs_f * 2.2), 14200.0)) * perc(0.0005, 0.068, bs_tr) * 0.72;
bsnareL   = (bs_body + bs_snap * 0.85 + bs_noiL) * bs_v * 1.18 : aa.tanh1;
bsnareR   = (bs_body + bs_snap * 0.85 + bs_noiR) * bs_v * 1.18 : aa.tanh1;

// --- 5. METALLIC HI-HATS (808/909 6-osc inharmonic bank + stereo air noise) ---
metal = (os.square(312.0) + os.square(458.0) + os.square(637.0) + os.square(845.0) + os.square(1131.0) + os.square(1517.0)) * 0.16
      : fi.highpass(3, 6200.0);

ch_tr = edge(t_ch); ch_v = vlat(t_ch);
ch_env = perc(0.00025, 0.028, ch_tr);
chL = ((nL : fi.highpass(2, 7400.0)) * 0.88 + metal * 0.36) * ch_env * ch_v * 0.48;
chR = ((nR : fi.highpass(2, 7700.0)) * 0.88 + metal * 0.36) * ch_env * ch_v * 0.46;

oh_tr = edge(t_oh); oh_v = vlat(t_oh);
oh_env = perc(0.0005, 0.145, oh_tr);
ohL = ((nL : fi.highpass(2, 6800.0)) * 0.85 + metal * 0.42) * oh_env * oh_v * 0.44;
ohR = ((nR : fi.highpass(2, 7100.0)) * 0.85 + metal * 0.42) * oh_env * oh_v * 0.46;

// --- 6. CRASH & RIDE CYMBALS ---
cr_tr = edge(t_crash); cr_v = vlat(t_crash);
cr_env = perc(0.002, 1.85, cr_tr);
crL = ((nL : fi.bandpass(2, 3000.0, 16000.0)) * 0.85 + metal * 0.45) * cr_env * cr_v * 0.58;
crR = ((nR : fi.bandpass(2, 3200.0, 16200.0)) * 0.85 + metal * 0.45) * cr_env * cr_v * 0.58;

rd_tr = edge(t_ride); rd_v = vlat(t_ride);
rd_env = perc(0.0008, 0.30, rd_tr);
rd_bell = os.osc(2850.0) * 0.3 + os.osc(4420.0) * 0.25 + metal * 0.45;
rdL = ((nL : fi.bandpass(2, 5200.0, 15000.0)) * 0.55 + rd_bell * 0.55) * rd_env * rd_v * 0.42;
rdR = ((nR : fi.bandpass(2, 5500.0, 15200.0)) * 0.55 + rd_bell * 0.55) * rd_env * rd_v * 0.44;

// --- 7. FUTURE BASS RIM/PERC & FILL TOM ---
p_tr = edge(t_perc); p_v = vlat(t_perc);
perc_m = (os.hs_oscsin(820.0 + 380.0 * pdecay(0.008, p_tr), p_tr) * 0.65
       + (nM : fi.bandpass(2, 1800.0, 6200.0)) * 0.45) * perc(0.0003, 0.028, p_tr) * p_v * 0.65;

tm_tr = edge(t_tom); tm_v = vlat(t_tom);
tm_f  = max(75.0, min(420.0, tom_pitch));
tom_m = (os.hs_oscsin(tm_f * (0.85 + 0.65 * pdecay(0.032, tm_tr)), tm_tr) * 0.92
       + (nM : fi.bandpass(2, 900.0, 4800.0)) * perc(0.0003, 0.012, tm_tr) * 0.35)
       * perc(0.0006, 0.145, tm_tr) * tm_v * 0.96;

// Stereo Drum Bus Sum + tight room ambience on non-kick drums
nonkickL = snareL + clapL + bsnareL + chL + ohL + crL + rdL + perc_m * 0.82 + tom_m * 0.72;
nonkickR = snareR + clapR + bsnareR + chR + ohR + crR + rdR + perc_m * 0.62 + tom_m * 0.88;

drev = re.zita_rev1_stereo(12.0, 320.0, 6200.0, 0.85, 1.0, 48000.0);
dwet = 0.13;
add_kick(l, r) = (kick_m + l, kick_m + r);

process = (nonkickL, nonkickR)
        <: (*(1.0 - dwet), *(1.0 - dwet)), (drev : *(dwet), *(dwet))
        :> add_kick
        : par(i, 2, *(1.02) : aa.tanh1);
