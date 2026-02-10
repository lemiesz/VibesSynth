import numpy as np
import pytest
from vibessynth.audio.oscillator import SquareOscillator, MorphingOscillator, SineOscillator, WaveshapingOscillator, HarmonicOscillator, EvenHarmonicOscillator, FibonacciOscillator
from vibessynth.audio.engine import AudioEngine
from vibessynth.ui.controls import SynthControlWidget
from PyQt6.QtWidgets import QApplication

def test_square_oscillator():
    osc = SquareOscillator(frequency=1.0, sample_rate=100.0)
    samples = osc.next_samples(100)
    # Square wave should be -1 or 1 (mostly). np.sign(0) is 0, so we allow that.
    # Check that we have values close to -1, 0, or 1
    assert np.all(np.isin(samples, [-1.0, 0.0, 1.0]))
    # Check it oscillates
    assert np.any(samples > 0)
    assert np.any(samples < 0)

def test_morphing_oscillator_sine():
    osc = MorphingOscillator(frequency=1.0, sample_rate=100.0, morph=0.0)
    samples = osc.next_samples(100)
    ref_osc = SineOscillator(frequency=1.0, sample_rate=100.0)
    ref_samples = ref_osc.next_samples(100)
    np.testing.assert_allclose(samples, ref_samples, atol=1e-6)

def test_morphing_oscillator_square():
    osc = MorphingOscillator(frequency=1.0, sample_rate=100.0, morph=1.0)
    samples = osc.next_samples(100)
    ref_osc = SquareOscillator(frequency=1.0, sample_rate=100.0)
    ref_samples = ref_osc.next_samples(100)
    np.testing.assert_allclose(samples, ref_samples, atol=1e-6)

def test_waveshaping_oscillator():
    # m=0 -> approx sine
    osc = WaveshapingOscillator(frequency=1.0, sample_rate=100.0, morph=0.0)
    samples = osc.next_samples(100)
    # Should be close to sine, amplitude might be slightly normalized but shape is sine.
    # Just check it's not square or zero.
    assert np.max(np.abs(samples)) > 0.5
    
    # m=1 -> approx square (hard clipping)
    osc_sq = WaveshapingOscillator(frequency=1.0, sample_rate=100.0, morph=1.0)
    samples_sq = osc_sq.next_samples(100)
    # Should be pushed towards -1 and 1
    # Check if mean absolute value is high (close to 1)
    assert np.mean(np.abs(samples_sq)) > 0.9

def test_harmonic_oscillator():
    # m=0 -> fundamental only (sine)
    osc = HarmonicOscillator(frequency=1.0, sample_rate=100.0, morph=0.0)
    samples = osc.next_samples(100)
    ref = SineOscillator(frequency=1.0, sample_rate=100.0)
    ref_samples = ref.next_samples(100)
    np.testing.assert_allclose(samples, ref_samples, atol=1e-6)
    
    # m=1 -> Many harmonics
    osc_full = HarmonicOscillator(frequency=1.0, sample_rate=100.0, morph=1.0)
    samples_full = osc_full.next_samples(100)
    # Check it's different from sine
    assert not np.allclose(samples_full, ref_samples, atol=0.1)

def test_even_harmonic_oscillator():
    # m=0 -> fundamental only (sine)
    osc = EvenHarmonicOscillator(frequency=1.0, sample_rate=100.0, morph=0.0)
    samples = osc.next_samples(100)
    ref = SineOscillator(frequency=1.0, sample_rate=100.0)
    ref_samples = ref.next_samples(100)
    np.testing.assert_allclose(samples, ref_samples, atol=1e-6)
    
    # m=1 -> Many harmonics
    # Should include 2nd harmonic (f=2.0)
    osc_full = EvenHarmonicOscillator(frequency=1.0, sample_rate=100.0, morph=1.0)
    samples_full = osc_full.next_samples(100)
    
    # Simple check: samples should be different from sine
    assert not np.allclose(samples_full, ref_samples, atol=0.1)

def test_fibonacci_oscillator():
    # m=0 -> fundamental only (sine)
    osc = FibonacciOscillator(frequency=1.0, sample_rate=100.0, morph=0.0)
    samples = osc.next_samples(100)
    ref = SineOscillator(frequency=1.0, sample_rate=100.0)
    ref_samples = ref.next_samples(100)
    np.testing.assert_allclose(samples, ref_samples, atol=1e-6)
    
    # m=1 -> Many harmonics (1, 2, 3, 5, 8...)
    osc_full = FibonacciOscillator(frequency=1.0, sample_rate=100.0, morph=1.0)
    samples_full = osc_full.next_samples(100)
    
    # Check it's different from sine
    assert not np.allclose(samples_full, ref_samples, atol=0.1)

def test_audio_engine_new_types():
    engine = AudioEngine(sample_rate=100, block_size=10)
    
    # Waveshaping
    engine.set_oscillator_type("waveshaping")
    engine.play_note(1.0)
    assert isinstance(engine.active_voices[-1].oscillator, WaveshapingOscillator)
    
    # Harmonic
    engine.set_oscillator_type("harmonic")
    engine.play_note(2.0)
    assert isinstance(engine.active_voices[-1].oscillator, HarmonicOscillator)
    
def test_ui_morph_visibility(qtbot):
    if not QApplication.instance():
        app = QApplication([])
    
    widget = SynthControlWidget()
    qtbot.addWidget(widget)
    
    # "Sine" -> Disabled
    widget.osc_type_combo.setCurrentText("Sine")
    assert widget.morph_slider.isEnabled() == False
    
    # "Morph" -> Enabled
    widget.osc_type_combo.setCurrentText("Morph")
    assert widget.morph_slider.isEnabled() == True

    # "Waveshaping" -> Enabled
    widget.osc_type_combo.setCurrentText("Waveshaping")
    # Need to wait for signal processing? 
    # Usually Qt signals are synchronous in single thread but ComboBox might be async?
    # Direct check should work if slots are connected directly.
    assert widget.morph_slider.isEnabled() == True
    
    # "Harmonic" -> Enabled
    widget.osc_type_combo.setCurrentText("Harmonic")
    assert widget.morph_slider.isEnabled() == True
    
    # "Square" -> Disabled
    widget.osc_type_combo.setCurrentText("Square")
    assert widget.morph_slider.isEnabled() == False
