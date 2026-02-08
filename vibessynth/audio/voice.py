import numpy as np
from vibessynth.audio.oscillator import Oscillator
from vibessynth.audio.envelope import ADSREnvelope, EnvelopeState

class Voice:
    """
    Represents a single voice in the synthesizer.
    Combines an Oscillator and an Envelope.
    """
    def __init__(self, oscillator: Oscillator, envelope: ADSREnvelope):
        self.oscillator = oscillator
        self.envelope = envelope
        self.envelope.trigger_attack()
        
    @property
    def is_active(self) -> bool:
        """Returns True if the voice is still sounding (envelope not IDLE)."""
        return self.envelope.state != EnvelopeState.IDLE
        
    @property
    def frequency(self) -> float:
        return self.oscillator.frequency
        
    def trigger_release(self):
        """Starts the release phase of the envelope."""
        self.envelope.trigger_release()
        
    def get_samples(self, num_samples: int) -> np.ndarray:
        """
        Generates the next batch of audio samples for this voice.
        Applies the envelope to the oscillator output.
        """
        # Get raw audio from oscillator
        raw_samples = self.oscillator.next_samples(num_samples)
        
        # Get envelope values
        env_samples = self.envelope.next_samples(num_samples)
        
        # Apply envelope
        return raw_samples * env_samples
