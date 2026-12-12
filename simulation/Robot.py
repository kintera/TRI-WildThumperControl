import math
from protocol import *

def update(self,now,l,r):
    dt=min(.1,now-self.sim_last);self.sim_last=now;self.sim_heading=(self.sim_heading+(l-r)/400*65*dt)%360;v=(l+r)/800*1.9;amps=.25+(abs(l)+abs(r))/800*12;self.sim_ah+=amps*dt/3600;self.sim_wh+=amps*7.4*dt/3600
    self.handle(MOTOR,MOTOR_FMT.pack(int(self.armed),6,l,r,*([int(amps*1000/6)]*6)),now);self.handle(POWER,POWER_FMT.pack(7400,int(amps*100),int(self.sim_ah*1000),int(self.sim_wh*1000)),now);self.handle(NAV,NAV_FMT.pack(int(self.sim_heading*100),int((self.sim_heading+(180 if v<0 else 0))%360*100) if abs(v)>.03 else UNKNOWN,int(900*math.sin(now*.5)),int(600*math.cos(now*.6)),int(abs(v)*100)),now);self.status.setText('SIMULATION — '+('armed' if self.armed else 'disarmed'))
    self.handle(SENSOR,b''.join(SENSOR_FMT.pack(i,state,value) for i,state,value in [(1,0,1240),(2,0,820),(3,2,120),(4,0,1820),(5,1,480),(6,0,650)]),now)
    if self.last_gps is None or now-self.last_gps>=1:
        self.handle(GPS,GPS_FMT.pack(2,0,0,8),now) # synthetic fix at 0°, 0°; not PC location
