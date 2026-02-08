import numpy as np
from enum import Enum, auto

class EnvelopeState(Enum):
    IDLE = auto()
    ATTACK = auto()
    DECAY = auto()
    SUSTAIN = auto()
    RELEASE = auto()

class ADSREnvelope:
    def __init__(self, attack: float, decay: float, sustain_level: float, release: float, sample_rate: float = 44100):
        """
        initializes the ADSR envelope.
        
        Args:
            attack: Attack time in seconds.
            decay: Decay time in seconds.
            sustain_level: Sustain level (0.0 to 1.0).
            release: Release time in seconds.
            sample_rate: Audio sample rate.
        """
        self.attack = max(0.001, attack)
        self.decay = max(0.001, decay)
        self.sustain_level = np.clip(sustain_level, 0.0, 1.0)
        self.release = max(0.001, release)
        self.sample_rate = sample_rate
        
        self.state = EnvelopeState.IDLE
        self.current_value = 0.0
        
    def trigger_attack(self):
        """Starts the attack phase."""
        self.state = EnvelopeState.ATTACK
        
    def trigger_release(self):
        """Starts the release phase."""
        self.state = EnvelopeState.RELEASE

    def next_samples(self, num_samples: int) -> np.ndarray:
        """
        Generates the next batch of envelope values.
        
        This handles state transitions within the block.
        """
        buffer = np.empty(num_samples, dtype=np.float32)
        
        start_idx = 0
        while start_idx < num_samples:
            remaining_samples = num_samples - start_idx
            
            if self.state == EnvelopeState.IDLE:
                buffer[start_idx:] = 0.0
                self.current_value = 0.0
                break
                
            elif self.state == EnvelopeState.ATTACK:
                # Target is 1.0
                # Calculate increment per sample
                # We want to go from current_value to 1.0 in (1.0 - current_value) * attack_duration? No.
                # Linear attack: value += 1.0 / (attack_samples)
                attack_samples = self.attack * self.sample_rate
                step = 1.0 / attack_samples
                
                # How many samples until we reach 1.0?
                needed_to_finish = int((1.0 - self.current_value) / step) if step > 0 else 0
                
                count = min(remaining_samples, needed_to_finish + 1) # +1 to ensure we hit or pass 1.0
                
                # Generate ramp
                end_value = self.current_value + step * count
                # If we are finishing attack, clamp to 1.0
                if count > needed_to_finish:
                     end_value = 1.0
                     
                buffer[start_idx : start_idx + count] = np.linspace(
                    self.current_value, end_value, count, endpoint=False
                ) + step # linspace start is inclusive, but we want next step. Actually easier to just do simple arithmetic.
                
                # Let's use linspace from current (exclusive) to target
                # A safer way:
                vals = self.current_value + step * np.arange(1, count + 1)
                if count > needed_to_finish:
                    vals[-1] = 1.0 # force exact 1.0 at end
                    
                buffer[start_idx : start_idx + count] = vals
                self.current_value = vals[-1]
                start_idx += count
                
                if self.current_value >= 1.0:
                    self.current_value = 1.0
                    self.state = EnvelopeState.DECAY
                    
            elif self.state == EnvelopeState.DECAY:
                # Target is sustain_level
                # Linear decay
                decay_samples = self.decay * self.sample_rate
                step = (self.sustain_level - 1.0) / decay_samples # negative step
                
                # current value should be 1.0 (or close)
                # target is sustain_level
                # dist = current - sustain
                # samples = dist / abs(step)
                
                dist = self.current_value - self.sustain_level
                needed_to_finish = int(dist / abs(step)) if abs(step) > 0 else 0
                
                count = min(remaining_samples, needed_to_finish + 1)
                
                vals = self.current_value + step * np.arange(1, count + 1)
                
                # Clamp if we passed sustain level
                if step < 0 and count > needed_to_finish:
                     vals[-1] = self.sustain_level
                
                buffer[start_idx : start_idx + count] = vals
                self.current_value = vals[-1]
                start_idx += count
                
                if self.current_value <= self.sustain_level:
                    self.current_value = self.sustain_level
                    self.state = EnvelopeState.SUSTAIN
                    
            elif self.state == EnvelopeState.SUSTAIN:
                buffer[start_idx:] = self.current_value
                break
                
            elif self.state == EnvelopeState.RELEASE:
                # Target is 0.0
                # Linear release
                release_samples = self.release * self.sample_rate
                step = (0.0 - self.current_value) / release_samples if release_samples > 0 else -self.current_value
                # step is based on initial release value? 
                # Usually release time is defined as time from 1.0 to 0.0 or from SUSTAIN to 0.0?
                # Standard synthesis: Release is time to drop from 1.0 to 0.0. 
                # So step should be fixed: -1.0 / release_samples.
                
                fixed_step = -1.0 / release_samples
                
                # However, if we are at 0.5, and release is 1s, we should reach 0 in 0.5s.
                
                needed_to_finish = int(self.current_value / abs(fixed_step)) if abs(fixed_step) > 0 else 0
                count = min(remaining_samples, needed_to_finish + 1)
                
                vals = self.current_value + fixed_step * np.arange(1, count + 1)
                
                if count > needed_to_finish:
                    vals[-1] = 0.0
                
                # Clamp to 0
                vals = np.maximum(vals, 0.0)
                
                buffer[start_idx : start_idx + count] = vals
                self.current_value = vals[-1]
                start_idx += count
                
                if self.current_value <= 0.0:
                    self.current_value = 0.0
                    self.state = EnvelopeState.IDLE
        
        return buffer
