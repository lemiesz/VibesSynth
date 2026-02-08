import numpy as np
from PyQt6.QtWidgets import QWidget, QVBoxLayout
import pyqtgraph as pg

class OscilloscopeVisualizer(QWidget):
    """
    Displays the audio waveform in the time domain.
    """
    def __init__(self, sample_rate: float = 44100):
        super().__init__()
        self.sample_rate = sample_rate
        self.init_ui()

    def init_ui(self):
        # Create a layout
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        # GraphicsLayoutWidget
        self.glw = pg.GraphicsLayoutWidget()
        main_layout.addWidget(self.glw)
        
        self.plot_item = self.glw.addPlot(title="Oscilloscope")
        self.plot_item.setLabel('left', 'Amplitude')
        self.plot_item.setLabel('bottom', 'Time', units='s')
        self.plot_item.setYRange(-1.1, 1.1)  # Fixed range for audio
        
        # Fixed viewport: e.g., show 20ms of audio (~882 samples at 44.1k)
        # This ensures we have a consistent time window
        self.viewport_samples = 882 
        self.plot_item.setXRange(0, self.viewport_samples / self.sample_rate)
        
        self.plot_curve = self.plot_item.plot(pen='y') # Yellow pen for contrast

    def update_plot(self, audio_data: np.ndarray):
        """
        Updates the plot with time-domain audio data.
        
        Args:
           audio_data: Numpy array of audio samples.
        """
        if len(audio_data) < self.viewport_samples:
            # Buffer too small to fill viewport, just plot what we have or clear
            return

        # Trigger logic
        # Search range: we need enough data left to fill the viewport
        search_end = len(audio_data) - self.viewport_samples
        
        start_index = 0
        found_trigger = False
        
        # Simple rising edge trigger
        # We also want to step a bit to avoid triggering on noise if we were doing real audio
        # But for synth, simple checks are usually fast enough
        for i in range(search_end):
            if audio_data[i] <= 0 and audio_data[i+1] > 0:
                start_index = i
                found_trigger = True
                break
        
        # Extract fixed-size window
        # If no trigger found, we just show from index 0 (rolling display)
        display_data = audio_data[start_index : start_index + self.viewport_samples]

        # Create time axis
        t = np.linspace(0, self.viewport_samples / self.sample_rate, self.viewport_samples)
        self.plot_curve.setData(t, display_data)
