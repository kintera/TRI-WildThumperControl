import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
class LayoutTests(unittest.TestCase):
    def test_designer_files(self):
        for name in ('main_window','robot_workspace','drive_workspace','telemetry_workspace','diagnostics_workspace','settings_dialog','splash_screen'):
            tree=ET.parse(ROOT/'UI'/f'{name}.ui')
            self.assertEqual(tree.getroot().tag,'ui')
            self.assertFalse(tree.findall('.//property[@name="styleSheet"]'))
    def test_instruments(self):
        tree=ET.parse(ROOT/'UI/drive_workspace.ui')
        names={w.get('name') for w in tree.findall('.//widget')}
        self.assertTrue({'compass','attitude','robotMap','throttleGauge','stick','stopButton','armButton'}<=names)
