from .PacketDefinitions import *
def frame(kind,seq,payload=b''):
    if len(payload)>48: raise ValueError('payload too long')
    body=bytes((len(payload),kind,seq&255))+payload
    return SYNC+body+struct.pack('<H',binascii.crc_hqx(body,0xffff))

