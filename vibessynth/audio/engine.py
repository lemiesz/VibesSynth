import numpy as np
import sounddevice as sd
from typing import List, Optional
from vibessynth.audio.oscillator import Oscillator, SineOscillator, SquareOscillator, MorphingOscillator, WaveshapingOscillator, HarmonicOscillator, EvenHarmonicOscillator, FibonacciOscillator
from vibessynth.audio.voice import Voice
from vibessynth.audio.envelope import ADSREnvelope

class AudioEngine:
    """
    Manages audio playback and mixing of voices.
    """
    def __init__(self, sample_rate: float = 44100, block_size: int = 1024):
        self.sample_rate = sample_rate
        self.block_size = block_size
        self.active_voices: List[Voice] = []
        self.stream: Optional[sd.OutputStream] = None
        self.last_buffer = np.zeros(block_size, dtype=np.float32)
        
        self.oscillator_type = "sine"
        self.morph_amount = 0.0
        
        # Default ADSR parameters
        self.adsr = {
            'attack': 0.1,
            'decay': 0.2,
            'sustain': 0.7,
            'release': 0.5
        }

    def start(self):
        """Starts the audio stream."""
        self.stream = sd.OutputStream(
            samplerate=self.sample_rate,
            channels=1,
            blocksize=self.block_size,
            callback=self._audio_callback
        )
        self.stream.start()

    def stop(self):
        """Stops the audio stream."""
        if self.stream:
            self.stream.stop()
            self.stream.close()
            
    def set_adsr(self, attack: float, decay: float, sustain: float, release: float):
        """Updates the global ADSR parameters for new notes."""
        self.adsr['attack'] = attack
        self.adsr['decay'] = decay
        self.adsr['sustain'] = sustain
        self.adsr['release'] = release

    def set_oscillator_type(self, osc_type: str):
        """Sets the oscillator type for new notes."""
        # Normalize keys to match UI or internal logic
        # Valid: sine, square, morph, waveshaping, harmonic, even_harmonic, fibonacci
        self.oscillator_type = osc_type

    def set_morph_amount(self, amount: float):
        """Sets the morph amount (0.0 - 1.0). Updates active voices if applicable."""
        self.morph_amount = np.clip(amount, 0.0, 1.0)
        
        # Update active morphing oscillators in real-time
        for voice in self.active_voices:
            # Check if oscillator has a 'morph' property
            if hasattr(voice.oscillator, 'morph'):
                 voice.oscillator.morph = self.morph_amount

    def play_note(self, frequency: float):
        """
        Trigger a new voice at the given frequency.
        """
        # Strict Retrigger: Stop any existing voice with the same frequency
        # We iterate backwards or create a new list to safely modify
        self.active_voices = [v for v in self.active_voices if v.frequency != frequency]

        if self.oscillator_type == "square":
            osc = SquareOscillator(frequency, self.sample_rate)
        elif self.oscillator_type == "morph":
            osc = MorphingOscillator(frequency, self.sample_rate, self.morph_amount)
        elif self.oscillator_type == "waveshaping":
            osc = WaveshapingOscillator(frequency, self.sample_rate, self.morph_amount)
        elif self.oscillator_type == "harmonic":
            osc = HarmonicOscillator(frequency, self.sample_rate, self.morph_amount)
        elif self.oscillator_type == "even_harmonic":
            osc = EvenHarmonicOscillator(frequency, self.sample_rate, self.morph_amount)
        elif self.oscillator_type == "fibonacci":
            osc = FibonacciOscillator(frequency, self.sample_rate, self.morph_amount)
        else:
            osc = SineOscillator(frequency, self.sample_rate)

        env = ADSREnvelope(
            attack=self.adsr['attack'],
            decay=self.adsr['decay'],
            sustain_level=self.adsr['sustain'],
            release=self.adsr['release'],
            sample_rate=self.sample_rate
        )
        
        new_voice = Voice(osc, env)
        self.active_voices.append(new_voice)

    def stop_note(self, frequency: float):
        """
        Trigger release for voices with the given frequency.
        """
        for voice in self.active_voices:
            if voice.frequency == frequency:
                voice.trigger_release()

    def _audio_callback(self, outdata, frames, time, status):
        """
        Callback for sounddevice to request new audio data.
        """
        if status:
            print(status)
            
        # Initialize buffer with zeros
        mixed_signal = np.zeros(frames, dtype=np.float32)
        
        # Mix samples from all active voices
        # We work on a copy/snapshot of the list for this block
        current_voices = list(self.active_voices)
        
        if not current_voices:
             outdata.fill(0)
             # Also clear the visualizer buffer if idle, or keep last?
             # Let's clear it to show silence
             self.last_buffer.fill(0)
             return

        for voice in current_voices:
            try:
                samples = voice.get_samples(frames)
                mixed_signal += samples
            except Exception as e:
                print(f"Error generating samples for voice: {e}")

        # Simple Limiter / Normalization
        # With polyphony and envelopes, amplitude can sum up > 1.0 quickly.
        # Soft clipping or dividing by a safe number.
        # Let's use a tanh soft clipper for a more musical distortion if we clip
        # mixed_signal = np.tanh(mixed_signal) 
        
        # Or just simple scaling if many voices
        if len(current_voices) > 0:
            # simple heuristic to avoid massive clipping
            scale_factor = 1.0 / (1.0 + np.sqrt(len(current_voices)) * 0.5)
            mixed_signal *= scale_factor
            
        # Hard clip final output to valid range
        np.clip(mixed_signal, -1.0, 1.0, out=mixed_signal)

        # Store for visualizer
        self.last_buffer = mixed_signal

        outdata[:] = mixed_signal.reshape(-1, 1)
        
        # Cleanup inactive voices (those that finished release)
        # We modify the main list here. 
        # Ideally this should be thread-safe but for this simple app it's often okay.
        self.active_voices = [v for v in self.active_voices if v.is_active]
