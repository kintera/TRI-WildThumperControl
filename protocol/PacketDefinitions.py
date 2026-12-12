"""WT binary v1: A5 5A, payload length, type, seq, payload, CRC16 LE."""
import struct,binascii
SYNC=b'\xa5\x5a'; ARM=1; STOP=2; DRIVE=3; ACK=4; MOTOR=16; POWER=17; NAV=18
MOTOR_FMT=struct.Struct('<BBhh6H') # flags, capability, left/right, six currents
POWER_FMT=struct.Struct('<HhII') # mV, signed mA/10, mAh, mWh
NAV_FMT=struct.Struct('<HHhhH') # heading/course centideg, pitch/roll centideg, speed cm/s
UNKNOWN=65535


RANGE=19
RANGE_FMT=struct.Struct("<6H") # F, FR, RR, B, RL, FL; mm; UNKNOWN unavailable

SENSOR=20
SENSOR_FMT=struct.Struct("<BBh") # ID, status 0 clear/1 hazard/2 interlock/3 offline, signed measurement

# Optional GPS fix packet, independent of NAV. Coordinates signed degrees * 1e7.
GPS=21
GPS_FMT=struct.Struct('<BiiB') # fix (0 none, 1 2D, 2 3D), latitude, longitude, satellites

def decode_gps(payload):
    if len(payload)!=GPS_FMT.size:
        raise ValueError('Invalid GPS packet size')
    fix,lat,lon,sats=GPS_FMT.unpack(payload)
    if fix not in (1,2) or abs(lat)>900000000 or abs(lon)>1800000000:
        return None,sats
    return (lat/1e7,lon/1e7),sats
