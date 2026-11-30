# CIE 337 – AM Communication System: Progress Report

**Project:** Design and Hardware Implementation of an Amplitude Modulation (AM) Communication System with Noise Analysis

| Student Name  | Student ID |
|---------------|------------|
| Zeina Mohamed | 202300450  |
| Alaa Mohamed  | 202300746  |

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NotCodingRN/comm-theory/blob/ccr-6da129e0-mdqps1/notebooks/AM_System_Colab.ipynb) &nbsp; **PDF version:** [report/CIE337_Phase2_Progress_Report.pdf](report/CIE337_Phase2_Progress_Report.pdf)

---

## 1. Summary of progress

| Task | Status |
|------|--------|
| System-level parameters chosen (carrier, bandwidth, modulation index) | ✅ done |
| End-to-end simulation (transmitter → noisy channel → receiver), Python | ✅ done |
| Interactive Colab notebook (all simulations + audio + sliders) | ✅ done |
| Envelope-detector RC design, validated by simulation | ✅ done |
| Noise analysis: output SNR vs. channel SNR, theory vs. simulation, threshold effect | ✅ done |
| Preliminary component values for every hardware block | ✅ done |
| Choice of modulator circuit (see §6) | ⏳ open |
| Circuit-level simulation (LTspice/Multisim) | ⏳ next |
| Buying components, breadboarding, measurements | ⏳ next |

All results below come from the scripts in [`simulation/`](simulation/); `python3 simulation/run_all.py` regenerates every figure.

---

## 2. System block diagram

```mermaid
flowchart LR
    subgraph TX["Transmitter"]
        MIC["Microphone / tone generator<br/>m(t), W = 5 kHz"] --> PRE["Audio preamp<br/>+ 5 kHz LPF"]
        OSC["Carrier oscillator<br/>Colpitts, fc ≈ 1 MHz"] --> MOD
        PRE --> MOD["AM modulator<br/>Ac·(1+μ·m(t))·cos 2πfct"]
    end
    MOD --> CH["Channel<br/>antenna link or wired + noise injection"]
    subgraph RX["Receiver"]
        CH --> TANK["Tuned LC circuit<br/>330 µH + variable C"]
        TANK --> BUF["RF buffer / amplifier"]
        BUF --> DET["Diode envelope detector<br/>4.7 kΩ ∥ 3.3 nF"]
        DET --> DCB["DC block + volume<br/>0.1 µF, 100 kΩ pot"]
        DCB --> AMP["LM386 audio amp<br/>gain 20–200"]
        AMP --> SPK["8 Ω speaker"]
    end
```

---

## 3. Design parameters and theory

| Parameter | Value | Reason |
|---|---|---|
| Carrier frequency $f_c$ | ≈ 1 MHz | Inside the AM broadcast band (530–1700 kHz), so any commercial AM radio can test our transmitter independently of our receiver |
| Message bandwidth $W$ | 5 kHz | AM-broadcast audio quality → transmission bandwidth $B_T = 2W = 10$ kHz |
| Modulation index $\mu$ | 0.5 nominal, ≤ 0.8 max | Must stay < 1 to avoid over-modulation distortion with an envelope detector |

**AM signal:** $s(t) = A_c\,[1 + \mu\, m(t)]\cos(2\pi f_c t)$, with $\max|m(t)| = 1$.

**Power efficiency** (fraction of power in the sidebands), tone message: $\eta = \dfrac{\mu^2}{2+\mu^2}$ → 11.1 % at μ = 0.5, 24.2 % at μ = 0.8, max 33.3 % at μ = 1.

**Envelope detector condition:** $\dfrac{1}{f_c} \ll RC \ll \dfrac{1}{W}$; no diagonal clipping when $RC \le \dfrac{\sqrt{1-\mu^2}}{2\pi W \mu}$.

**Noise (Haykin):** channel SNR $\text{SNR}_C = \dfrac{P_{AM}}{N_0 W}$; with an envelope detector above threshold

$$\frac{\text{SNR}_O}{\text{SNR}_C} = \frac{\mu^2 P_m}{1 + \mu^2 P_m} \;\xrightarrow{\text{tone},\,P_m = 1/2}\; \frac{\mu^2}{2+\mu^2} \le \frac{1}{3}$$

---

## 4. Simulation results

The simulation runs at the real carrier frequency (1 MHz, sampled at 8 MHz). Building blocks are in [`simulation/am_lib.py`](simulation/am_lib.py).

### 4.1 The AM signal in time and frequency

![AM signal](figures/fig1_am_signal.png)

The envelope follows $1 + \mu m(t)$. The spectrum shows the carrier ($A_c = 1$) and two sidebands at $f_c \pm f_m$ with amplitude $\mu A_c/2 = 0.25$, as theory predicts.

### 4.2 Effect of the modulation index

![Modulation index](figures/fig2_modulation_index.png)

| μ | THD of recovered tone (envelope detector) |
|---|---|
| 0.5 | 0.0 % |
| 1.0 | 0.0 % |
| 1.5 (over-modulation) | **28.3 %** |

For μ > 1 the envelope "folds" through zero. The detector then outputs $|1 + \mu m(t)|$ instead of $1 + \mu m(t)$, which is heavily distorted. This is why our transmitter will be limited to μ ≤ 0.8.

### 4.3 Envelope detector: choosing R and C

We simulate the actual diode + RC circuit (40 MHz sampling), not an ideal envelope, at the worst case: highest audio frequency 5 kHz and μ = 0.8.

![RC cases](figures/fig3_envelope_detector_rc.png)

![RC sweep](figures/fig4_rc_sweep.png)

* RC too small (2 µs): the capacitor discharges between carrier peaks, giving large ripple.
* RC too large (100 µs): the capacitor can't follow the falling envelope, giving diagonal clipping (audible distortion).
* Chosen **R = 4.7 kΩ, C = 3.3 nF → RC = 15.5 µs**. That is inside the theoretical window 1 µs ≪ RC ≤ 23.9 µs. The sweep's error minimum is at ≈ 26 µs, but that point is past the clipping limit. We stay on the safe side: the remaining error at 15.5 µs is ripple at 1 MHz, which the audio stage removes anyway, whereas clipping is distortion inside the audio band.

### 4.4 Noise analysis

White Gaussian noise (PSD $N_0/2$) is added in the channel. The receiver filters $f_c \pm W$ (tuned circuit), detects the envelope, low-pass filters to $W$ and removes DC. $\text{SNR}_O$ is measured by least-squares fitting the known message to the output; everything else counts as noise. Each point averages 10 independent runs of 40 ms.

![SNR curves](figures/fig5_snr_vs_cnr.png)

| SNR_C | μ = 0.3 sim / theory | μ = 0.5 sim / theory | μ = 1.0 sim / theory |
|---|---|---|---|
| 30 dB | 16.2 / 16.3 dB | 20.4 / 20.5 dB | 25.5 / 25.2 dB |
| 20 dB | 6.4 / 6.3 dB | 10.5 / 10.5 dB | 15.4 / 15.2 dB |
| 10 dB | −4.0 / −3.7 dB | 0.3 / 0.5 dB | 4.9 / 5.2 dB |
| 0 dB | −15.5 / −13.7 dB | −12.1 / −9.5 dB | −8.7 / −4.8 dB |
| −6 dB | −29.6 / −19.7 dB | −23.4 / −15.5 dB | −20.3 / −10.8 dB |

Observations:

1. **Above threshold (SNR_C ≳ 10 dB) the simulation matches the theory within about 0.3 dB**, which validates both the model and the formula $\mu^2/(2+\mu^2)$.
2. **AM wastes power on the carrier.** Even at μ = 1, AM is 4.8 dB worse than DSB-SC / baseband; at our nominal μ = 0.5 it is 9.5 dB worse.
3. **Threshold effect.** Below roughly 5–8 dB the envelope detector collapses well below the theory line (8–15 dB worse at −6 to −10 dB). A coherent detector (□ markers) has the same figure of merit but **no threshold**: it stays on the theory line. The threshold appears at higher SNR_C for larger μ, because a smaller fraction of the power is left in the carrier.

![Noisy outputs](figures/fig6_noisy_outputs.png)

### 4.5 Audio demo

[`simulation/sim_audio.py`](simulation/sim_audio.py) passes a test melody (or any `.wav` recording) through the whole system at SNR_C = 40, 20, 10 and 3 dB and saves the results in [`audio/`](audio/), so the effect of noise can be heard. Measured SNR_O matches theory within 0.2 dB above threshold. For real audio the normalized message power is only $P_m ≈ 0.13$ (vs. 0.5 for a tone), so AM efficiency is even lower in practice.

---

## 5. Preliminary hardware design

Computed in [`simulation/design_calcs.py`](simulation/design_calcs.py). These values are a starting point and will be trimmed on the breadboard.

| Block | Item | Value |
|---|---|---|
| Carrier oscillator | Colpitts L, C1, C2 | 100 µH, 470 pF, 470 pF → $C_{eq}$ = 235 pF → **f0 = 1.038 MHz** |
| Rx tuned circuit | L (ferrite-rod loop antenna) | 330 µH |
| | C needed at f0 / tuning range (20–365 pF var. cap) | 71 pF / 459 kHz – 1.96 MHz |
| | Maximum Q so the band edges (±5 kHz) lose ≤ 3 dB | $Q \le f_c/2W ≈ 100$ (Fig. 7) |
| Envelope detector | Diode | Germanium 1N34A/1N60 or Schottky BAT43 (low forward voltage) |
| | R, C | 4.7 kΩ, 3.3 nF → RC = 15.5 µs ✔ |
| | AC/DC load ratio (avoid negative-peak clipping, needs ≥ μ) | 0.88 ≥ 0.8 ✔ (100 kΩ volume pot, LM386 R_in = 50 kΩ) |
| | Coupling capacitor | 0.1 µF → 48 Hz high-pass corner |
| Audio amplifier | LM386 | Gain 20 (default) to 200 (10 µF between pins 1–8); 250 µF output cap → 80 Hz; Zobel 10 Ω + 47 nF |
| Antenna | Wavelength at 1 MHz | 289 m (λ/4 = 72 m): any lab antenna is electrically short, so range is a few metres |

![Tuned circuit](figures/fig7_tuned_circuit.png)

**Two design problems found by the calculations:**

1. **Detector loading kills the tuned circuit's Q.** A diode detector presents roughly R/2 ≈ 2.35 kΩ. Placed directly across the 330 µH tank ($X_L$ ≈ 2.15 kΩ), that gives Q ≈ 1, so the receiver would have no selectivity. → We add a **JFET source follower / BJT RF amplifier** between the tank and the detector. It also gives the diode a larger signal, well above its forward voltage.
2. **The AC load must not be much lower than the DC load.** If the volume pot were 10 kΩ, $R_{ac}/R_{dc}$ would be ≈ 0.5, and any μ > 0.5 would clip the negative peaks. → Use a **100 kΩ** pot.

---

## 6. Open design decision: the modulator

| Option | Pros | Cons |
|---|---|---|
| BJT collector/base modulator + tuned collector tank | Classic textbook circuit, cheap parts | Linearity depends on biasing; needs tuning |
| MC1496 balanced modulator (datasheet AM circuit) | Clean AM, μ set by a pot, works well above 1 MHz | More components, IC availability |
| AD633 analog multiplier | Simplest wiring | Bandwidth ~1 MHz → would force $f_c$ down to ~500 kHz |

During prototyping, the lab function generator can supply the carrier (and even AM) to test the receiver before our own transmitter is finished.

---

## 7. Plan for the hardware noise measurement

1. Use a **wired channel** (coax + attenuator) for repeatable measurements, and the antenna link only for the final demo.
2. Inject noise from a function generator's noise output through a resistive summing network. Set SNR_C by measuring the RMS of the signal and of the noise alone on the scope.
3. Measure SNR_O at the detector output: (S + N) with the tone on and N with modulation off, so SNR_O = (S + N)/N − 1. Compare with Fig. 5.
4. Measure μ from the scope as $(V_{max} − V_{min})/(V_{max} + V_{min})$, and check sidebands with the scope's FFT.

---

## 8. Next steps

1. Fix the modulator circuit (§6) and simulate the circuits in LTspice (oscillator start-up, modulator, detector with a real diode model).
2. Buy components (variable capacitor, ferrite rod, Ge/Schottky diodes, LM386, MC1496 or transistors).
3. Build and test the receiver first, using the function generator as the AM source and a commercial AM radio as a reference.
4. Build the transmitter, measure μ and the spectrum, then link TX → RX.
5. Run the hardware noise measurement (§7) and compare with simulation.

---

### Reproducing the results

```bash
pip install -r requirements.txt
cd simulation
python3 run_all.py        # all figures + audio + design table (~1 min)
```
