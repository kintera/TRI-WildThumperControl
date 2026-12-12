import unittest
from control.DriveControl import longitudinal_fraction, gamepad_throttle_preview
from drivers.Gamepad import Mapping
from tests.test_advanced_controls import Pad

class ThrottlePreviewTests(unittest.TestCase):
    def test_boost_and_deadman_independent(self):
        m=Mapping(boost_axis=2,boost_deadzone=0)
        for boost, expected in ((-1,.5),(0,.75),(1,1.)):
            pad=Pad((0,-1,boost,0),buttons=())
            self.assertFalse(m.permitted(pad))
            self.assertEqual(gamepad_throttle_preview(m,m.axes(pad),m.power_limit(pad),(0,0)),expected)
    def test_neutral_and_spin(self):
        m=Mapping()
        for raw in ((0,0),(1,0),(-1,0)):
            self.assertEqual(gamepad_throttle_preview(m,raw,100,(0,0)),0)
    def test_tank_and_reverse(self):
        m=Mapping(drive_mode='tank',left_deadzone=0,right_deadzone=0)
        for raw, expected in (((1,.5),.375),((-1,-.5),-.375),((1,-1),0)):
            self.assertEqual(gamepad_throttle_preview(m,raw,50,(0,0)),expected)
    def test_crawl_overrides_boost(self):
        m=Mapping()
        for hat, expected in (((-1,1),.1),((1,0),0),((0,-1),-.15)):
            self.assertEqual(gamepad_throttle_preview(m,(0,1),100,hat),expected)
    def test_missing_and_disabled_crawl(self):
        m=Mapping()
        self.assertEqual(gamepad_throttle_preview(m,None,100,(0,0)),0)
        self.assertEqual(gamepad_throttle_preview(m,(0,1),100,(0,1),False),0)
    def test_mean(self):
        self.assertEqual(longitudinal_fraction(200,400),.75)
        self.assertEqual(longitudinal_fraction(-400,400),0)
