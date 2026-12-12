import unittest,json
from pathlib import Path
import xml.etree.ElementTree as ET
from control.DriveControl import select_drive
from drivers.Gamepad import Mapping

class CrawlRatioTests(unittest.TestCase):
    def test_diagonals(self):
        for divisor in (2,3,4):
            for power in range(10,26):
                cap=power*4; low=round(cap/divisor)
                for tank in (False,True):
                    for direction,banks in {(-1,1):(low,cap),(1,1):(cap,low),(-1,-1):(-low,-cap),(1,-1):(-cap,-low)}.items():
                        self.assertEqual(select_drive(1,-1,100,tank=tank,crawl=direction,crawl_power=power,crawl_divisor=divisor),(*banks,cap))
    def test_straight_and_spin(self):
        for divisor in (2,3,4):
            for direction,banks in {(-1,0):(-60,60),(1,0):(60,-60),(0,1):(60,60),(0,-1):(-60,-60)}.items():
                self.assertEqual(select_drive(1,1,100,crawl=direction,crawl_divisor=divisor),(*banks,60))
    def test_disabled(self):
        self.assertEqual(select_drive(1,1,100,crawl=(-1,1),base_enabled=False,crawl_divisor=4),(0,0,0))
    def test_mapping(self):
        self.assertEqual(Mapping.load('{}').crawl_divisor,3)
        for divisor in (2,3,4):
            self.assertEqual(Mapping.load(Mapping(crawl_divisor=divisor).dump()).crawl_divisor,divisor)
        self.assertFalse(Mapping(crawl_divisor=0).valid())
    def test_designer(self):
        root=Path(__file__).resolve().parents[1]
        ui=ET.parse(root/'UI/settings_dialog.ui')
        self.assertIsNotNone(ui.find('.//widget[@name="crawl_divisor"]'))
        self.assertIsNotNone(ui.find('.//widget[@name="crawlRatioExample"]'))
