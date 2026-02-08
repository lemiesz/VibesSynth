from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton
from PyQt6.QtCore import pyqtSignal
from typing import List

class KeyboardWidget(QWidget):
    """
    A widget displaying a virtual piano keyboard.
    """
    # Signals to notify when a key is pressed or released
    # Argument is the frequency of the note
    note_on = pyqtSignal(float)
    note_off = pyqtSignal(float)

    def __init__(self):
        super().__init__()
        self.keys: List[QPushButton] = []
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout()
        self.setLayout(layout)
        
        # Example keys: C4, D4, E4, F4, G4, A4, B4, C5
        # Frequencies: 261.63, 293.66, 329.63, 349.23, 392.00, 440.00, 493.88, 523.25
        notes = [
            ("C4", 261.63), ("D4", 293.66), ("E4", 329.63), ("F4", 349.23),
            ("G4", 392.00), ("A4", 440.00), ("B4", 493.88), ("C5", 523.25)
        ]

        for name, freq in notes:
            btn = QPushButton(name)
            # Connect pressed/released signals
            # We use lambda to capture the specific frequency for this button
            btn.pressed.connect(lambda f=freq: self.note_on.emit(f))
            btn.released.connect(lambda f=freq: self.note_off.emit(f))
            
            layout.addWidget(btn)
            self.keys.append(btn)
