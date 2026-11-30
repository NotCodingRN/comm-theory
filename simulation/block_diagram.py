"""block_diagram.py - Figure 0: system block diagram (used in the PDF report and the notebook)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

FIG_DIR = os.path.join(os.path.dirname(__file__), "..", "figures")


def box(ax, x, y, w, h, title, sub, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=color, ec="0.25", lw=1.2))
    ax.text(x + w / 2, y + h * 0.64, title, ha="center", va="center", fontsize=9.5, fontweight="bold")
    ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=7.8, color="0.2")


def arrow(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", lw=1.3, color="0.2", shrinkA=0, shrinkB=0))


def draw(path):
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    tx, rx, ch = "#dbe9f6", "#fde6cf", "#e4e4e4"
    w, h = 1.9, 0.95

    # transmitter (top row)
    ax.text(0.15, 4.35, "TRANSMITTER", fontsize=10, fontweight="bold", color="#1f4e79")
    box(ax, 0.2, 3.1, w, h, "Message source", "microphone / tone\nm(t), W = 5 kHz", tx)
    box(ax, 2.6, 3.1, w, h, "Audio preamp", "+ 5 kHz low-pass", tx)
    box(ax, 2.6, 1.75, w, h, "Carrier oscillator", "Colpitts\nfc ≈ 1 MHz", tx)
    box(ax, 5.0, 3.1, w + 0.3, h, "AM modulator", "Ac[1 + μ m(t)] cos 2πfct\nμ = 0.5 (≤ 0.8)", tx)
    box(ax, 7.75, 3.1, w + 0.5, h, "Channel", "antenna link, or wired\n+ injected noise (AWGN)", ch)
    arrow(ax, 0.2 + w, 3.575, 2.6, 3.575)
    arrow(ax, 2.6 + w, 3.575, 5.0, 3.575)
    arrow(ax, 2.6 + w, 2.225, 5.4, 2.225)
    arrow(ax, 5.4, 2.225, 5.4, 3.1)
    arrow(ax, 5.0 + w + 0.3, 3.575, 7.75, 3.575)

    # receiver (bottom row, right to left)
    ax.text(0.15, 1.3, "RECEIVER", fontsize=10, fontweight="bold", color="#9c4a00")
    bw = 1.65
    xs = [9.1, 7.25, 5.4, 3.55, 1.7, 0.05]
    items = [("Tuned LC circuit", "330 µH + var. C\nselects fc ± 5 kHz"),
             ("RF buffer / amp", "JFET follower\nkeeps tank Q"),
             ("Envelope detector", "Ge/Schottky diode\n4.7 kΩ ∥ 3.3 nF"),
             ("DC block + volume", "0.1 µF\n100 kΩ pot"),
             ("Audio amplifier", "LM386\ngain 20–200"),
             ("Speaker", "8 Ω")]
    for x, (t, s) in zip(xs, items):
        box(ax, x, 0.15, bw if t != "Speaker" else 1.25, h, t, s, rx)
    arrow(ax, 9.95, 3.1, 9.95, 0.15 + h)
    for a, b in zip(xs[:-1], xs[1:]):
        arrow(ax, a, 0.625, b + (bw if b != xs[-1] else 1.25), 0.625)

    fig.tight_layout()
    fig.savefig(path, dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    draw(os.path.join(FIG_DIR, "fig0_block_diagram.png"))
    print("saved fig0_block_diagram.png")
