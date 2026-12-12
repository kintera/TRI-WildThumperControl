import unittest
from drivers.Gamepad import Mapping
from drivers.Gamepad.Learn import capture
from control.DriveControl import tank_mix,mix
class Pad:
    def __init__(self, axes=(0,0,-1,0), hat=(0,0), buttons=(4,)):
        self.a=axes;self.h=hat;self.b=buttons
    def get_numaxes(self):return len(self.a)
    def get_numbuttons(self):return 16
    def get_numhats(self):return 1
    def get_axis(self,i):return self.a[i]
    def get_button(self,i):return i in self.b
    def get_hat(self,i):return self.h
class Advanced(unittest.TestCase):
    def test_boost(self):
        m=Mapping(boost_axis=2,boost_deadzone=0)
        self.assertEqual([m.power_limit(Pad((0,0,x,0))) for x in (-1,0,1)],[50,75,100])
    def test_reverse_boost(self):
        m=Mapping(boost_axis=2,boost_rest='positive',boost_deadzone=0)
        self.assertEqual(m.power_limit(Pad((0,0,-1,0))),100)
    def test_tank(self):
        m=Mapping(drive_mode='tank');self.assertEqual(m.axes(Pad((0,-1,-1,1))),(1,-1));self.assertEqual(tank_mix(1,-1,200),(200,-200))
    def test_crawl(self):
        m=Mapping(crawl_power=15,boost_axis=2);x,y=m.crawl(Pad((0,0,1,0),(0,-1)));self.assertEqual(mix(y,x,4*m.crawl_power),(-60,-60))
    def test_button_crawl(self):self.assertEqual(Mapping(dpad_up=7).crawl(Pad(buttons=(4,7))),(0,1))
    def test_neutral(self):
        m=Mapping(boost_axis=2);self.assertTrue(m.neutral(Pad()));self.assertFalse(m.neutral(Pad(hat=(0,1))));self.assertFalse(m.neutral(Pad((0,0,1,0))))
    def test_capture(self):
        self.assertEqual(capture(([0,-1],[False,True]),([0,0],[False,True]),True),1)
        self.assertEqual(capture(([0],[False,True]),([0],[True,True]),False),0)
        self.assertIsNone(capture(([0],[True]),([.1],[True]),False))
    def test_conflicts(self):
        self.assertFalse(Mapping(boost_axis=1).valid());self.assertFalse(Mapping(dpad_up=4).valid());self.assertFalse(Mapping(drive_mode='tank',right_axis=1).valid())
