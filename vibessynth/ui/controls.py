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
        # Use QHBoxLayout to arrange sliders in a row
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(40) # User requested 32-64px padding
        self.setLayout(main_layout)
        
        self.sliders = {}
        self.labels = {}
        
        # Parameters: Name, Min, Max, Default, Scale Factor (to convert to float), Unit
        params = [
            ("A", 0, 2000, 100, 1000.0, "s"), 
            ("D", 0, 2000, 200, 1000.0, "s"),
            ("S", 0, 100, 70, 100.0, ""),
            ("R", 0, 5000, 500, 1000.0, "s")
        ]
        
        for label, min_v, max_v, def_v, scale, unit in params:
            # Column for each parameter (Label | Slider | Value)
            v_layout = QVBoxLayout()
            v_layout.setSpacing(2)
            
            # Name Label
            name_lbl = QLabel(label)
            name_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            v_layout.addWidget(name_lbl)
            
            # Slider
            slider = QSlider(Qt.Orientation.Vertical)
            slider.setRange(min_v, max_v)
            slider.setValue(def_v)
            slider.valueChanged.connect(self._on_value_changed)
            v_layout.addWidget(slider, alignment=Qt.AlignmentFlag.AlignCenter)
            
            # Value Label
            val_lbl = QLabel()
            val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            # val_lbl.setFixedWidth(40) # fix width to avoid jitter?
            v_layout.addWidget(val_lbl)
            
            main_layout.addLayout(v_layout)
            
            # Reset map key to full name for compatibility if needed, 
            # OR update the keys. The map keys are used in _on_value_changed.
            # I will map full names to these widgets to keep _on_value_changed logic simple?
            # actually _on_value_changed uses "Attack" etc.
            # I should keep full names for map keys but use short labels for UI.
            full_name = {"A": "Attack", "D": "Decay", "S": "Sustain", "R": "Release"}[label]
            
            self.sliders[full_name] = (slider, scale)
            self.labels[full_name] = (val_lbl, unit)
            
        main_layout.addStretch()
            
        # Initialize labels
        self._on_value_changed()
            
    def _on_value_changed(self):
        a_raw = self.sliders["Attack"][0].value()
        d_raw = self.sliders["Decay"][0].value()
        s_raw = self.sliders["Sustain"][0].value()
        r_raw = self.sliders["Release"][0].value()
        
        a = a_raw / self.sliders["Attack"][1]
        d = d_raw / self.sliders["Decay"][1]
        s = s_raw / self.sliders["Sustain"][1]
        r = r_raw / self.sliders["Release"][1]
        
        # Update labels
        self.labels["Attack"][0].setText(f"{a:.2f} {self.labels['Attack'][1]}")
        self.labels["Decay"][0].setText(f"{d:.2f} {self.labels['Decay'][1]}")
        self.labels["Sustain"][0].setText(f"{s:.2f}")
        self.labels["Release"][0].setText(f"{r:.2f} {self.labels['Release'][1]}")
        
        self.adsr_changed.emit(a, d, s, r)
