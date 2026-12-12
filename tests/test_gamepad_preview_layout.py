import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
class PreviewLayoutTests(unittest.TestCase):
    def test_preview_is_in_designer(self):
        t=ET.parse(ROOT/'UI/settings_dialog.ui')
        self.assertIsNotNone(t.find('.//widget[@name="gamepadPreview"]'))
        self.assertIsNotNone(t.find('.//widget[@name="previewRightX"]'))
    def test_dashboard_never_hides_right_stick(self):
        s=(ROOT/'workspaces/robot_workspace.py').read_text()
        self.assertNotIn('rightStick.setVisible(tank)',s)
        self.assertIn('rightStick.setEnabled(tank)',s)
