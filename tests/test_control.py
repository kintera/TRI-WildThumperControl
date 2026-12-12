import unittest
from control import mix,deadzone
class MixerTests(unittest.TestCase):
    def test_forward(self):self.assertEqual(mix(1,0),(200,200))
    def test_reverse(self):self.assertEqual(mix(-1,0),(-200,-200))
    def test_turn(self):self.assertEqual(mix(0,1),(200,-200))
    def test_normalize(self):self.assertEqual(mix(1,1),(200,0))
    def test_neutral(self):self.assertEqual(mix(0,0),(0,0))
    def test_deadzone(self):self.assertEqual(deadzone(.1),0)
    def test_limit(self):self.assertEqual(mix(1,0,900),(400,400))
if __name__=='__main__':unittest.main()
