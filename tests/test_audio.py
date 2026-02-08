import pytest
import numpy as np
from vibessynth.audio.oscillator import SineOscillator

def test_sine_oscillator_initialization():
    osc = SineOscillator(frequency=440.0, sample_rate=44100)
    assert osc.frequency == 440.0
    assert osc.sample_rate == 44100
    assert osc.phase == 0.0

def test_sine_wave_generation_shape():
    """Verify that next_samples returns correct array shape and type."""
    osc = SineOscillator(frequency=440.0)
    try:
        samples = osc.next_samples(1024)
        assert isinstance(samples, np.ndarray)
        assert samples.shape == (1024,)
        assert samples.dtype == np.float64 or samples.dtype == np.float32
    except NotImplementedError:
        pytest.fail("SineOscillator.next_samples is not implemented yet")

def test_sine_wave_values():
    """Verify that generated samples are within [-1, 1] range."""
    osc = SineOscillator(frequency=440.0)
    try:
        samples = osc.next_samples(1024)
        assert np.all(samples >= -1.0)
        assert np.all(samples <= 1.0)
    except NotImplementedError:
        pytest.fail("SineOscillator.next_samples is not implemented yet")

def test_sine_wave_frequency():
    """
    Verify the frequency of the generated wave.
    We generate 1 second of audio and check the number of zero crossings or standard deviation.
    A simpler check for now is ensuring it's not all zeros (silence).
    """
    osc = SineOscillator(frequency=440.0)
    try:
        samples = osc.next_samples(44100) # 1 second
        assert not np.allclose(samples, 0), "Oscillator generated silence"
        # Check continuity (dummy check for now)
        samples2 = osc.next_samples(100)
        # In a real test we'd check phase continuity
    except NotImplementedError:
        pytest.fail("SineOscillator.next_samples is not implemented yet")
