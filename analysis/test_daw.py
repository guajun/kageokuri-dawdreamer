import dawdreamer as daw
import numpy as np

eng = daw.RenderEngine(44100, 512)
eng.set_bpm(150.0)
f = eng.make_faust_processor("synth")
dsp = """
import("stdfaust.lib");
freq = hslider("freq", 440, 20, 20000, 0.01);
gain = hslider("gain", 0.5, 0, 1, 0.01);
gate = button("gate");
cutoff = hslider("cutoff", 4000, 80, 18000, 1) : si.smoo;
voice = os.sawtooth(freq) * en.adsr(0.005, 0.1, 0.7, 0.2, gate) * gain;
process = voice : fi.lowpass(2, cutoff) <: _, _;
"""
f.set_dsp_string(dsp)
f.num_voices = 8
f.group_voices = True
f.compile()
print("Params:", [(p["index"], p["name"], p["min"], p["max"]) for p in f.get_parameters_description()])
f.add_midi_note(60, 100, 0.0, 0.5)
f.add_midi_note(64, 100, 0.0, 0.5)
f.add_midi_note(67, 100, 0.0, 0.5)
# Test automation on global parameter (cutoff)
# Check how automation works with polyphony
eng.load_graph([(f, [])])
eng.render(1.0)
audio = eng.get_audio()
print("Rendered audio shape:", audio.shape, "peak:", np.max(np.abs(audio)))
print("All Faust attrs:", [m for m in dir(f) if not m.startswith("_")])
