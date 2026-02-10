import pytest
from PyQt6.QtWidgets import QApplication
from PyQt6.QtTest import QTest
from PyQt6.QtCore import Qt
from vibessynth.ui.keyboard import KeyboardWidget
import sys

# Create QApplication instance for tests
@pytest.fixture(scope="session")
def qapp():
    if not QApplication.instance():
        app = QApplication(sys.argv)
        return app
    return QApplication.instance()

def test_keyboard_signals(qtbot, qapp):
    """
    Test that clicking a key emits note_on and releasing it emits note_off.
    """
    widget = KeyboardWidget()
    qtbot.addWidget(widget)
    
    # We expect 18 keys created in init_ui (C4 to F5)
    assert len(widget.keys) == 18
    
    expected_freq = 261.63
    first_key = widget.keys[expected_freq] # C4
    
    # Define signal catchers
    with qtbot.waitSignal(widget.note_on, timeout=1000) as blocker_on:
        # Simulate press
        QTest.mousePress(first_key, Qt.MouseButton.LeftButton)
    
    # Assert signal was fired with correct frequency
    assert blocker_on.args == [expected_freq]
    
    with qtbot.waitSignal(widget.note_off, timeout=1000) as blocker_off:
        # Simulate release
        QTest.mouseRelease(first_key, Qt.MouseButton.LeftButton)
            
    assert blocker_off.args == [expected_freq]
