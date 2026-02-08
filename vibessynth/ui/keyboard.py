from PyQt6.QtWidgets import QWidget, QPushButton, QHBoxLayout, QGridLayout
from PyQt6.QtCore import pyqtSignal, Qt
from typing import List, Dict

class KeyButton(QPushButton):
    """
    Custom button for a piano key.
    """
    def __init__(self, note_name: str, frequency: float, is_black: bool, parent=None):
        super().__init__(parent)
        self.note_name = note_name
        self.frequency = frequency
        self.is_black = is_black
        self.setCheckable(True) # Allows "pressed" state to persist if needed, or we just style it
        
        # Style
        if is_black:
            self.setStyleSheet("""
                QPushButton {
                    background-color: black;
                    border: 1px solid white;
                    border-radius: 0px;
                }
                QPushButton:checked, QPushButton:pressed {
                    background-color: #444;
                }
            """)
            self.setFixedSize(30, 80) # Black keys are smaller
        else:
            self.setText(note_name)
            self.setStyleSheet("""
                QPushButton {
                    background-color: white;
                    border: 1px solid black;
                    border-radius: 0px;
                    text-align: bottom;
                    padding-bottom: 5px;
                }
                QPushButton:checked, QPushButton:pressed {
                    background-color: #ddd;
                }
            """)
            self.setFixedSize(50, 150) # White keys are larger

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
        self.keys: Dict[float, KeyButton] = {}
        self.init_ui()

    def init_ui(self):
        # We need relative positioning, so we'll use a valid container size or Layout
        # But QGridLayout can also strictly position items.
        # Let's try QGridLayout? No, overlay is hard with grid.
        # Absolute positioning inside a fixed size widget is easiest for "overlay".
        
        self.setFixedSize(50 * 8, 160) # Approx width based on white keys count
        
        # Notes definition: Note, Freq, IsBlack, PositionIndex (of white key it follows or sits on)
        # We want C4 to C5 range plus some.
        # Let's do: C4, C#4, D4, D#4, E4, F4, F#4, G4, G#4, A4, A#4, B4, C5, C#5, D5, D#5, E5, F5
        # 0   1    2   3    4   5   6    7   8    9   10   11  12  13   14  15   16  17
        
        # Helper to gen freqs
        base_freq = 261.63 # C4
        semitone_ratio = 1.059463094359
        
        note_names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
        
        # Generate 2 octaves approx
        start_octave = 4
        
        white_key_index = 0
        white_keys = []
        black_keys = []
        
        for i in range(18): # C4 to F5 corresponding to our key mapping
             # Calculate freq
             freq = base_freq * (semitone_ratio ** i)
             
             # Determine name
             scale_idx = i % 12
             octave = start_octave + (i // 12)
             name = f"{note_names[scale_idx]}{octave}"
             is_black = "#" in name
             
             btn = KeyButton(name, freq, is_black, self)
             btn.pressed.connect(lambda f=freq: self.note_on.emit(f))
             btn.released.connect(lambda f=freq: self.note_off.emit(f))
             self.keys[freq] = btn
             
             if not is_black:
                 # Position White Key
                 btn.move(white_key_index * 50, 0) # 50px width
                 white_keys.append(btn)
                 white_key_index += 1
             else:
                 # Store black keys to position later (on top)
                 # Black key comes after the previous white key.
                 # E.g. C# is between C (index 0) and D (index 1).
                 # Visual pos should be (index * 50) - (width/2) = (index * 50) - 15 + 50?
                 # Actually C# is at end of C.
                 # Center of C# should align with boundary of C and D.
                 # Boundary is at (white_key_index) * 50.
                 # So left = (white_key_index * 50) - (30/2) = white_key_index * 50 - 15.
                 pos_x = (white_key_index * 50) - 15
                 btn.move(pos_x, 0)
                 black_keys.append(btn)

        # Raise black keys to top z-order
        for bk in black_keys:
            bk.raise_()
            
        # Update width
        self.setFixedWidth(white_key_index * 50)
            
    def set_key_active(self, frequency: float, active: bool):
        """
        Visually highlights the key.
        """
        # Find closest key (float equality issues?)
        # We generally use exact freqs from our mapping.
        # But let's check with tolerance or exact lookup if specific.
        # We stored exact props in dict.
        
        # Simple fuzzy match if needed, or direct
        if frequency in self.keys:
             self.keys[frequency].setChecked(active)
        else:
            # Try finding close match
            for f, btn in self.keys.items():
                if abs(f - frequency) < 0.1:
                    btn.setChecked(active)
                    return
