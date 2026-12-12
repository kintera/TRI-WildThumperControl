"""Designer schema checks and optional actual PyQt6 loader smoke test."""
import os
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]

class DesignerPolicyTests(unittest.TestCase):
    def test_size_policies_have_all_four_fields(self):
        for path in sorted((ROOT / 'UI').glob('*.ui')):
            for policy in ET.parse(path).iter('sizepolicy'):
                with self.subTest(file=path.name, policy=ET.tostring(policy)):
                    self.assertIn('hsizetype', policy.attrib)
                    self.assertIn('vsizetype', policy.attrib)
                    for tag in ('horstretch', 'verstretch'):
                        self.assertIsNotNone(policy.find(tag))
                        self.assertTrue(0 <= int(policy.findtext(tag)) <= 255)

try:
    from PyQt6 import uic
    from PyQt6.QtWidgets import QApplication
    HAS_QT = True
except ImportError:
    HAS_QT = False

@unittest.skipUnless(HAS_QT, 'PyQt6 not installed')
class DesignerRuntimeTests(unittest.TestCase):
    def test_load_every_designer_form(self):
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        app = QApplication.instance() or QApplication([])
        for path in sorted((ROOT / 'UI').glob('*.ui')):
            with self.subTest(file=path.name):
                widget = uic.loadUi(str(path))
                self.assertIsNotNone(widget)
                widget.close()
                widget.deleteLater()
        app.processEvents()
