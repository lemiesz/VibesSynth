import pytest
import numpy as np
from vibessynth.visualizer.spectrum import SpectrumVisualizer

def test_fft_calculation_peak():
    """
    Verify that calculate_fft correctly identifies the peak frequency of a sine wave.
    """
    sample_rate = 44100
    viz = SpectrumVisualizer(sample_rate=sample_rate)
    
    # Generate a pure sine wave at 1000 Hz
    duration = 0.1 # seconds
    t = np.linspace(0, duration, int(sample_rate * duration))
    freq = 1000.0
    signal = np.sin(2 * np.pi * freq * t)
    
    try:
        frequencies, magnitudes = viz.calculate_fft(signal)
        
        # Find the frequency with maximum magnitude
        peak_idx = np.argmax(magnitudes)
        peak_freq = frequencies[peak_idx]
        
        # Assert within a reasonable tolerance (bin resolution)
        assert np.isclose(peak_freq, freq, atol=20.0)
    except NotImplementedError:
        pytest.fail("SpectrumVisualizer.calculate_fft is not implemented yet")

def test_fft_output_shapes():
    """Verify that FFT returns arrays of correct size for plotting."""
    viz = SpectrumVisualizer()
    signal = np.zeros(1024) # 1024 samples
    
    try:
        freqs, mags = viz.calculate_fft(signal)
        assert len(freqs) == len(mags)
        # For rfft, size is n/2 + 1
        assert len(freqs) == 1024 // 2 + 1
    except NotImplementedError:
        pytest.fail("SpectrumVisualizer.calculate_fft is not implemented yet")
