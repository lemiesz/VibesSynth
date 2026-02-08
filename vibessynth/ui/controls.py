from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSlider
from PyQt6.QtCore import Qt, pyqtSignal

class ADSRControlWidget(QWidget):
    """
    Widget with sliders to control ADSR envelope parameters.
    """
    # Signal emits (attack, decay, sustain, release)
    # A, D, R in seconds. S in 0-1 range.
    adsr_changed = pyqtSignal(float, float, float, float)

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout()
        self.setLayout(main_layout)
        
        self.sliders = {}
        
        # Parameters: Name, Min, Max, Default, Scale Factor (to convert to float)
        # Attack: 0-2s
        # Decay: 0-2s
        # Sustain: 0-1.0
        # Release: 0-5s
        params = [
            ("Attack", 0, 2000, 100, 1000.0), 
            ("Decay", 0, 2000, 200, 1000.0),
            ("Sustain", 0, 100, 70, 100.0),
            ("Release", 0, 5000, 500, 1000.0)
        ]
        
        for label, min_v, max_v, def_v, scale in params:
            v_layout = QVBoxLayout()
            lbl = QLabel(label)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            v_layout.addWidget(lbl)
            
            slider = QSlider(Qt.Orientation.Vertical)
            slider.setRange(min_v, max_v)
            slider.setValue(def_v)
            slider.valueChanged.connect(self._on_value_changed)
            v_layout.addWidget(slider)
            
            main_layout.addLayout(v_layout)
            
            self.sliders[label] = (slider, scale)
            
    def _on_value_changed(self):
        a = self.sliders["Attack"][0].value() / self.sliders["Attack"][1]
        d = self.sliders["Decay"][0].value() / self.sliders["Decay"][1]
        s = self.sliders["Sustain"][0].value() / self.sliders["Sustain"][1]
        r = self.sliders["Release"][0].value() / self.sliders["Release"][1]
        
        self.adsr_changed.emit(a, d, s, r)
