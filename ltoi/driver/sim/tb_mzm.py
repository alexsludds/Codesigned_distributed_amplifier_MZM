"""Receiver filter used by tdecq.py."""
import numpy as np; from scipy.signal import bessel
def bessel4(fbw):
    """two (w0, Q) sections of a 4th-order Bessel low-pass, -3 dB at fbw"""
    _, p, _ = bessel(4, 2*np.pi*fbw, analog=True, norm="mag", output="zpk"); p = p[p.imag > 0]; return [(abs(q), abs(q)/(-2*q.real)) for q in p]
