from .PacketDefinitions import *
class Parser:
    def __init__(self): self.buf=bytearray(); self.errors=0
    def feed(self,data):
        self.buf.extend(data); out=[]
        while True:
            i=self.buf.find(SYNC)
            if i<0:
                self.buf[:]=self.buf[-1:] if self.buf[-1:]==SYNC[:1] else b''; break
            del self.buf[:i]
            if len(self.buf)<5: break
            n=self.buf[2]
            if n>48: del self.buf[0]; self.errors+=1; continue
            if len(self.buf)<n+7: break
            body=self.buf[2:5+n]
            if binascii.crc_hqx(body,0xffff)!=int.from_bytes(self.buf[5+n:7+n],'little'):
                del self.buf[0]; self.errors+=1; continue
            out.append((body[1],body[2],bytes(body[3:]))); del self.buf[:n+7]
        return out
