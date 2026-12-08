import dawdreamer as daw, numpy as np

SR = 44100
eng = daw.RenderEngine(SR, 512)
eng.set_bpm(150.0)

# 1. Test polyphonic Faust with global pitch_bend & cutoff automation
poly = eng.make_faust_processor("poly")
poly.set_dsp_string("""
import("stdfaust.lib");
freq = hslider("freq", 440, 20, 20000, 0.01);
gain = hslider("gain", 0.5, 0, 1, 0.01);
gate = button("gate");
bend = hslider("bend", 0, -24, 24, 0.01);
cutoff = hslider("cutoff", 4000, 80, 18000, 1) : si.smoo;
f_eff = freq * (2.0 ^ (bend / 12.0));
voice = os.sawtooth(f_eff) * en.adsr(0.005, 0.05, 0.8, 0.1, gate) * gain;
process = voice : fi.lowpass(2, cutoff) <: _, _;
""")
poly.num_voices = 8
poly.group_voices = True
poly.compile()
print("Poly params:", [(p["index"], p["name"]) for p in poly.get_parameters_description()])

# 2. Test effect Faust processor (2-in, 2-out) with sample-level automation
fx = eng.make_faust_processor("sidechain")
fx.set_dsp_string("""
import("stdfaust.lib");
sc = hslider("sc", 1.0, 0.0, 2.0, 0.001) : si.smooth(ba.tau2pole(0.003));
process = *(sc), *(sc);
""")
fx.compile()
print("FX params:", [(p["index"], p["name"]) for p in fx.get_parameters_description()])

# Test automation length with ppqn=-1 (audio-rate) vs ppqn=96 (beat-rate)
dur_s = 1.6 # 1 bar = 4 beats at 150 BPM
ppqn = 96
n_auto = int(round(4.0 * ppqn)) # 4 beats * 96 ppqn
bend_arr = np.linspace(0.0, -12.0, n_auto, dtype=np.float32)
sc_arr = np.linspace(0.05, 1.0, n_auto, dtype=np.float32)

poly.add_midi_note(66, 100, 0.0, 1.5, beats=False)
poly.set_automation("/Polyphonic/Voices/dawdreamer/bend", bend_arr, ppqn=ppqn)
fx.set_automation("/dawdreamer/sc", sc_arr, ppqn=ppqn)

# Test bus mixing with make_add_processor
mix = eng.make_add_processor("mix", [1.0])
eng.load_graph([
    (poly, []),
    (fx, ["poly"]),
    (mix, ["sidechain"]),
])
eng.render(dur_s)
audio = eng.get_audio()
print("Graph rendered OK! Shape:", audio.shape, "Peak:", np.max(np.abs(audio)))
# Check that automation actually affected amplitude (first 0.1s quieter than last 0.1s)
rms_start = np.sqrt(np.mean(audio[:, :4410]**2))
rms_end   = np.sqrt(np.mean(audio[:, -8820:-4410]**2))
print(f"SC automation check: start RMS={rms_start:.4f}, end RMS={rms_end:.4f}")
