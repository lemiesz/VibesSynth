from PyQt6.QtWidgets import QMainWindow, QVBoxLayout, QHBoxLayout, QWidget
from vibessynth.audio.engine import AudioEngine
from PyQt6.QtCore import QTimer, Qt
from vibessynth.visualizer.spectrum import SpectrumVisualizer
from vibessynth.visualizer.oscilloscope import OscilloscopeVisualizer
from vibessynth.ui.keyboard import KeyboardWidget
from vibessynth.ui.controls import SynthControlWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VibesSynth")
        self.setGeometry(100, 100, 800, 600)
        
        # Initialize Audio Engine
        self.audio_engine = AudioEngine()
        self.audio_engine.start()

        # Central Widget and Layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # Top Section: Visualizer (Takes up most space)
        # We want to stack two visualizers vertically
        visualizer_layout = QVBoxLayout()
        main_layout.addLayout(visualizer_layout, stretch=1)

        self.spectrum_visualizer = SpectrumVisualizer()
        visualizer_layout.addWidget(self.spectrum_visualizer)
        
        self.oscilloscope_visualizer = OscilloscopeVisualizer()
        visualizer_layout.addWidget(self.oscilloscope_visualizer)

        # Bottom Section: Keyboard and ADSR
        bottom_layout = QHBoxLayout()
        main_layout.addLayout(bottom_layout)

        # Bottom Left: Virtual Keyboard
        self.keyboard = KeyboardWidget()
        bottom_layout.addWidget(self.keyboard)
        
        # Bottom Right: Synth Controls (ADSR + Oscillator)
        self.synth_controls = SynthControlWidget()
        # self.synth_controls.setFixedWidth(200) # Optional: constrain width
        bottom_layout.addWidget(self.synth_controls)
        
        # Connect Signals
        self.synth_controls.adsr_changed.connect(self.audio_engine.set_adsr)
        self.synth_controls.oscillator_type_changed.connect(self.audio_engine.set_oscillator_type)
        self.synth_controls.morph_amount_changed.connect(self.audio_engine.set_morph_amount)

        # Connect Keyboard to Audio Engine
        self.keyboard.note_on.connect(self.audio_engine.play_note)
        self.keyboard.note_off.connect(self.audio_engine.stop_note)
        
        # Timer to update visualizer
        self.timer = QTimer()
        self.timer.setInterval(30) # ~30 FPS
        self.timer.timeout.connect(self.update_visualizer)
        self.timer.start()
        
        # Key Mapping for Computer Keyboard
        # Naturals: A S D F G H J K L ; '
        # Accidentals: W E T Y U O P (mapped to match spacing somewhat)
        # We'll map to C4 onwards
        self.key_mapping = {
            # Naturals
            Qt.Key.Key_A: 261.63, # C4
            Qt.Key.Key_S: 293.66, # D4
            Qt.Key.Key_D: 329.63, # E4
            Qt.Key.Key_F: 349.23, # F4
            Qt.Key.Key_G: 392.00, # G4
            Qt.Key.Key_H: 440.00, # A4
            Qt.Key.Key_J: 493.88, # B4
            Qt.Key.Key_K: 523.25, # C5
            Qt.Key.Key_L: 587.33, # D5
            Qt.Key.Key_Semicolon: 659.25, # E5
            Qt.Key.Key_Apostrophe: 698.46, # F5
            
            # Accidentals
            Qt.Key.Key_W: 277.18, # C#4
            Qt.Key.Key_E: 311.13, # D#4
            Qt.Key.Key_T: 369.99, # F#4
            Qt.Key.Key_Y: 415.30, # G#4
            Qt.Key.Key_U: 466.16, # A#4
            Qt.Key.Key_O: 554.37, # C#5
            Qt.Key.Key_P: 622.25, # D#5
        }
        
        self.active_keys = set()
        
    def keyPressEvent(self, event):
        if event.isAutoRepeat():
            return
            
        key = event.key()
        if key in self.key_mapping:
            freq = self.key_mapping[key]
            if key not in self.active_keys:
                self.audio_engine.play_note(freq)
                self.active_keys.add(key)
                
                # Visual feedback
                self.keyboard.set_key_active(freq, True)
        else:
            super().keyPressEvent(event)
            
    def keyReleaseEvent(self, event):
        if event.isAutoRepeat():
            return
            
        key = event.key()
        if key in self.key_mapping:
            freq = self.key_mapping[key]
            if key in self.active_keys:
                self.audio_engine.stop_note(freq)
                self.active_keys.remove(key)
                
                # Visual feedback
                self.keyboard.set_key_active(freq, False)
        else:
            super().keyReleaseEvent(event)

    def update_visualizer(self):
        # We need a way to get the last buffer from the engine.
        # This requires updating the AudioEngine to expose it.
        # For now, we'll access a property we're about to add to AudioEngine.
        if hasattr(self.audio_engine, 'last_buffer'):
            self.spectrum_visualizer.update_plot(self.audio_engine.last_buffer)
            self.oscilloscope_visualizer.update_plot(self.audio_engine.last_buffer)

    def closeEvent(self, event):
        """Clean up audio stream on close."""
        self.audio_engine.stop()
        super().closeEvent(event)
