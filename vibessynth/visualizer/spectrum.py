import numpy as np
from PyQt6.QtWidgets import QWidget
import pyqtgraph as pg

class SpectrumVisualizer(QWidget):
    """
    Displays the frequency spectrum of the audio signal.
    """
    def __init__(self, sample_rate: float = 44100):
        super().__init__()
        self.sample_rate = sample_rate
        self.init_ui()

    def init_ui(self):
        # Create a layout and add a PlotWidget
        # We need a layout handler for this widget
        from PyQt6.QtWidgets import QVBoxLayout
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        # GraphicsLayoutWidget is a QGraphicsView
        self.glw = pg.GraphicsLayoutWidget()
        main_layout.addWidget(self.glw)
        
        self.plot_item = self.glw.addPlot(title="Frequency Spectrum")
        self.plot_item.setLabel('left', 'Magnitude', units='dB')
        self.plot_item.setLabel('bottom', 'Frequency', units='Hz')
        self.plot_item.setLogMode(x=True, y=False)
        self.plot_curve = self.plot_item.plot()

    def update_plot(self, audio_data: np.ndarray):
        """
        Calculates FFT of the audio data and updates the plot.
        
        Args:
           audio_data: Numpy array of audio samples.
        """
        freqs, mags = self.calculate_fft(audio_data)
        self.plot_curve.setData(freqs, mags)

    def calculate_fft(self, audio_data: np.ndarray):
        """
        Helper method to calculate FFT magnitudes and frequencies.
        """
        if len(audio_data) == 0:
            return np.array([]), np.array([])

        # 1. Apply window function (Hanning) to reduce spectral leakage
        window = np.hanning(len(audio_data))
        windowed_data = audio_data * window
        
        # 2. Compute FFT (real input)
        fft_result = np.fft.rfft(windowed_data)
        
        # 3. Compute magnitude spectrum
        magnitude = np.abs(fft_result)
        
        # Normalize (optional, better for display)
        # Avoid division by zero
        magnitude = magnitude / len(audio_data)
        
        # Convert to dB (optional, matches standard analyzers)
        # magnitude_db = 20 * np.log10(magnitude + 1e-9)

        # 4. Map frequency bins to Hz
        frequencies = np.fft.rfftfreq(len(audio_data), d=1/self.sample_rate)
        
        return frequencies, magnitude
