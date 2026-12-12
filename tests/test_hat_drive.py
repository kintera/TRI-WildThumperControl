import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
from control.DriveControl import select_drive, HAT_DIRECTIONS
from drivers.Gamepad import Mapping
from tests.test_advanced_controls import Pad

class HatDriveTests(unittest.TestCase):
    def test_layout_order(self):
        root=Path(__file__).resolve().parents[1]
        ui=ET.parse(root/'UI/drive_workspace.ui')
        row=ui.find('.//layout[@name="stickRow"]')
        self.assertEqual([i.find('layout').get('name') for i in row.findall('item')], ['stickColumn','hatColumn','rightStickColumn','throttleGaugeColumn'])
    def test_tank_horizontal_ignored(self):
        m=Mapping(drive_mode='tank',left_deadzone=0,right_deadzone=0)
        for x in (-1,0,1):
            left,right=m.filtered(m.axes(Pad((x,-.5,1,.75))))
            self.assertEqual(select_drive(right,left,50,tank=True),(100,-150,200))
    def test_dpad_overrides_both_modes_and_boost(self):
        for tank in (False,True):
            for direction,expected in [((0,1),(60,60)),((0,-1),(-60,-60)),((1,0),(60,-60)),((-1,0),(-60,60)),((1,1),(60,20)),((-1,1),(20,60)),((-1,-1),(-20,-60)),((1,-1),(-60,-20))]:
                self.assertEqual(select_drive(-1,-1,100,tank=tank,crawl=direction),(*expected,60))
    def test_disabled_base(self):
        self.assertEqual(select_drive(1,1,100,crawl=(0,1),base_enabled=False),(0,0,0))

    def test_all_eight_directions(self):
        expected = {(-1,1):(20,60),(0,1):(60,60),(1,1):(60,20),
                    (-1,0):(-60,60),(1,0):(60,-60),
                    (-1,-1):(-20,-60),(0,-1):(-60,-60),(1,-1):(-60,-20)}
        self.assertEqual(set(HAT_DIRECTIONS), set(expected)|{(0,0)})
        for tank in (False,True):
            for direction, banks in expected.items():
                for power in (10,15,25):
                    scaled=tuple(round(v*power/15) for v in banks)
                    self.assertEqual(select_drive(1,-1,100,tank=tank,crawl=direction,crawl_power=power),(*scaled,power*4))
