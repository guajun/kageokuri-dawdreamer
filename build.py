"""Master build entrypoint: compiles Kageokuri DAWDreamer source into build/Kageokuri.flac."""
import sys
from src.engine import render_song

if __name__ == "__main__":
    stems_dir = "analysis/stems/build" if "--stems" in sys.argv else None
    render_song(out_flac="build/Kageokuri.flac", export_midi=True, export_stems_dir=stems_dir)
