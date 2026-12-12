import unittest,struct
from protocol import *
class Tests(unittest.TestCase):
 def test_crc_vector(self): self.assertEqual(binascii.crc_hqx(b'123456789',0xffff),0x29b1)
 def test_fragment(self):
  p=Parser();f=frame(DRIVE,255,struct.pack('<hh',-400,400));self.assertEqual(p.feed(f[:4]),[]);self.assertEqual(p.feed(f[4:]),[(DRIVE,255,struct.pack('<hh',-400,400))])
 def test_noise(self):
  p=Parser();f=frame(STOP,0);self.assertEqual(p.feed(b'junk'+f+f),[(STOP,0,b''),(STOP,0,b'')])
 def test_crc(self):
  p=Parser();f=bytearray(frame(ARM,5));f[-1]^=1;self.assertEqual(p.feed(f+frame(STOP,6)),[(STOP,6,b'')]);self.assertEqual(p.errors,1)
 def test_sizes(self):self.assertEqual((MOTOR_FMT.size,POWER_FMT.size,NAV_FMT.size),(18,12,10))
if __name__=='__main__':unittest.main()
