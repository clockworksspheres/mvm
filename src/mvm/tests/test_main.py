import sys
import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
from argparse import Namespace

from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt

# Get the parent directory of the current file
parent_dir = Path(__file__).resolve().parent.parent
# Add the parent directory to sys.path
sys.path.append(str(parent_dir))

from ui.main import VmCtlUi

class TestVmCtlUi(unittest.TestCase):
    def setUp(self):
        # FIX: Use the already running application instance instead of creating a new one.
        app = QApplication.instance()
        if app:
            self.app = app
        else:
            # Fallback for standalone runs where no instance exists yet.
            self.app = QApplication(sys.argv)

        self.window = VmCtlUi()
        self.window.show()

    def tearDown(self):
        # Safely delete the dialog created for this test.
        if hasattr(self, 'window'):
            self.window.deleteLater()
            del self.window

    def test_initialization(self):
        self.assertEqual(self.window.windowTitle(), "vmctl UI")
        self.assertEqual(self.window.ui.actionComboBox.count(), 7)
        # Adjust based on platform
        if sys.platform.lower().startswith("darwin"):
            self.assertEqual(self.window.ui.hypervisorComboBox.count(), 3)
        elif sys.platform.lower().startswith("win"):
            self.assertEqual(self.window.ui.hypervisorComboBox.count(), 3)
        elif sys.platform.lower().startswith("linux"):
            self.assertEqual(self.window.ui.hypervisorComboBox.count(), 1)

    @patch('ui.main.mvm_run')
    def test_spawn_action_hypervisor_running(self, mock_mvm_run):
        # Setup
        mock_mvm_run.return_value = "VM started"
        self.window.ui.hypervisorComboBox.setCurrentIndex(0)
        self.window.ui.actionComboBox.setCurrentIndex(0)
        self.window.ui.vmNameLineEdit.setText("TestVM")
        self.window.ui.textBrowser.setText("")

        # Mock is_proc_running to return True
        self.window.is_proc_running = MagicMock(return_value=True)

        # Action
        QTest.mouseClick(self.window.ui.runPushButton, Qt.LeftButton)

        # Assert
        if sys.platform.lower().startswith("linux"):
            mock_mvm_run.assert_called_once_with(Namespace(
                command="start",
                vm="TestVM",
                hypervisor='qemu',
                headless=False,
                hard=True,
            ))
        elif sys.platform.lower().startswith("darwin"):
            mock_mvm_run.assert_called_once_with(Namespace(
                command="start",
                vm="TestVM",
                hypervisor='vmware',
                headless=False,
                hard=True,
            ))
        self.assertIn("==================================================\nVM started", self.window.ui.textBrowser.toPlainText())

    @patch('ui.main.mvm_run')
    def test_spawn_action_hypervisor_not_running(self, mock_mvm_run):
        # Setup
        mock_mvm_run.return_value = "VM started"
        self.window.ui.hypervisorComboBox.setCurrentIndex(0)
        self.window.ui.actionComboBox.setCurrentIndex(0)
        self.window.ui.vmNameLineEdit.setText("TestVM")
        self.window.ui.textBrowser.setText("==================================================\nHypervisor VMware Fusion not running, start VMware Fusion first")

        # Mock is_proc_running to return False
        self.window.is_proc_running = MagicMock(return_value=False)

        # Action
        QTest.mouseClick(self.window.ui.runPushButton, Qt.LeftButton)

        # Assert
        mock_mvm_run.assert_not_called()
        self.assertIn("==================================================\nHypervisor VMware Fusion not running, start VMware Fusion first", self.window.ui.textBrowser.toPlainText())

    def test_handle_combo_action(self):
        # Setup
        self.window.ui.actionComboBox.setCurrentIndex(0)

        # Action
        QTest.mouseClick(self.window.ui.actionComboBox, Qt.LeftButton)

        # Assert
        self.assertEqual(self.window.ui.stackedWidget.currentIndex(), 0)

    def test_debug_button(self):
        # Setup
        self.window.ui.debugPushButton.show()

        # Action
        QTest.mouseClick(self.window.ui.debugPushButton, Qt.LeftButton)

        # Assert
        self.assertFalse(self.window.ui.debugPushButton.isVisible())
        self.assertTrue(self.window.conDialog.isVisible())

if __name__ == '__main__':
    unittest.main()

