import numpy as np
import sounddevice as sd
from typing import List, Optional
from vibessynth.audio.oscillator import Oscillator, SineOscillator

class AudioEngine:
    """
    Manages audio playback and mixing of oscillators.
    """
    def __init__(self, sample_rate: float = 44100, block_size: int = 1024):
        self.sample_rate = sample_rate
        self.block_size = block_size
        self.active_oscillators: List[Oscillator] = []
        self.stream: Optional[sd.OutputStream] = None
        self.last_buffer = np.zeros(block_size, dtype=np.float32)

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

    def play_note(self, frequency: float):
        """
        Adds a new SineOscillator at the given frequency.
        """
        # Avoid duplicate oscillators for the same frequency (monophonic per key)
        for osc in self.active_oscillators:
            if osc.frequency == frequency:
                return

        new_osc = SineOscillator(frequency, self.sample_rate)
        self.active_oscillators.append(new_osc)

    def stop_note(self, frequency: float):
        """
        Removes the oscillator with the given frequency.
        """
        self.active_oscillators = [
            osc for osc in self.active_oscillators 
            if osc.frequency != frequency
        ]

    def _audio_callback(self, outdata, frames, time, status):
        """
        Callback for sounddevice to request new audio data.
        """
        if status:
            print(status)
            
        # Initialize buffer with zeros
        mixed_signal = np.zeros(frames, dtype=np.float32)
        
        # Mix samples from all active oscillators
        # We use a copy of the list to avoid modification during iteration issues
        # (though strictly speaking, we should use a lock if accessed from multiple threads)
        active_oscs = list(self.active_oscillators)
        
        if not active_oscs:
             outdata.fill(0)
             return

        for osc in active_oscs:
            mixed_signal += osc.next_samples(frames)
            
        # Simple Limiter / Normalization to prevent clipping
        # Divides by number of oscillators to keep volume in check, 
        # or hard clip to [-1, 1]
        
        # Method 1: Hard Clipping
        # np.clip(mixed_signal, -1.0, 1.0, out=mixed_signal)
        
        # Method 2: Averaging (so volume doesn't explode with chords)
        if len(active_oscs) > 0:
            mixed_signal /= len(active_oscs)
            
        # Store for visualizer (not thread safe but okay for visualization)
        self.last_buffer = mixed_signal

        outdata[:] = mixed_signal.reshape(-1, 1)
