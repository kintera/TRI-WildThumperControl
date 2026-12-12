import unittest
from utils.sensor_layout import normalize_layout,snap,format_value,sensor
from protocol import SENSOR,SENSOR_FMT,frame,Parser
class SensorTests(unittest.TestCase):
    def test_snap(self):
        self.assertEqual(snap(358),0);self.assertEqual(snap(-5),355);self.assertEqual(snap(42),40)
    def test_layout(self):
        s=sensor(1);s.update(pill_angle=43,cone_angle=97,linked=False,cone_x=.2)
        self.assertEqual(normalize_layout([s,s])[0]['pill_angle'],45)
        self.assertEqual(normalize_layout([s,s])[0]['cone_angle'],95)
        self.assertEqual(len(normalize_layout([s,s])),1)
        self.assertEqual(normalize_layout([]),[])
    def test_values(self):
        self.assertEqual(format_value(sensor(1),(1240,'range')),'1.24 m')
        self.assertEqual(format_value(sensor(1),None),'—')
    def test_wire(self):
        payload=SENSOR_FMT.pack(1,2,120);self.assertEqual(Parser().feed(frame(SENSOR,1,payload)),[(SENSOR,1,payload)])
