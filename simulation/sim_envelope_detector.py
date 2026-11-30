"""
sim_envelope_detector.py - Figures 3 and 4: choosing R and C of the diode envelope detector.

Rule from theory:   1/fc  <<  RC  <<  1/W
  * RC too small  -> capacitor discharges between carrier peaks -> large carrier ripple
  * RC too large  -> capacitor cannot follow a falling envelope  -> "diagonal clipping"
    No diagonal clipping as long as   RC <= sqrt(1 - mu^2) / (2*pi*fm*mu)

Worst case for clipping = highest audio frequency (fm = W = 5 kHz) and the
highest modulation index we plan to use (mu = 0.8), so we simulate that case.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from am_lib import FC, W, time_axis, am_modulate, envelope_ideal, envelope_diode_rc

FIG_DIR = os.path.join(os.path.dirname(__file__), "..", "figures")

FS_D = 40e6          # finer sampling (40 samples / carrier cycle) so diode peak charging is accurate
MU = 0.8             # highest modulation index we plan to use
FM_WORST = W         # highest audio frequency
R_DET = 4.7e3        # chosen detector load resistor [ohm]  (see design_calcs.py)
C_DET = 3.3e-9       # chosen detector capacitor [F]  -> RC = 15.5 us


def rc_limits(mu=MU, fm=FM_WORST, fc=FC):
    lower = 1.0 / fc                                         # must be >> one carrier period
    upper = np.sqrt(1 - mu**2) / (2 * np.pi * fm * mu)       # diagonal-clipping limit
    return lower, upper


def make_signal(duration=1.2e-3):
    t = time_axis(duration, FS_D)
    m = np.cos(2 * np.pi * FM_WORST * t)
    s = am_modulate(m, t, MU, fc=FC)
    return t, s, envelope_ideal(s)


def fig3_three_cases():
    t, s, env = make_signal(0.6e-3)
    lower, upper = rc_limits()
    cases = [(2e-6, "too SMALL → carrier ripple"),
             (R_DET * C_DET, "chosen: 4.7 kΩ × 3.3 nF"),
             (100e-6, "too LARGE → diagonal clipping")]

    fig, ax = plt.subplots(3, 1, figsize=(9, 8.5), sharex=True)
    for k, (tau, label) in enumerate(cases):
        y = envelope_diode_rc(s, R=10e3, C=tau / 10e3, fs=FS_D)
        ax[k].plot(t * 1e3, s, color="0.8", lw=0.3)
        ax[k].plot(t * 1e3, env, "b--", lw=1.2, label="true envelope")
        ax[k].plot(t * 1e3, y, "r", lw=1.0, label="diode + RC output")
        ax[k].set_title(f"RC = {tau*1e6:.3g} µs   ({label})")
        ax[k].set_ylim(-0.1, 1.95)
        ax[k].set_ylabel("volts (Ac = 1)")
        ax[k].legend(loc="upper right", fontsize=8)
    ax[-1].set_xlabel("time [ms]")
    fig.suptitle(f"Diode envelope detector, worst case: fm = {FM_WORST/1e3:g} kHz, μ = {MU}\n"
                 f"design window: {lower*1e6:.0f} µs = 1/fc  ≪  RC  ≤  {upper*1e6:.1f} µs (no diagonal clipping)",
                 fontweight="bold", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig3_envelope_detector_rc.png"), dpi=150)
    plt.close(fig)


def fig4_rc_sweep():
    t, s, env = make_signal(1.2e-3)
    skip = t > 0.2e-3                         # ignore start-up transient
    lower, upper = rc_limits()
    taus = np.logspace(np.log10(0.5e-6), np.log10(300e-6), 30)
    err = []
    for tau in taus:
        y = envelope_diode_rc(s, R=10e3, C=tau / 10e3, fs=FS_D)
        e = (y - env)[skip]
        err.append(np.sqrt(np.mean(e**2)) / np.std(env[skip]))
    err = np.array(err) * 100

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.loglog(taus * 1e6, err, "o-", ms=4)
    ax.axvspan(10 * lower * 1e6, upper * 1e6, color="tab:green", alpha=0.15,
               label=f"design window  10/fc … {upper*1e6:.0f} µs")
    ax.axvline(R_DET * C_DET * 1e6, color="tab:red", ls="--",
               label=f"chosen RC = {R_DET/1e3:g} kΩ × {C_DET*1e9:g} nF = {R_DET*C_DET*1e6:g} µs")
    ax.set_xlabel("detector time constant RC [µs]")
    ax.set_ylabel("RMS error vs. true envelope [%]")
    ax.set_title(f"Detector error vs. RC  (fm = {FM_WORST/1e3:g} kHz, μ = {MU}):\n"
                 "left side = ripple, right side = diagonal clipping")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig4_rc_sweep.png"), dpi=150)
    plt.close(fig)
    i = int(np.argmin(err))
    return taus[i], err[i]


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    lo, hi = rc_limits()
    print(f"RC must satisfy  {lo*1e6:.1f} us << RC <= {hi*1e6:.1f} us   (mu={MU}, fm={FM_WORST/1e3:g} kHz)")
    fig3_three_cases()
    tau_best, e_best = fig4_rc_sweep()
    print(f"minimum error {e_best:.1f} % at RC = {tau_best*1e6:.1f} us; chosen RC = {R_DET*C_DET*1e6:g} us")
    print("saved fig3_envelope_detector_rc.png, fig4_rc_sweep.png")
