from abc import ABC, abstractmethod
import numpy as np

class Oscillator(ABC):
    """
    Abstract base class for all oscillators.
    """
    def __init__(self, frequency: float, sample_rate: float = 44100):
        self.frequency = frequency
        self.sample_rate = sample_rate
        self.phase = 0.0

    @abstractmethod
    def next_samples(self, num_samples: int) -> np.ndarray:
        """
        Generate the next batch of audio samples.
        
        Args:
            num_samples: The number of samples to generate.
            
        Returns:
            A numpy array of float32 samples between -1.0 and 1.0.
        """
        pass

class SineOscillator(Oscillator):
    """
    Oscillator that generates a sine wave.
    """
    def next_samples(self, num_samples: int) -> np.ndarray:
        """
        Generates the next batch of audio samples.
        """
        # Create a time array for the current chunk
        # t = np.arange(num_samples) / self.sample_rate
        # We need to maintain phase continuity, so we can't just use 0..num_samples every time.
        # Instead, we calculate the phase increment per sample.
        
        phase_increment = 2 * np.pi * self.frequency / self.sample_rate
        
        # Calculate phases for this block: current_phase + (0..N-1) * increment
        phases = self.phase + np.arange(num_samples) * phase_increment
        
        # Generate sine wave
        samples = np.sin(phases)
        
        # Update internal phase for the next block, wrapping to keep it small
        self.phase = (self.phase + num_samples * phase_increment) % (2 * np.pi)
        
        return samples.astype(np.float32)
