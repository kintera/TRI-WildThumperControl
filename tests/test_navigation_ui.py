import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
from protocol import GPS_FMT, GPS, decode_gps, frame, Parser
ROOT=Path(__file__).resolve().parents[1]
class NavigationTests(unittest.TestCase):
    def test_gps_signed_coordinates(self):
        payload=GPS_FMT.pack(2,377000000,-972000000,8)
        self.assertEqual(decode_gps(payload),((37.7,-97.2),8))
        self.assertEqual(Parser().feed(frame(GPS,1,payload)),[(GPS,1,payload)])
    def test_no_fix_invalid_coordinates(self):
        self.assertEqual(decode_gps(GPS_FMT.pack(0,0,0,3)),(None,3))
        self.assertEqual(decode_gps(GPS_FMT.pack(2,910000000,0,5)),(None,5))
    def test_aligned_instruments(self):
        row=ET.parse(ROOT/'UI/drive_workspace.ui').find('.//layout[@name="instruments"]')
        self.assertEqual(row.get('class'),'QGridLayout')
        self.assertEqual(row.get('columnstretch'),'1,1')
        for i,name in enumerate(('compass','attitude')):
            self.assertIsNotNone(row.find(f'item[@row="1"][@column="{i}"]/widget[@name="{name}"]'))
    def test_no_save_mnemonics(self):
        for path in (ROOT/'UI').glob('*.ui'):
            for prop in ET.parse(path).findall('.//property[@name="text"]/string'):
                self.assertNotIn('& Save',prop.text or '')

    def test_drive_navigation_label_removed(self):
        ui=ET.parse(ROOT/'UI/drive_workspace.ui')
        self.assertIsNone(ui.find('.//widget[@name="navlabel"]'))
        left=ui.find('.//layout[@name="leftDashboard"]')
        items=left.findall('item')
        info=next(i for i,item in enumerate(items) if item.find('layout[@name="infoRow"]') is not None)
        self.assertIsNotNone(items[info+1].find('widget[@name="deadmanLabel"]'))
        row=items[info].find('layout')
        self.assertEqual([i.find('widget').get('name') for i in row.findall('item')], ['powerlabel','gpsLabel'])
        self.assertNotIn('navlabel',(ROOT/'workspaces/robot_workspace.py').read_text())
