import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
from control.Arming import arm_blocker,deadman_pressed,deadman_status
from drivers.Gamepad import Mapping
from tests.test_advanced_controls import Pad

class ArmingTests(unittest.TestCase):
    def check(self,pad=None,**kw):
        options=dict(gamepad=True,simulation=True,connected=False,fresh=False,fault=False);options.update(kw)
        return arm_blocker(Mapping(),pad,**options)
    def test_sim_keyboard(self):self.assertEqual(self.check(gamepad=False),'')
    def test_sim_gamepad_neutral_no_deadman(self):self.assertEqual(self.check(Pad(buttons=())), '')
    def test_hardware_requires_deadman(self):self.assertIn('deadman',self.check(Pad(buttons=()),simulation=False,connected=True,fresh=True))
    def test_sim_non_neutral(self):self.assertIn('Center',self.check(Pad(axes=(0,.8,-1,0))))
    def test_hardware_stale(self):self.assertIn('telemetry',self.check(Pad(),simulation=False,connected=True))
    def test_indicator(self):
        self.assertTrue(deadman_pressed(Mapping(),Pad()));self.assertFalse(deadman_pressed(Mapping(),Pad(buttons=())));self.assertFalse(deadman_pressed(Mapping(),None))
        root=Path(__file__).resolve().parents[1];self.assertIsNotNone(ET.parse(root/'UI/drive_workspace.ui').find('.//widget[@name="deadmanLabel"]'))

    def test_deadman_three_states(self):
        for armed in (False,True):
            self.assertEqual(deadman_status(Mapping(),None,armed)[1],'error')
            self.assertEqual(deadman_status(Mapping(),Pad(buttons=()),armed)[1],'error')
        self.assertEqual(deadman_status(Mapping(),Pad(),False)[1],'warn')
        self.assertEqual(deadman_status(Mapping(),Pad(),True)[1],'ok')
