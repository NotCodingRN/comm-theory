"""
sim_noise.py - Figures 5 and 6: noise analysis of AM with envelope detection.

Definitions (Haykin, "Communication Systems", Ch. on noise in CW modulation):
  SNR_C (channel SNR) = average power of the AM signal / noise power in the message band (N0 * W)
  SNR_O (output SNR)  = message power / noise power at the detector output

Theory for AM with an envelope detector, valid when the carrier is much
stronger than the noise ("above threshold"), for a tone with modulation index mu:

      SNR_O / SNR_C  =  mu^2 / (2 + mu^2)        (figure of merit, max 1/3 at mu = 1)

Below threshold, the envelope detector breaks down: the output SNR collapses
much faster than the theory line (threshold effect). A coherent detector has
the same figure of merit but no threshold - shown for comparison.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from am_lib import (FC, W, FM, FS, time_axis, am_modulate, am_power, add_awgn,
                    bandpass, receive_envelope, coherent_detect, output_snr, output_snr_trials, db)

FIG_DIR = os.path.join(os.path.dirname(__file__), "..", "figures")
DURATION = 40e-3                 # 40 tone periods, 40 000 carrier periods
N_TRIALS = 10                    # Monte-Carlo runs averaged per point


def simulate_point(mu, snr_c_db, rng, detector="envelope"):
    t = time_axis(DURATION)
    ref = np.cos(2 * np.pi * FM * t)
    s = am_modulate(ref, t, mu)
    Ps = am_power(1.0, mu, 0.5)
    N0 = Ps / (W * 10 ** (snr_c_db / 10))          # from SNR_C = Ps / (N0 W)
    r = add_awgn(s, N0, rng=rng)
    if detector == "envelope":
        y = receive_envelope(r)
    else:
        y = coherent_detect(bandpass(r, FC - W, FC + W), t)
    return output_snr(y, ref), y, ref, t


def snr_point(mu, snr_c_db, rng, detector="envelope", trials=N_TRIALS):
    runs = [simulate_point(mu, snr_c_db, rng, detector) for _ in range(trials)]
    return db(output_snr_trials([r[1] for r in runs], runs[0][2]))


def theory(mu, snr_c_db):
    return snr_c_db + db(mu**2 / (2 + mu**2))


def fig5_snr_curves(mus=(0.3, 0.5, 1.0), seed=1):
    rng = np.random.default_rng(seed)
    snr_c = np.arange(-10, 41, 2.0)
    colors = dict(zip(mus, ["tab:blue", "tab:orange", "tab:green"]))
    table = {}

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.plot(snr_c, snr_c, "k:", lw=1, label="baseband / DSB-SC reference (SNR_O = SNR_C)")
    for mu in mus:
        sim = [snr_point(mu, x, rng) for x in snr_c]
        table[mu] = sim
        ax.plot(snr_c, theory(mu, snr_c), "-", color=colors[mu], lw=1.2,
                label=f"theory μ={mu}:  SNR_O = SNR_C {db(mu**2/(2+mu**2)):+.1f} dB")
        ax.plot(snr_c, sim, "o", color=colors[mu], ms=5, label=f"simulation, envelope detector, μ={mu}")

    mu_c = 0.5
    coh = [snr_point(mu_c, x, rng, "coherent") for x in snr_c]
    ax.plot(snr_c, coh, "s", mfc="none", color=colors[mu_c], ms=7,
            label=f"simulation, coherent detector, μ={mu_c} (no threshold)")

    i_th = int(np.argmin(np.abs(snr_c - (-4))))
    ax.annotate("threshold effect:\nenvelope detector\nfalls below theory", xy=(snr_c[i_th], table[0.5][i_th]),
                xytext=(6, -22), arrowprops=dict(arrowstyle="->"), fontsize=9)
    ax.set_xlabel("channel SNR,  SNR_C  [dB]")
    ax.set_ylabel("output SNR,  SNR_O  [dB]")
    ax.set_title(f"Noise performance of AM (fc = {FC/1e6:g} MHz, W = {W/1e3:g} kHz, 1 kHz tone)")
    ax.grid(True, alpha=0.3)
    ax.set_ylim(-32, 42)
    ax.legend(fontsize=7.5, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig5_snr_vs_cnr.png"), dpi=150)
    plt.close(fig)
    return snr_c, table, coh


def fig6_noisy_outputs(mu=0.5, levels=(30, 15, 5), seed=7):
    rng = np.random.default_rng(seed)
    fig, ax = plt.subplots(len(levels), 1, figsize=(9, 7.5), sharex=True)
    for k, x in enumerate(levels):
        _, y, ref, t = simulate_point(mu, x, rng)
        snr_avg = snr_point(mu, x, rng)              # trial-averaged estimate for the title
        a = np.dot(y, ref) / np.dot(ref, ref)
        show = t < 4e-3
        ax[k].plot(t[show] * 1e3, y[show], "r", lw=1, label="received (after detector + audio filter)")
        ax[k].plot(t[show] * 1e3, a * ref[show], "b--", lw=1.2, label="transmitted tone (scaled)")
        ax[k].set_title(f"SNR_C = {x} dB   →   measured SNR_O = {snr_avg:.1f} dB "
                        f"(theory {theory(mu, x):.1f} dB)")
        ax[k].legend(loc="upper right", fontsize=8)
    ax[-1].set_xlabel("time [ms]")
    fig.suptitle(f"Recovered message for decreasing channel SNR (μ = {mu})", fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig6_noisy_outputs.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    snr_c, table, coh = fig5_snr_curves()
    print("SNR_C[dB] | " + " | ".join(f"env mu={mu} sim/theory" for mu in table) + " | coh mu=0.5")
    for i, x in enumerate(snr_c):
        row = " | ".join(f"{table[mu][i]:7.2f} / {theory(mu, x):7.2f}" for mu in table)
        print(f"{x:9.0f} | {row} | {coh[i]:7.2f}")
    fig6_noisy_outputs()
    print("saved fig5_snr_vs_cnr.png, fig6_noisy_outputs.png")
