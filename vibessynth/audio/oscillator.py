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

class SquareOscillator(Oscillator):
    """
    Oscillator that generates a square wave.
    """
    def next_samples(self, num_samples: int) -> np.ndarray:
        phase_increment = 2 * np.pi * self.frequency / self.sample_rate
        phases = self.phase + np.arange(num_samples) * phase_increment
        
        # Square wave is just sign of sine
        samples = np.sign(np.sin(phases))
        
        self.phase = (self.phase + num_samples * phase_increment) % (2 * np.pi)
        return samples.astype(np.float32)

class MorphingOscillator(Oscillator):
    """
    Oscillator that can morph between Sine and Square waves.
    """
    def __init__(self, frequency: float, sample_rate: float = 44100, morph: float = 0.0):
        super().__init__(frequency, sample_rate)
        self._morph = morph
        
    @property
    def morph(self):
        return self._morph
        
    @morph.setter
    def morph(self, value):
        self._morph = np.clip(value, 0.0, 1.0)
        
    def next_samples(self, num_samples: int) -> np.ndarray:
        phase_increment = 2 * np.pi * self.frequency / self.sample_rate
        phases = self.phase + np.arange(num_samples) * phase_increment
        
        sine_wave = np.sin(phases)
        # Using a slightly soft square for morphing might be nicer, but let's stick to sign for now to match pure square
        square_wave = np.sign(sine_wave)
        
        # Linear interpolation
        samples = (1.0 - self._morph) * sine_wave + self._morph * square_wave
        
        self.phase = (self.phase + num_samples * phase_increment) % (2 * np.pi)
        return samples.astype(np.float32)

class WaveshapingOscillator(Oscillator):
    """
    Oscillator that uses non-linear waveshaping (tanh) to morph from Sine to Square.
    """
    def __init__(self, frequency: float, sample_rate: float = 44100, morph: float = 0.0):
        super().__init__(frequency, sample_rate)
        self._morph = morph
        
    @property
    def morph(self):
        return self._morph
        
    @morph.setter
    def morph(self, value):
        self._morph = np.clip(value, 0.0, 1.0)
        
    def next_samples(self, num_samples: int) -> np.ndarray:
        phase_increment = 2 * np.pi * self.frequency / self.sample_rate
        phases = self.phase + np.arange(num_samples) * phase_increment
        
        sine_wave = np.sin(phases)
        
        # Waveshaping formula
        # k grows rapidly as m -> 1
        m = self._morph
        k = 1e-6 + 10.0 * (m / (1.0 - m + 1e-6))
        
        # Soft clipping / saturation
        # We normalize because tanh(large) -> 1, but tanh(small) -> small.
        # However, for k -> 0 (m=0), k is small, so tanh(k*sin) approx k*sin. 
        # We need to compensate gain to keep amplitude ~1.0
        # Wait, if k is small (1e-6), tanh(k*x) is very small.
        # We want m=0 -> sine.
        # User formula: k = 1e-6 + ... 
        # Let's check the user's math intention.
        # If m=0, k ~ 1e-6. tanh(1e-6 * sin) ~ 1e-6 * sin. Amplitude is tiny.
        # Maybe we should normalize by tanh(k)? Or use a different formula?
        # "approaches sign(sine) as k increases".
        # If we want constant amplitude, we might divide by tanh(k).
        # But tanh(k) is roughly k for small k.
        # So maybe samples = np.tanh(k * sine_wave) / np.tanh(k).
        # Let's add that normalization to keep volume consistent.
        
        # Avoid division by zero if k is extremely small (though it's >= 1e-6)
        samples = np.tanh(k * sine_wave)
        
        # Normalize
        peak = np.tanh(k) 
        if peak > 1e-9:
            samples /= peak
        
        self.phase = (self.phase + num_samples * phase_increment) % (2 * np.pi)
        return samples.astype(np.float32)

class HarmonicOscillator(Oscillator):
    """
    Oscillator that builds a square wave by adding odd harmonics.
    Morph controls how many harmonics are added (Spectral Morphing).
    """
    def __init__(self, frequency: float, sample_rate: float = 44100, morph: float = 0.0):
        super().__init__(frequency, sample_rate)
        self._morph = morph
        self.max_harmonics = 20 # Enough for decent square, keeps performance ok
        
    @property
    def morph(self):
        return self._morph
        
    @morph.setter
    def morph(self, value):
        self._morph = np.clip(value, 0.0, 1.0)
        
    def next_samples(self, num_samples: int) -> np.ndarray:
        # Generate fundamental phase
        phase_increment = 2 * np.pi * self.frequency / self.sample_rate
        phases = self.phase + np.arange(num_samples) * phase_increment
        
        # Start with fundamental
        samples = np.sin(phases)
        
        # Add harmonics based on morph
        # We want to go from just fundamental (Harmonic 1) to full square (Harmonic 1, 3, 5...)
        # Let's say we have N extra odd harmonics (3, 5, 7...).
        # We map morph 0..1 to covering these.
        
        # Number of additional harmonics to consider
        num_additional = self.max_harmonics - 1
        
        # "Slider" position in the harmonic series
        # scaled_morph goes from 0 to num_additional
        scaled_morph = self._morph * num_additional
        
        for i in range(num_additional):
            harmonic_idx = i + 1 # 0 -> 3rd harmonic, 1 -> 5th... 
            # actually let's use n = 2*k + 1
            # k=1 -> 3rd, k=2 -> 5th
            k = i + 1
            n = 2 * k + 1
            
            # Check if this harmonic should be present
            # If scaled_morph > i, it's fully present (if scaled_morph >= i+1)
            # or partially present (if i < scaled_morph < i+1)
            
            weight = np.clip(scaled_morph - i, 0.0, 1.0)
            
            if weight > 0:
                # Add harmonic: (1/n) * sin(n * phase)
                # Band-limiting check: if freq * n >= sample_rate / 2, skip to avoid aliasing
                if self.frequency * n < self.sample_rate / 2:
                    samples += weight * (1.0/n) * np.sin(phases * n)
        
        # Normalize? 
        # A perfect square wave (infinite harmonics) sums to pi/4 * sign(sin)??? 
        # Actually 4/pi * (sin + 1/3sin...) = square with amplitude 1.
        # So sum of (1/n) series converges to pi/4. 
        # If we just sum sin + 1/3sin, peak is somewhat higher than 1? 
        # Square wave fundamental is 4/pi * sin. So 1.27 * sin.
        # If we strictly sum 1/k, we get approx 0.78 * square?
        # Let's leave it as is, audio engine has a safeguard limiter/clipper.
        
        self.phase = (self.phase + num_samples * phase_increment) % (2 * np.pi)
        return samples.astype(np.float32)
