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

// Natural bass weight (calibrated after removing master 115Hz notch!)
bass_w = 1.0 + 0.35 * ((1.0 - hi_t) ^ 1.8);

// Tight acoustic grand tri-string unison + warm acoustic soundboard harmonics
h1 = (os.osc(part_f(1)) + 0.48 * os.osc(part_f(1) * 1.00026) + 0.36 * os.osc(part_f(1) * 0.99976)) * 0.66 * bass_w * penv(1);
h2 = (os.osc(part_f(2)) + 0.40 * os.osc(part_f(2) * 0.99970)) * (0.66 * (1.0 - 0.65 * hi_t) + 0.16 * atk_env) * penv(2);
h3 = os.osc(part_f(3)) * (0.62 * (1.0 - 0.80 * hi_t) + 0.14 * atk_env) * penv(3);
h4 = os.osc(part_f(4)) * (0.66 * (1.0 - 0.86 * hi_t) + 0.12 * atk_env) * penv(4);
h5 = os.osc(part_f(5)) * (0.36 * (1.0 - 0.90 * hi_t) + 0.08 * atk_env) * penv(5);
h6 = os.osc(part_f(6)) * (0.40 * (1.0 - 0.93 * hi_t) + 0.06 * atk_env) * penv(6);
h7 = os.osc(part_f(7)) * (0.22 * (1.0 - 0.95 * hi_t)) * penv(7);
h8 = os.osc(part_f(8)) * (0.14 * (1.0 - 0.96 * hi_t)) * penv(8);

// Crisp wooden felt hammer thump (purely percussive adsr sustain=0 -> zero idle noise!)
hammer = (no.noise : fi.bandpass(2, 320.0, 2800.0)) * en.adsr(0.0005, 0.014, 0.0, 0.010, gate) * (0.16 * gain);

body = (h1 + h2 + h3 + h4 + h5 + h6 + h7 + h8 + hammer) * (0.44 * (gain ^ 1.25));

// Dynamic brightness: crisp acoustic hammer attack mellowing into warm resonant piano body
// Scoop boxy 280-520Hz by -3.5dB (matching IntroA/OutroB spectral curve!) + crisp acoustic presence at 1.4kHz
fc_tone = max(1100.0, min(8500.0, 2000.0 + 1900.0 * hi_t + 3000.0 * atk_env * gain));
toned = body : fi.highpass(1, 55.0)
      : fi.peak_eq(-3.5, 370.0, 220.0)
      : fi.peak_eq(2.2, 1350.0, 750.0)
      : fi.lowpass(2, fc_tone);

// Low notes dead mono-center, treble slightly spread left-to-right like real grand piano miking
pan = 0.5 + (hi_t - 0.42) * 0.34;
process = toned <: *(sqrt(max(0.15, 1.0 - pan))), *(sqrt(max(0.15, pan)));

// Lush 3.1s warm concert hall reverb (studio FDN zita_rev1: clean exponential decay, zero hiss!)
rev = re.zita_rev1_stereo(18.0, 220.0, 2600.0, 2.6, 3.1, 48000.0);
effect = _, _ <: (*(1.0 - reverb_wet), *(1.0 - reverb_wet)), (rev : *(reverb_wet), *(reverb_wet)) :> _, _;
