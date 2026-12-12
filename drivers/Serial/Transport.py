import serial
from serial.tools import list_ports
def open_serial(port,baud):
    return serial.Serial(port,baud,timeout=0,write_timeout=.02)
