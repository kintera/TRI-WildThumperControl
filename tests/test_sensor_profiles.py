import json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from utils.sensor_layout import sensor,normalize_layout
from utils.sensor_profiles import save_profile,load_profile,validate_layout

class SensorProfileTests(unittest.TestCase):
    def test_roundtrip(self):
        s=sensor(12,.22,.34,315);s.update(name='Left ToF',notes='J4',linked=False,pill_angle=45,cone_x=.67,cone_y=.31,spread=65,length=95.125)
        with TemporaryDirectory() as d:
            p=Path(d)/'sensors.json';save_profile(p,[s]);self.assertEqual(load_profile(p),[s]);self.assertNotIn('reading',p.read_text())
    def test_empty(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'empty.json';save_profile(p,[]);self.assertEqual(load_profile(p),[])
    def test_invalid(self):
        for data in ([sensor(1),sensor(1)],[dict(sensor(1),cone_angle=3)],[dict(sensor(1),x=float('nan'))],[dict(sensor(1),units='bad')]):
            with self.assertRaises(ValueError):validate_layout(data)
    def test_bad_schema(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'bad.json';p.write_text('{}');
            with self.assertRaises(ValueError):load_profile(p)
    def test_legacy_notes(self):
        s=sensor(1);s.pop('notes');self.assertEqual(normalize_layout([s])[0]['notes'],'')
    def test_designer_editor_and_footer(self):
        root=Path(__file__).resolve().parents[1];t=ET.parse(root/'UI/settings_dialog.ui');self.assertIsNotNone(t.find('.//widget[@name="sensorEditor"]'));self.assertIsNotNone(t.find('.//widget[@name="applyButton"]'));self.assertIsNone(t.find('.//widget[@name="editSensors"]'))
        t=ET.parse(root/'UI/sensor_settings.ui');self.assertTrue({'sensorSelect','loadProfile','saveProfile','saveSettings','channel','cone_angle','pill_angle'}<={w.get('name') for w in t.findall('.//widget')})
