# CIE 337 – AM Transmitter and Receiver

Design, simulation and hardware implementation of an amplitude modulation (AM) communication system with noise analysis.

**Current status:** see [PROGRESS_REPORT.md](PROGRESS_REPORT.md).

## Repository layout

```
simulation/
  am_lib.py                 building blocks: modulator, AWGN channel, filters, detectors, SNR measurement
  sim_waveforms.py          Fig 1-2: AM signal, spectrum, modulation index / over-modulation
  sim_envelope_detector.py  Fig 3-4: diode + RC detector, choosing RC
  sim_noise.py              Fig 5-6: output SNR vs channel SNR, threshold effect
  sim_audio.py              audio demo: listen to the received signal at different SNRs
  design_calcs.py           hardware component values + Fig 7 (tuned circuit)
  run_all.py                regenerate everything
figures/                    generated plots
audio/                      generated .wav files
```

## Running

```bash
pip install -r requirements.txt
cd simulation
python3 run_all.py
python3 sim_audio.py my_voice.wav   # optional: use your own recording
```
