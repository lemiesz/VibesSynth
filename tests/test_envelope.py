import unittest
import numpy as np
from vibessynth.audio.envelope import ADSREnvelope, EnvelopeState

class TestADSREnvelope(unittest.TestCase):
    def test_state_transitions(self):
        sample_rate = 1000
        # A=0.1s (100 samples), D=0.1s, S=0.5, R=0.1s
        env = ADSREnvelope(0.1, 0.1, 0.5, 0.1, sample_rate)
        
        # Initial state
        self.assertEqual(env.state, EnvelopeState.IDLE)
        
        # Trigger attack
        env.trigger_attack()
        self.assertEqual(env.state, EnvelopeState.ATTACK)
        
        # Process 50 samples (halfway through attack)
        samples = env.next_samples(50)
        self.assertAlmostEqual(env.current_value, 0.5, delta=0.01)
        
        # Process another 50 samples (finish attack, transition to Decay)
        samples = env.next_samples(50)
        self.assertAlmostEqual(env.current_value, 1.0, delta=0.01)
        self.assertEqual(env.state, EnvelopeState.DECAY)
        
        # Process 100 samples (finish decay, transition to Sustain)
        samples = env.next_samples(100)
        self.assertAlmostEqual(env.current_value, 0.5, delta=0.01)
        self.assertEqual(env.state, EnvelopeState.SUSTAIN)
        
        # Sustain holds
        samples = env.next_samples(100)
        self.assertAlmostEqual(env.current_value, 0.5, delta=0.01)
        
        # Release
        env.trigger_release()
        self.assertEqual(env.state, EnvelopeState.RELEASE)
        
        # Process 100 samples (finish release)
        samples = env.next_samples(100)
        self.assertAlmostEqual(env.current_value, 0.0, delta=0.01)
        self.assertEqual(env.state, EnvelopeState.IDLE)

if __name__ == '__main__':
    unittest.main()
