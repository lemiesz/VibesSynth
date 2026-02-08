import pytest
from PyQt6.QtWidgets import QApplication
from PyQt6.QtTest import QTest
from PyQt6.QtCore import Qt
from vibessynth.ui.main_window import MainWindow
from unittest.mock import MagicMock
import sys

# Create QApplication instance for tests
@pytest.fixture(scope="session")
def qapp():
    if not QApplication.instance():
        app = QApplication(sys.argv)
        return app
    return QApplication.instance()

def test_mainwindow_initialization(qtbot, qapp):
    """
    Test that MainWindow initializes without error and layout contains expected widgets.
    """
    # Mock AudioEngine to avoid starting actual audio stream
    with pytest.MonkeyPatch.context() as m:
        m.setattr("vibessynth.ui.main_window.AudioEngine", MagicMock())
        
        window = MainWindow()
        qtbot.addWidget(window)
        
        # Check if visualizer and adsr controls are present
        assert window.visualizer is not None
        assert window.adsr_controls is not None
        assert window.keyboard is not None
        
        # Check title
        assert window.windowTitle() == "VibesSynth"
        
        # Check keyboard initialization
        assert len(window.keyboard.keys) > 0

def test_computer_keyboard_input(qtbot, qapp):
    """
    Test that pressing computer keys triggers audio engine notes.
    """
    # Mock AudioEngine
    mock_engine_cls = MagicMock()
    mock_engine_instance = mock_engine_cls.return_value
    
    with pytest.MonkeyPatch.context() as m:
        m.setattr("vibessynth.ui.main_window.AudioEngine", mock_engine_cls)
        
        window = MainWindow()
        qtbot.addWidget(window)
        
        # Ensure focus
        window.show()
        window.activateWindow()
        QTest.qWaitForWindowExposed(window)
        
        # Test pressing 'A' (should be C4 = 261.63 Hz)
        QTest.keyPress(window, Qt.Key.Key_A)
        
        # Verify play_note was called with correct frequency
        # Note: play_note might be called multiple times if we don't handle auto-repeat in test (but app handles it)
        # We just check if it was called at least once with correct arg.
        mock_engine_instance.play_note.assert_called_with(261.63)
        
        # Test releasing 'A'
        QTest.keyRelease(window, Qt.Key.Key_A)
        mock_engine_instance.stop_note.assert_called_with(261.63)
        
        # Test pressing 'W' (accidental, C#4 = 277.18 Hz)
        QTest.keyPress(window, Qt.Key.Key_W)
        mock_engine_instance.play_note.assert_called_with(277.18)
        
        QTest.keyRelease(window, Qt.Key.Key_W)
        mock_engine_instance.stop_note.assert_called_with(277.18)
