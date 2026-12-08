import dawdreamer as daw, glob, os, numpy as np

SR = 44100
eng = daw.RenderEngine(SR, 512)
eng.set_bpm(150.0)

poly_dsps = {"piano_grand", "piano_ostinato", "supersaw_chords", "pluck_gate_synth"}
fx_dsps   = {"bus_sidechain", "master_chain"}

for path in sorted(glob.glob("src/dsp/*.dsp")):
    name = os.path.splitext(os.path.basename(path))[0]
    p = eng.make_faust_processor(name)
    p.set_dsp(os.path.abspath(path))
    if name in poly_dsps:
        p.num_voices = 8
        p.group_voices = True
    ok = p.compile()
    params = [d["name"] for d in p.get_parameters_description()]
    print(f"[{'OK' if ok else 'FAIL'}] {name:18s} | in={p.get_num_input_channels()} out={p.get_num_output_channels()} | params={params}")
