# CIE 337 – AM Transmitter and Receiver

Design, simulation and hardware implementation of an amplitude modulation (AM) communication system with noise analysis.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NotCodingRN/comm-theory/blob/ccr-6da129e0-mdqps1/notebooks/AM_System_Colab.ipynb)

* **Progress report (PDF):** [report/CIE337_Phase2_Progress_Report.pdf](report/CIE337_Phase2_Progress_Report.pdf)
* **Progress report (Markdown):** [PROGRESS_REPORT.md](PROGRESS_REPORT.md)
* **Interactive notebook:** [notebooks/AM_System_Colab.ipynb](notebooks/AM_System_Colab.ipynb): open it in Colab with the badge above, then *Runtime → Run all*

## Repository layout

```
notebooks/
  AM_System_Colab.ipynb     self-contained notebook: all simulations, audio playback, sliders
report/
  CIE337_Phase2_Progress_Report.pdf   progress report
  report.html, make_pdf.js            source of the PDF (node make_pdf.js)
simulation/
  am_lib.py                 building blocks: modulator, AWGN channel, filters, detectors, SNR measurement
  sim_waveforms.py          Fig 1-2: AM signal, spectrum, modulation index / over-modulation
  sim_envelope_detector.py  Fig 3-4: diode + RC detector, choosing RC
  sim_noise.py              Fig 5-6: output SNR vs channel SNR, threshold effect
  sim_audio.py              audio demo: listen to the received signal at different SNRs
  design_calcs.py           hardware component values + Fig 7 (tuned circuit)
  block_diagram.py          Fig 0: system block diagram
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
