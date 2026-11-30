"""Regenerate every figure, the audio demo and the design table (about 1.5 minutes)."""
import os
import runpy
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = ["block_diagram.py", "design_calcs.py", "sim_waveforms.py", "sim_envelope_detector.py",
           "sim_noise.py", "sim_audio.py"]

if __name__ == "__main__":
    os.chdir(HERE)
    for name in SCRIPTS:
        t0 = time.time()
        print(f"\n===== {name} =====")
        runpy.run_path(os.path.join(HERE, name), run_name="__main__")
        print(f"({time.time() - t0:.1f} s)")
