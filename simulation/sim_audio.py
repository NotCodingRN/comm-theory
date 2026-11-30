"""
sim_audio.py - LISTEN to the system:
    audio in -> AM modulator -> noisy channel -> tuned circuit -> envelope detector -> audio out

To simulate seconds of audio quickly this uses the complex-envelope
(equivalent-baseband) model. With an ideal tuned circuit of bandwidth 2W the
detector output is exactly

    | Ac[1 + mu m(t)] + nI(t) + j nQ(t) |

where nI, nQ are the in-phase / quadrature noise components (each lowpass with
bandwidth W and power 2*N0*W). This is mathematically identical to the 1 MHz
passband simulation in sim_noise.py, just much faster.

Usage:
    python3 sim_audio.py                 # uses a synthetic test melody
    python3 sim_audio.py my_voice.wav    # uses your own recording (mono or stereo)
"""
import os
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

from am_lib import W, lowpass, normalize, db

AUDIO_DIR = os.path.join(os.path.dirname(__file__), "..", "audio")
FS_A = 16000          # audio sample rate [Hz] (Nyquist 8 kHz > W = 5 kHz)
MU = 0.8
AC = 1.0
SNR_LEVELS_DB = (40, 20, 10, 3)


def test_melody(fs=FS_A):
    """A plain arpeggio with a few harmonics - something easy to hear distortion/noise on."""
    notes = [261.63, 329.63, 392.00, 523.25, 392.00, 329.63, 261.63, 196.00]
    seg = int(0.35 * fs)
    t = np.arange(seg) / fs
    shape = np.minimum(1, 20 * t) * np.exp(-3 * t)                   # quick attack, decay
    out = []
    for f0 in notes:
        tone = sum((0.6 ** k) * np.sin(2 * np.pi * k * f0 * t) for k in range(1, 6))
        out.append(shape * tone)
    return np.concatenate(out)


def load_wav(path, fs=FS_A):
    rate, x = wavfile.read(path)
    x = x.astype(float)
    if x.ndim > 1:
        x = x.mean(axis=1)
    g = np.gcd(int(rate), fs)
    return resample_poly(x, fs // g, int(rate) // g)


def save_wav(name, x):
    x = np.clip(x, -1, 1)
    wavfile.write(os.path.join(AUDIO_DIR, name), FS_A, (x * 32767).astype(np.int16))


def transmit_and_receive(m, snr_c_db, rng):
    m = normalize(lowpass(m, W, FS_A))                        # band-limit the message to W
    Pm = np.mean(m**2)
    Ps = 0.5 * AC**2 * (1 + MU**2 * Pm)                       # average AM power
    N0 = Ps / (W * 10 ** (snr_c_db / 10))
    sigma = np.sqrt(N0 * FS_A)                                # -> nI, nQ power 2*N0*W after LPF
    nI = lowpass(sigma * rng.standard_normal(m.size), W, FS_A)
    nQ = lowpass(sigma * rng.standard_normal(m.size), W, FS_A)
    env = np.abs(AC * (1 + MU * m) + nI + 1j * nQ)            # envelope detector
    y = lowpass(env, W, FS_A)
    y = y - np.mean(y)                                        # DC-blocking capacitor
    return m, y / (MU * AC)                                   # same scaling for every SNR


if __name__ == "__main__":
    os.makedirs(AUDIO_DIR, exist_ok=True)
    rng = np.random.default_rng(3)
    msg = load_wav(sys.argv[1]) if len(sys.argv) > 1 else test_melody()
    m = None
    for snr in SNR_LEVELS_DB:
        m, y = transmit_and_receive(msg, snr, rng)
        a = np.dot(y, m) / np.dot(m, m)
        snr_o = np.mean((a * m) ** 2) / np.mean((y - a * m) ** 2)
        save_wav(f"received_SNRc_{snr:02d}dB.wav", 0.5 * y)
        Pm = np.mean(m**2)
        th = snr + db(MU**2 * Pm / (1 + MU**2 * Pm))
        print(f"SNR_C = {snr:2d} dB  ->  SNR_O = {db(snr_o):6.1f} dB  (theory above threshold {th:6.1f} dB)"
              f"   received_SNRc_{snr:02d}dB.wav")
    save_wav("original.wav", 0.5 * m)
    print(f"normalized message power Pm = {np.mean(m**2):.3f}  (a pure tone would be 0.5)")
    print(f"saved audio to {os.path.normpath(AUDIO_DIR)}")
