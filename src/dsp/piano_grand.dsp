import("stdfaust.lib");

freq = hslider("freq", 440, 20, 20000, 0.01);
gain = hslider("gain", 0.5, 0, 1, 0.01);
gate = button("gate");
reverb_wet = hslider("reverb_wet", 0.34, 0, 1, 0.01);

// Keyboard tracking: 0 at Gb2 (MIDI 42), 1 at C6 (MIDI 84)
midi = 69.0 + 12.0 * log(max(20.0, freq) / 440.0) / log(2.0);
hi_t = max(0.0, min(1.0, (midi - 42.0) / 42.0));

// Real acoustic piano string inharmonicity B
B = 0.00012 + 0.00028 * hi_t;
part_f(k) = min(18500.0, freq * k * sqrt(1.0 + B * k * k));

// TRUE PERCUSSIVE PIANO DECAY (en.adsr with sustain=0.0 decays immediately after hammer strike!)
// Bass strings ring ~2.4s, treble strings decay ~0.55s; upper partials decay faster than fundamental!
tau1 = (2.5 - 1.85 * hi_t) * (0.78 + 0.35 * gain);
rel1 = 0.45 + 0.55 * (1.0 - hi_t);
penv(k) = en.adsr(0.0018 + 0.0012 * hi_t, max(0.035, tau1 / (k ^ 1.15)), 0.0, max(0.05, rel1 / (k ^ 0.7)), gate);

// Subtle hammer-strike transient brightness (first 28ms)
atk_env = en.adsr(0.0008, 0.032, 0.0, 0.025, gate);

// Natural bass weight (trimmed slightly to remove +2.5dB 30-90Hz IntroA excess)
bass_w = 1.0 + 0.20 * ((1.0 - hi_t) ^ 1.8);

// Tight acoustic grand tri-string unison + warm acoustic soundboard harmonics (with natural upper partials)
h1 = (os.osc(part_f(1)) + 0.48 * os.osc(part_f(1) * 1.00026) + 0.36 * os.osc(part_f(1) * 0.99976)) * 0.66 * bass_w * penv(1);
h2 = (os.osc(part_f(2)) + 0.40 * os.osc(part_f(2) * 0.99970)) * (0.64 * (1.0 - 0.62 * hi_t) + 0.16 * atk_env) * penv(2);
h3 = os.osc(part_f(3)) * (0.60 * (1.0 - 0.76 * hi_t) + 0.14 * atk_env) * penv(3);
h4 = os.osc(part_f(4)) * (0.62 * (1.0 - 0.82 * hi_t) + 0.12 * atk_env) * penv(4);
h5 = os.osc(part_f(5)) * (0.36 * (1.0 - 0.86 * hi_t) + 0.08 * atk_env) * penv(5);
h6 = os.osc(part_f(6)) * (0.38 * (1.0 - 0.90 * hi_t) + 0.06 * atk_env) * penv(6);
h7 = os.osc(part_f(7)) * (0.22 * (1.0 - 0.92 * hi_t)) * penv(7);
h8 = os.osc(part_f(8)) * (0.14 * (1.0 - 0.94 * hi_t)) * penv(8);

// Crisp wooden felt hammer thump + delicate acoustic air transient
hammer = (no.noise : fi.bandpass(2, 320.0, 5200.0)) * en.adsr(0.0005, 0.015, 0.0, 0.010, gate) * (0.15 * gain);

body = (h1 + h2 + h3 + h4 + h5 + h6 + h7 + h8 + hammer) * (0.43 * (gain ^ 1.25));

// Dynamic brightness: crisp acoustic hammer attack mellowing into warm resonant piano body
fc_tone = max(1300.0, min(9500.0, 2200.0 + 2400.0 * hi_t + 3400.0 * atk_env * gain));
toned = body : fi.highpass(2, 62.0)
      : fi.peak_eq(-3.5, 370.0, 220.0)
      : fi.peak_eq(2.2, 1350.0, 750.0)
      : fi.lowpass(2, fc_tone);

// Low notes mono-center, treble spread naturally left-to-right like stereo grand piano miking
pan = 0.5 + (hi_t - 0.42) * 0.38;
process = toned <: *(sqrt(max(0.15, 1.0 - pan))), *(sqrt(max(0.15, pan)));

// Exact 3/16th (300.0ms = 13230 samples at 44100Hz, 150 BPM) high-passed right-hand stereo delay
// (discovered via Kong High-Res Piano Transcription showing exact +3/+6/+9 step chord echoes!)
d_samp = 13230;
p_delay(l, r) = (l + 0.24 * (l1 * 0.85 + l2 * 0.55), r + 0.24 * (r1 * 0.85 + r2 * 0.55))
with {
    hi_in = 0.5 * (l + r) : fi.highpass(2, 260.0) : fi.lowpass(2, 3600.0);
    l1 = hi_in : de.delay(16384, d_samp);
    r1 = l1 : de.delay(16384, d_samp) : fi.lowpass(1, 2800.0) : *(0.52);
    l2 = r1 : de.delay(16384, d_samp) : fi.lowpass(1, 2400.0) : *(0.52);
    r2 = l2 : de.delay(16384, d_samp) : fi.lowpass(1, 2000.0) : *(0.52);
};

// Lush 3.1s warm concert hall reverb (studio FDN zita_rev1: clean exponential decay, zero hiss!)
rev = re.zita_rev1_stereo(18.0, 220.0, 2800.0, 2.6, 3.1, 48000.0);
effect = p_delay <: (*(1.0 - reverb_wet), *(1.0 - reverb_wet)), (rev : *(reverb_wet), *(reverb_wet)) :> _, _;
