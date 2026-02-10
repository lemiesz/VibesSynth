from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSlider, QComboBox, QGroupBox
from PyQt6.QtCore import Qt, pyqtSignal

class SynthControlWidget(QWidget):
    """
    Widget with controls for Synth parameters (ADSR, Oscillator, etc).
    """
    # Signal emits (attack, decay, sustain, release)
    adsr_changed = pyqtSignal(float, float, float, float)
    # Signal emits oscillator type name
    oscillator_type_changed = pyqtSignal(str)
    # Signal emits morph amount (0.0 - 1.0)
    morph_amount_changed = pyqtSignal(float)

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(20)
        self.setLayout(main_layout)
        
        # --- Oscillator Controls ---
        osc_group = QGroupBox("Oscillator")
        osc_layout = QVBoxLayout()
        osc_group.setLayout(osc_layout)
        
        # Type Selector
        osc_layout.addWidget(QLabel("Type"))
        self.osc_type_combo = QComboBox()
        # "Mix Morph" is clearer than just "Morph" given we have others now
        self.osc_type_combo.addItems(["Sine", "Square", "Morph", "Waveshaping", "Harmonic", "Even Harmonic", "Fibonacci"])
        self.osc_type_combo.currentTextChanged.connect(self._on_osc_type_changed)
        osc_layout.addWidget(self.osc_type_combo)
        
        # Morph Slider
        osc_layout.addWidget(QLabel("Shape / Morph"))
        self.morph_slider = QSlider(Qt.Orientation.Horizontal)
        self.morph_slider.setRange(0, 100)
        self.morph_slider.setValue(0)
        self.morph_slider.valueChanged.connect(self._on_morph_changed)
        # Initially disabled unless Morph is selected? Or just always active.
        # Let's disable it if not morph to be clear.
        self.morph_slider.setEnabled(False) 
        osc_layout.addWidget(self.morph_slider)
        
        main_layout.addWidget(osc_group)

        # --- ADSR Controls ---
        # We'll use a VBox for each slider like before, but maybe group them?
        adsr_group = QGroupBox("Envelope (ADSR)")
        adsr_layout = QHBoxLayout()
        adsr_group.setLayout(adsr_layout)
        adsr_layout.setSpacing(20)
        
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
            v_layout = QVBoxLayout()
            v_layout.setSpacing(2)
            
            name_lbl = QLabel(label)
            name_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            v_layout.addWidget(name_lbl)
            
            slider = QSlider(Qt.Orientation.Vertical)
            slider.setRange(min_v, max_v)
            slider.setValue(def_v)
            slider.valueChanged.connect(self._on_adsr_changed)
            v_layout.addWidget(slider, alignment=Qt.AlignmentFlag.AlignCenter)
            
            val_lbl = QLabel()
            val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            v_layout.addWidget(val_lbl)
            
            adsr_layout.addLayout(v_layout)
            
            full_name = {"A": "Attack", "D": "Decay", "S": "Sustain", "R": "Release"}[label]
            self.sliders[full_name] = (slider, scale)
            self.labels[full_name] = (val_lbl, unit)
            
        main_layout.addWidget(adsr_group)
        main_layout.addStretch()
            
        # Initialize labels
        self._on_adsr_changed()
            
    def _on_osc_type_changed(self, text):
        osc_type = text.lower().replace(" ", "_") # Handle "Even Harmonic" -> "even_harmonic"
        self.oscillator_type_changed.emit(osc_type)
        
        # Enable morph slider only for morphable types
        # Note: we compare against the normalized string (lowercase, underscored)
        morphable_types = ["morph", "waveshaping", "harmonic", "even_harmonic", "fibonacci"]
        self.morph_slider.setEnabled(osc_type in morphable_types)

    def _on_morph_changed(self):
        val = self.morph_slider.value() / 100.0
        self.morph_amount_changed.emit(val)

    def _on_adsr_changed(self):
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
