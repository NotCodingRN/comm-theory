"""
sim_waveforms.py - Figures 1 and 2.

Fig 1: what the AM signal looks like in time and frequency (mu = 0.5, 1 kHz tone).
Fig 2: effect of the modulation index (under-, 100 %, over-modulation) on what
       an envelope detector recovers.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from am_lib import FC, FM, FS, time_axis, am_modulate, envelope_ideal, power_efficiency, thd

FIG_DIR = os.path.join(os.path.dirname(__file__), "..", "figures")


def fig1_am_signal(mu=0.5, Ac=1.0):
    t = time_axis(10e-3)                      # 10 ms -> 10 tone periods, 10 000 carrier periods
    m = np.cos(2 * np.pi * FM * t)
    s = am_modulate(m, t, mu, Ac=Ac)

    # one-sided amplitude spectrum (rectangular window is exact: integer number of cycles)
    S = 2 * np.abs(np.fft.rfft(s)) / s.size
    f = np.fft.rfftfreq(s.size, 1 / FS)

    fig, ax = plt.subplots(3, 1, figsize=(9, 8.5))
    show = t < 2e-3
    ax[0].plot(t[show] * 1e3, m[show], color="tab:blue")
    ax[0].set_title("(a) Message m(t): 1 kHz test tone")
    ax[0].set_ylabel("amplitude")

    ax[1].plot(t[show] * 1e3, s[show], color="0.6", lw=0.3, label="AM signal s(t)")
    ax[1].plot(t[show] * 1e3, Ac * (1 + mu * m[show]), "r--", lw=1.5, label="envelope  Ac[1 + μ m(t)]")
    ax[1].plot(t[show] * 1e3, -Ac * (1 + mu * m[show]), "r--", lw=1.5)
    ax[1].set_title(f"(b) AM signal, fc = {FC/1e6:g} MHz, μ = {mu}  "
                    "(carrier cycles too dense to see - just like on the oscilloscope)")
    ax[1].set_ylabel("amplitude")
    ax[1].set_xlabel("time [ms]")
    ax[1].legend(loc="upper right", fontsize=8)

    zoom = np.abs(f - FC) <= 3e3
    ax[2].stem((f[zoom] - FC) / 1e3, S[zoom], basefmt=" ")
    ax[2].set_title("(c) Spectrum around fc: carrier + two sidebands at fc ± fm")
    ax[2].set_xlabel("frequency offset from fc [kHz]")
    ax[2].set_ylabel("amplitude")
    ax[2].annotate(f"carrier  Ac = {Ac:g}", (0, Ac), xytext=(0.3, 0.85 * Ac))
    ax[2].annotate(f"USB  μAc/2 = {mu*Ac/2:g}", (1, mu * Ac / 2), xytext=(1.2, mu * Ac / 2 + 0.1))
    ax[2].annotate(f"LSB  μAc/2 = {mu*Ac/2:g}", (-1, mu * Ac / 2), xytext=(-2.9, mu * Ac / 2 + 0.1))
    ax[2].set_ylim(0, 1.15 * Ac)
    eta = power_efficiency(mu)
    ax[2].text(1.6, 0.55 * Ac, f"power efficiency η = μ²/(2+μ²) = {eta*100:.1f} %\n"
               f"bandwidth = 2·fm (2·W = 10 kHz for 5 kHz audio)", fontsize=8,
               bbox=dict(fc="w", ec="0.7"))

    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig1_am_signal.png"), dpi=150)
    plt.close(fig)


def fig2_modulation_index(mus=(0.5, 1.0, 1.5)):
    t = time_axis(2e-3)
    m = np.cos(2 * np.pi * FM * t)

    fig, ax = plt.subplots(len(mus), 1, figsize=(9, 8), sharex=True)
    results = []
    for k, mu in enumerate(mus):
        s = am_modulate(m, t, mu)
        env = envelope_ideal(s)
        dist = thd(env, FS, FM)
        results.append((mu, dist))
        label = {True: "under-modulation", False: "OVER-modulation"}[mu < 1] if mu != 1 else "100 % modulation"
        ax[k].plot(t * 1e3, s, color="0.7", lw=0.3)
        ax[k].plot(t * 1e3, env, "r", lw=1.5, label="envelope-detector output")
        ax[k].plot(t * 1e3, 1 + mu * m, "b:", lw=1.2, label="wanted  1 + μ m(t)")
        ax[k].set_title(f"μ = {mu}  ({label})   →   THD of recovered tone = {dist*100:.1f} %")
        ax[k].set_ylabel("amplitude")
        ax[k].legend(loc="upper right", fontsize=8)
    ax[-1].set_xlabel("time [ms]")
    fig.suptitle("Effect of modulation index on envelope detection", fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig2_modulation_index.png"), dpi=150)
    plt.close(fig)
    return results


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    fig1_am_signal()
    for mu, d in fig2_modulation_index():
        print(f"mu = {mu:3.1f}:  THD after envelope detector = {d*100:6.2f} %")
    print("saved fig1_am_signal.png, fig2_modulation_index.png")
