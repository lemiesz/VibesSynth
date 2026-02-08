from PyQt6.QtWidgets import QMainWindow, QVBoxLayout, QWidget
from vibessynth.audio.engine import AudioEngine
from PyQt6.QtCore import QTimer
from vibessynth.visualizer.spectrum import SpectrumVisualizer
from vibessynth.ui.keyboard import KeyboardWidget
from vibessynth.ui.controls import ADSRControlWidget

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
        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # Visualizer
        self.visualizer = SpectrumVisualizer()
        layout.addWidget(self.visualizer)

        # ADSR Controls
        self.adsr_controls = ADSRControlWidget()
        layout.addWidget(self.adsr_controls)
        self.adsr_controls.adsr_changed.connect(self.audio_engine.set_adsr)

        # Keyboard
        self.keyboard = KeyboardWidget()
        layout.addWidget(self.keyboard)


        # Connect Keyboard to Audio Engine
        self.keyboard.note_on.connect(self.audio_engine.play_note)
        self.keyboard.note_off.connect(self.audio_engine.stop_note)
        
        # Timer to update visualizer
        self.timer = QTimer()
        self.timer.setInterval(30) # ~30 FPS
        self.timer.timeout.connect(self.update_visualizer)
        self.timer.start()

    def update_visualizer(self):
        # We need a way to get the last buffer from the engine.
        # This requires updating the AudioEngine to expose it.
        # For now, we'll access a property we're about to add to AudioEngine.
        if hasattr(self.audio_engine, 'last_buffer'):
            self.visualizer.update_plot(self.audio_engine.last_buffer)

    def closeEvent(self, event):
        """Clean up audio stream on close."""
        self.audio_engine.stop()
        super().closeEvent(event)
