"""
am_lib.py - building blocks for the CIE 337 AM transmitter / receiver simulation.

Signal model used everywhere (conventional AM = DSB with full carrier):

    s(t) = Ac * [1 + mu * m(t)] * cos(2*pi*fc*t),      with max|m(t)| = 1

mu is the modulation index. As long as mu <= 1 the envelope Ac[1 + mu*m(t)]
never goes negative, so a simple diode envelope detector can recover m(t).
"""
import numpy as np
from scipy.signal import hilbert

# ---------------------------------------------------------------------------
# Baseline system parameters (same numbers as the hardware design in
# design_calcs.py, so simulation and circuit describe the same system).
# ---------------------------------------------------------------------------
FC = 1.0e6   # carrier frequency [Hz] - inside the AM broadcast band (530-1700 kHz),
             # so any cheap AM radio can be used to test our transmitter.
W = 5.0e3    # message bandwidth [Hz] - AM broadcast audio; AM signal occupies 2W = 10 kHz
FM = 1.0e3   # test-tone frequency [Hz]
FS = 8.0e6   # sample rate for passband simulations [Hz] (8 samples per carrier cycle)


def time_axis(duration, fs=FS):
    return np.arange(int(round(duration * fs))) / fs


def normalize(m):
    """Scale message so that max|m| = 1 (definition of mu assumes this)."""
    peak = np.max(np.abs(m))
    return m / peak if peak > 0 else m


# ---------------------------------------------------------------------------
# Transmitter
# ---------------------------------------------------------------------------
def am_modulate(m, t, mu, fc=FC, Ac=1.0):
    """Conventional AM: Ac [1 + mu m(t)] cos(2 pi fc t)."""
    return Ac * (1.0 + mu * normalize(m)) * np.cos(2 * np.pi * fc * t)


def am_power(Ac, mu, Pm):
    """Average AM power = carrier Ac^2/2 + sidebands Ac^2 mu^2 Pm / 2.
    Pm = average power of the normalized message (1/2 for a tone)."""
    return 0.5 * Ac**2 * (1.0 + mu**2 * Pm)


def power_efficiency(mu, Pm=0.5):
    """Fraction of transmitted power that is in the sidebands (carries information)."""
    return mu**2 * Pm / (1.0 + mu**2 * Pm)


# ---------------------------------------------------------------------------
# Channel
# ---------------------------------------------------------------------------
def add_awgn(x, N0, fs=FS, rng=None):
    """Add white Gaussian noise with two-sided PSD N0/2.
    At sample rate fs this is a per-sample variance of (N0/2) * fs."""
    rng = np.random.default_rng() if rng is None else rng
    return x + np.sqrt(N0 / 2.0 * fs) * rng.standard_normal(x.size)


# ---------------------------------------------------------------------------
# Filters (ideal, FFT based - fine because every test signal is periodic
# over the simulation window)
# ---------------------------------------------------------------------------
def _fft_mask(x, fs, keep):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(x.size, 1.0 / fs)
    X[~keep(f)] = 0.0
    return np.fft.irfft(X, n=x.size)


def bandpass(x, f_lo, f_hi, fs=FS):
    """Ideal bandpass - models the receiver's tuned circuit (passes fc +/- W)."""
    return _fft_mask(x, fs, lambda f: (f >= f_lo) & (f <= f_hi))


def lowpass(x, f_cut, fs=FS):
    """Ideal lowpass - models the audio stage after the detector."""
    return _fft_mask(x, fs, lambda f: f <= f_cut)


# ---------------------------------------------------------------------------
# Receiver / detectors
# ---------------------------------------------------------------------------
def envelope_ideal(x):
    """Mathematically ideal envelope detector: magnitude of the analytic signal."""
    return np.abs(hilbert(x))


def envelope_diode_rc(x, R, C, fs, v_diode=0.0):
    """Discrete-time model of the hardware detector: diode -> (R parallel C).

    Each sample: the capacitor first discharges through R (factor exp(-Ts/RC)).
    If the input (minus the diode drop) is higher than the capacitor voltage,
    the diode conducts and charges C up to the input (ideal fast charging).
    """
    decay = np.exp(-1.0 / (fs * R * C))
    vin = (x - v_diode).tolist()
    y = [0.0] * len(vin)
    vc = 0.0
    for n, v in enumerate(vin):
        vc *= decay
        if v > vc:
            vc = v
        y[n] = vc
    return np.asarray(y)


def coherent_detect(x, t, fc=FC, w=W, fs=FS):
    """Synchronous (coherent) detector, used only as a reference for the noise study."""
    return lowpass(2.0 * x * np.cos(2 * np.pi * fc * t), w, fs)


def receive_envelope(r, w=W, fc=FC, fs=FS):
    """Full receiver chain: tuned circuit -> envelope detector -> audio LPF -> DC block."""
    v = bandpass(r, fc - w, fc + w, fs)
    y = lowpass(envelope_ideal(v), w, fs)
    return y - np.mean(y)


# ---------------------------------------------------------------------------
# Measurements
# ---------------------------------------------------------------------------
def output_snr(y, ref):
    """Output SNR of y relative to the clean reference message `ref`.

    y = a*ref + error; the gain a is found by least squares (projection),
    then SNR = signal power / error power. Everything that is not a scaled
    copy of the message (noise AND distortion) counts as error.
    """
    y = y - np.mean(y)
    ref = ref - np.mean(ref)
    a = np.dot(y, ref) / np.dot(ref, ref)
    err = y - a * ref
    return (a**2 * np.mean(ref**2)) / np.mean(err**2)


def output_snr_trials(ys, ref):
    """Output SNR estimated from several independent noisy runs of the SAME message.

    The message gain a is averaged over all runs before it is used. With a
    single short run, the noise that happens to correlate with the message
    makes the estimate of a too large, so the measured SNR can never drop
    below about 1/(W*T) (a measurement floor). Averaging K runs lowers that
    floor by a factor of K.
    """
    ref = ref - np.mean(ref)
    ys = [y - np.mean(y) for y in ys]
    a = np.mean([np.dot(y, ref) / np.dot(ref, ref) for y in ys])
    err = np.mean([np.mean((y - a * ref) ** 2) for y in ys])
    return (a**2 * np.mean(ref**2)) / err


def thd(y, fs, f0, n_harm=10):
    """Total harmonic distortion of a (periodic) tone y with fundamental f0."""
    Y = np.abs(np.fft.rfft(y - np.mean(y)))
    f = np.fft.rfftfreq(y.size, 1.0 / fs)
    amp = lambda fk: Y[np.argmin(np.abs(f - fk))]
    fund = amp(f0)
    harm = np.sqrt(sum(amp(k * f0) ** 2 for k in range(2, n_harm + 1)))
    return harm / fund


def db(x):
    return 10.0 * np.log10(x)
