"""
design_calcs.py - preliminary hardware component values + Figure 7 (tuned-circuit bandwidth).

Every number here follows from a textbook formula; the printed table is copied
into PROGRESS_REPORT.md. Values are a STARTING POINT for the breadboard and
will be trimmed once we measure the real circuit.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from am_lib import W, power_efficiency

FIG_DIR = os.path.join(os.path.dirname(__file__), "..", "figures")
TWO_PI = 2 * np.pi
C_LIGHT = 3e8


def lc_freq(L, C):
    return 1.0 / (TWO_PI * np.sqrt(L * C))


def c_for(f, L):
    return 1.0 / ((TWO_PI * f) ** 2 * L)


def par(*rs):
    return 1.0 / sum(1.0 / r for r in rs)


def main():
    rows = []
    add = lambda block, item, value: rows.append((block, item, value))

    # ---------------- message / channel ----------------
    mu_max = 0.8
    add("Message", "audio bandwidth W", f"{W/1e3:g} kHz (AM-broadcast quality)")
    add("Message", "AM transmission bandwidth 2W", f"{2*W/1e3:g} kHz")
    add("Message", "max modulation index used", f"{mu_max} (keeps away from over-modulation)")
    add("Message", "power efficiency at mu_max (tone)", f"{power_efficiency(mu_max)*100:.1f} %")

    # ---------------- carrier oscillator (Colpitts) ----------------
    L_osc, C1, C2 = 100e-6, 470e-12, 470e-12
    C_eq = C1 * C2 / (C1 + C2)
    fc = lc_freq(L_osc, C_eq)
    add("Carrier osc.", "Colpitts L, C1, C2", "100 uH, 470 pF, 470 pF")
    add("Carrier osc.", "C_eq = C1*C2/(C1+C2)", f"{C_eq*1e12:.0f} pF")
    add("Carrier osc.", "f0 = 1/(2*pi*sqrt(L*C_eq))", f"{fc/1e6:.3f} MHz")

    # ---------------- receiver tuned circuit ----------------
    L_rx = 330e-6
    C_tune = c_for(fc, L_rx)
    c_min, c_max = 20e-12, 365e-12          # typical AM variable capacitor + stray capacitance
    add("Rx tuned circuit", "L (ferrite-rod loop antenna)", "330 uH")
    add("Rx tuned circuit", "C needed for f0", f"{C_tune*1e12:.0f} pF")
    add("Rx tuned circuit", "tuning range with 20-365 pF",
        f"{lc_freq(L_rx, c_max)/1e3:.0f} kHz - {lc_freq(L_rx, c_min)/1e6:.2f} MHz")
    q_max = fc / (2 * W)
    add("Rx tuned circuit", "max Q so band edges lose <= 3 dB (fc/2W)", f"{q_max:.0f}")
    XL = TWO_PI * fc * L_rx
    add("Rx tuned circuit", "coil reactance X_L at f0", f"{XL:.0f} ohm")

    # ---------------- envelope detector ----------------
    R_det, C_det = 4.7e3, 3.3e-9
    tau = R_det * C_det
    rc_upper = np.sqrt(1 - mu_max**2) / (TWO_PI * W * mu_max)
    add("Detector", "diode", "germanium 1N34A/1N60 or Schottky BAT43 (low Vf ~0.2-0.3 V)")
    add("Detector", "R, C", f"{R_det/1e3:g} kOhm, {C_det*1e9:g} nF  ->  RC = {tau*1e6:.1f} us")
    add("Detector", "condition 1/fc << RC", f"{1e6/fc:.2f} us << {tau*1e6:.1f} us  OK")
    add("Detector", "no diagonal clipping RC <= sqrt(1-mu^2)/(2 pi W mu)",
        f"{tau*1e6:.1f} us <= {rc_upper*1e6:.1f} us  OK")
    R_in_det = R_det / 2
    add("Detector", "detector input resistance ~ R/2", f"{R_in_det/1e3:.2f} kOhm")
    Q_loaded = R_in_det / XL
    add("Detector", "tank Q if detector hung directly on tank", f"{Q_loaded:.1f}  -> far too low!")
    add("Detector", "=> fix", "JFET source-follower / BJT RF amp between tank and detector")

    # AC vs DC load (negative-peak clipping): need R_ac / R_dc >= mu
    R_pot, R_in_386 = 100e3, 50e3
    R_ac = par(R_det, R_pot, R_in_386)       # worst case: volume at max
    add("Detector", "volume pot / LM386 input", "100 kOhm (log) / 50 kOhm")
    add("Detector", "R_ac / R_dc (must be >= mu)", f"{R_ac/R_det:.2f} >= {mu_max}  OK")
    C_couple = 0.1e-6
    add("Detector", "coupling cap 0.1 uF -> HP corner", f"{1/(TWO_PI*par(R_pot, R_in_386)*C_couple):.0f} Hz")

    # ---------------- audio amplifier ----------------
    add("Audio amp", "LM386 gain", "20 (pins 1-8 open) ... 200 (10 uF across pins 1-8)")
    R_spk, C_out = 8.0, 250e-6
    add("Audio amp", "output cap 250 uF into 8 ohm -> HP corner", f"{1/(TWO_PI*R_spk*C_out):.0f} Hz")
    add("Audio amp", "Zobel network", "10 ohm + 47 nF to ground")

    # ---------------- antenna ----------------
    lam = C_LIGHT / fc
    add("Antenna", "wavelength at f0", f"{lam:.0f} m  (lambda/4 = {lam/4:.0f} m)")
    add("Antenna", "consequence", "any lab antenna is electrically short -> range of metres only")

    width = max(len(r[1]) for r in rows)
    block = None
    for b, item, val in rows:
        if b != block:
            print(f"\n[{b}]")
            block = b
        print(f"  {item:<{width}}  {val}")
    return fc, q_max


def fig7_tuned_circuit(fc, qs=(30, 100, 300)):
    f = np.linspace(fc - 25e3, fc + 25e3, 2001)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.axvspan(-W / 1e3, W / 1e3, color="0.85", label=f"AM signal band  fc ± {W/1e3:g} kHz")
    for q in qs:
        H = 1.0 / np.abs(1 + 1j * q * (f / fc - fc / f))
        edge = 20 * np.log10(1.0 / abs(1 + 1j * q * ((fc + W) / fc - fc / (fc + W))))
        ax.plot((f - fc) / 1e3, 20 * np.log10(H), lw=1.8,
                label=f"Q = {q}:  band edge {edge:+.1f} dB")
    ax.set_ylim(-25, 2)
    ax.set_xlabel("frequency offset from fc [kHz]")
    ax.set_ylabel("|H(f)| [dB]")
    ax.set_title("Receiver tuned circuit: Q must be low enough to pass both sidebands\n"
                 "(but higher Q = better selectivity and less noise bandwidth → trade-off)")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8, loc="lower center")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig7_tuned_circuit.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    fc, _ = main()
    fig7_tuned_circuit(fc)
    print("\nsaved fig7_tuned_circuit.png")
