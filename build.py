"""Master build entrypoint: compiles Kageokuri DAWDreamer source into build/Kageokuri.flac."""
from src.engine import render_song

if __name__ == "__main__":
    render_song(out_flac="build/Kageokuri.flac", export_midi=True)
