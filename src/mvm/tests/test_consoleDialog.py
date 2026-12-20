import sys
import logging
from pathlib import Path
import unittest

from PySide6.QtWidgets import QApplication, QMainWindow, QPushButton
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence

# Get the parent directory of the current file
parent_dir = Path(__file__).resolve().parent.parent
# Add the parent directory to sys.path
sys.path.append(str(parent_dir))

# Assuming consoleDialog is in a subdirectory named 'ui'
from ui.consoleDialog import ConsoleDialog

# Get the directory of the current script
script_dir = Path(__file__).resolve().parent

# Configure logging to write to a file named after the current script in the same directory
log_file = script_dir / f"{__file__}.log"
logging.basicConfig(
    filename=log_file,
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class TestConsoleDialog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Initialize the QApplication
        logging.debug("Cleaning up previous QApplication instance")
        cls._cleanup_previous_app()
        logging.debug("Creating new QApplication instance")
        cls.app = QApplication([])
        logging.debug("Initializing ConsoleDialog")
        cls.dialog = ConsoleDialog()
        # cls.dialog.show()

        # Ensure the dialog is fully initialized
        QApplication.processEvents()

    @classmethod
    def tearDownClass(cls):
        # Clean up
        logging.debug("Closing ConsoleDialog")
        if cls.dialog:
            cls.dialog.close()
        logging.debug("Quitting QApplication")
        if cls.app:
            cls.app.quit()
            cls.app.deleteLater()
        logging.debug("Cleaning up previous QApplication instance")
        cls._cleanup_previous_app()

    @classmethod
    def _cleanup_previous_app(cls):
        if QApplication.instance():
            logging.debug("Destroying existing QApplication instance")
            QApplication.quit()
            QApplication.instance().deleteLater()

    def test_append_html(self):
        # Append HTML to the console
        html = "Hello, World!"
        self.dialog.append_html(html)
        text = self.dialog.console.toPlainText()
        self.assertIn(html, text)

    def test_clear_console(self):
        # Append some text
        self.dialog.append_html("<p>Some text to clear</p>")

        # Clear the console
        self.dialog.console.clear_console()
        text = self.dialog.console.toPlainText()
        self.assertEqual(text.strip(), "")

    def test_zoom_in(self):
        # Initial font size
        initial_font_size = self.dialog.console.font().pointSize()

        # Zoom in
        zoom_in_button = self.dialog.findChild(QPushButton, "btn_zoom_in")
        if zoom_in_button is None:
            print("Zoom in button not found")
        else:
            QTest.mouseClick(zoom_in_button, Qt.LeftButton)
            current_font_size = self.dialog.console.font().pointSize()
            self.assertEqual(current_font_size, initial_font_size + 1)

    def test_zoom_out(self):
        # Initial font size
        initial_font_size = self.dialog.console.font().pointSize()

        # Zoom out
        zoom_out_button = self.dialog.findChild(QPushButton, "btn_zoom_out")
        if zoom_out_button is None:
            print("Zoom out button not found")
        else:
            QTest.mouseClick(zoom_out_button, Qt.LeftButton)
            current_font_size = self.dialog.console.font().pointSize()
            self.assertLess(current_font_size, initial_font_size)

    def test_reset_zoom(self):
        # Initial font size
        initial_font_size = self.dialog.console.font().pointSize()

        # Zoom in
        zoom_in_button = self.dialog.findChild(QPushButton, "btn_zoom_in")
        if zoom_in_button is None:
            print("Zoom in button not found")
        else:
            QTest.mouseClick(zoom_in_button, Qt.LeftButton)

        # Reset zoom
        reset_zoom_button = self.dialog.findChild(QPushButton, "btn_reset")
        if reset_zoom_button is None:
            print("Reset zoom button not found")
        else:
            QTest.mouseClick(reset_zoom_button, Qt.LeftButton)
            current_font_size = self.dialog.console.font().pointSize()
            self.assertEqual(current_font_size, initial_font_size)

if __name__ == "__main__":
    import unittest
    unittest.main()

