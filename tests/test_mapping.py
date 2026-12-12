import unittest
from drivers.Gamepad import Mapping
class Pad:
    def get_numaxes(self): return 2
    def get_numbuttons(self): return 5
    def get_axis(self,i): return [.5,-.8][i]
    def get_button(self,i): return i==4
class MappingTests(unittest.TestCase):
    def test_default(self):
        m=Mapping(); self.assertEqual(m.axes(Pad()),(.5,.8)); self.assertTrue(m.permitted(Pad()))
    def test_invalid(self):
        self.assertFalse(Mapping(throttle_axis=0).valid()); self.assertFalse(Mapping(stop_button=4).valid())
    def test_filter(self):
        self.assertEqual(Mapping().filtered((.1,-.1)),(0,0)); self.assertEqual(Mapping().filtered((1,-1)),(1,-1))
    def test_roundtrip(self):
        m=Mapping(deadman=2); self.assertEqual(Mapping.load(m.dump()),m)
    def test_missing(self):
        self.assertFalse(Mapping().permitted(None)); self.assertFalse(Mapping(throttle_axis=8).permitted(Pad()))
