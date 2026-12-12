import unittest
from control.InputSmoothing import InputSmoothing
from drivers.Gamepad import Mapping
from pathlib import Path
import xml.etree.ElementTree as ET

class SmoothingTests(unittest.TestCase):
    def test_ramp(self):
        s=InputSmoothing()
        self.assertEqual(s.update((400,200),0,400),(20,20))
        self.assertEqual(s.update((400,200),.04,400),(60,60))
    def test_safety_and_neutral(self):
        s=InputSmoothing();s.update((400,400),0,0)
        self.assertEqual(s.update((400,400),.02,400,enabled=False),(0,0))
        self.assertEqual(s.update((400,400),.04,400),(20,20))
        self.assertEqual(s.update((0,0),.06,400),(0,0))
    def test_reversal(self):
        s=InputSmoothing();s.update((20,-20),0,0)
        self.assertEqual(s.update((-400,400),.04,400),(0,0))
        self.assertEqual(s.update((-400,400),.08,400),(-40,40))
    def test_ceiling(self):
        s=InputSmoothing();s.update((400,-400),0,0)
        self.assertEqual(s.update((60,-60),.02,400,60),(60,-60))
    def test_off_and_stall(self):
        s=InputSmoothing();self.assertEqual(s.update((100,-100),0,0),(100,-100))
        self.assertEqual(s.update((400,-400),10,400),(150,-150))
    def test_persistence(self):
        self.assertEqual(Mapping.load(Mapping(smoothing_ms=650).dump()).smoothing_ms,650)
        self.assertEqual(Mapping.load('{}').smoothing_ms,400)
        self.assertFalse(Mapping(smoothing_ms=-1).valid())
    def test_ui(self):
        root=Path(__file__).resolve().parents[1]
        ui=ET.parse(root/'UI/drive_workspace.ui')
        self.assertEqual(len(ui.find('.//widget[@name="mode"]').findall('item')),2)
        self.assertIsNone(ui.find('.//widget[@name="duration"]'))
        self.assertIsNotNone(ET.parse(root/'UI/settings_dialog.ui').find('.//widget[@name="smoothing_ms"]'))
