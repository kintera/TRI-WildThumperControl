from dataclasses import dataclass, asdict
import json
import math
from control import deadzone

@dataclass
class Mapping:
    throttle_axis:int=1
    steering_axis:int=0
    invert_throttle:bool=True
    invert_steering:bool=False
    deadman:int=4
    stop_button:int=-1
    deadzone:float=.15
    steering_deadzone:float=.15
    left_axis:int=1
    right_axis:int=3
    invert_left:bool=True
    invert_right:bool=True
    left_deadzone:float=.15
    right_deadzone:float=.15
    boost_axis:int=-1
    boost_rest:str='negative'
    boost_deadzone:float=.05
    base_power:int=50
    boost_power:int=50
    drive_mode:str='arcade'
    smoothing_ms:int=400
    crawl_power:int=15
    crawl_divisor:int=3
    dpad_hat:int=0
    dpad_up:int=-1
    dpad_down:int=-1
    dpad_left:int=-1
    dpad_right:int=-1

    def drive_axes(self):
        return (self.left_axis,self.right_axis) if self.drive_mode=='tank' else (self.steering_axis,self.throttle_axis)
    def valid(self):
        a,b=self.drive_axes()
        return (self.drive_mode in ('arcade','tank') and self.boost_rest in ('negative','positive','center_positive','center_negative') and min(a,b,self.deadman)>=0 and a!=b and self.boost_axis>=-1 and self.boost_axis not in (a,b) and self.stop_button>=-1 and self.stop_button!=self.deadman and all(0<=z<=.5 for z in (self.deadzone,self.steering_deadzone,self.left_deadzone,self.right_deadzone,self.boost_deadzone)) and isinstance(self.smoothing_ms,int) and 0<=self.smoothing_ms<=2000 and type(self.crawl_divisor) is int and self.crawl_divisor in (2,3,4) and 10<=self.crawl_power<=25 and -1<=self.dpad_hat<=15 and all(-1<=b<=63 for b in (self.dpad_up,self.dpad_down,self.dpad_left,self.dpad_right)) and len(set(b for b in (self.deadman,self.stop_button,self.dpad_up,self.dpad_down,self.dpad_left,self.dpad_right) if b>=0))==sum(b>=0 for b in (self.deadman,self.stop_button,self.dpad_up,self.dpad_down,self.dpad_left,self.dpad_right)) and 0<=self.base_power<=100 and 0<=self.boost_power<=100)
    def axes(self,pad):
        a,b=self.drive_axes()
        if pad is None or not self.valid() or max(a,b,self.boost_axis)>=pad.get_numaxes():return None
        inv=(self.invert_left,self.invert_right) if self.drive_mode=='tank' else (self.invert_steering,self.invert_throttle)
        v=tuple(pad.get_axis(i)*(-1 if flip else 1) for i,flip in zip((a,b),inv))
        return v if all(math.isfinite(x) for x in v) else None
    def permitted(self,pad):
        return self.axes(pad) is not None and max(self.deadman,self.stop_button)<pad.get_numbuttons() and bool(pad.get_button(self.deadman)) and not self.stopped(pad)
    def stopped(self,pad):
        return pad is not None and 0<=self.stop_button<pad.get_numbuttons() and bool(pad.get_button(self.stop_button))
    def filtered(self,raw):
        zones=(self.left_deadzone,self.right_deadzone) if self.drive_mode=='tank' else (self.steering_deadzone,self.deadzone)
        return tuple(max(-1,min(1,deadzone(v,z))) for v,z in zip(raw,zones))
    def boost(self,pad):
        if pad is None or not 0<=self.boost_axis<pad.get_numaxes():return 0.
        x=pad.get_axis(self.boost_axis)
        if not math.isfinite(x):return 0.
        v={'negative':(x+1)/2,'positive':(1-x)/2,'center_positive':x,'center_negative':-x}[self.boost_rest]
        return max(0.,min(1.,deadzone(max(0.,min(1.,v)),self.boost_deadzone)))
    def power_limit(self,pad,base=None):
        return min(100,max(0,self.base_power if base is None else base)+self.boost_power*self.boost(pad))
    def crawl(self,pad):
        if pad is None:return (0,0)
        x,y=(pad.get_hat(self.dpad_hat) if 0<=self.dpad_hat<getattr(pad,"get_numhats",lambda:0)() else (0,0))
        def pressed(b):return 0<=b<pad.get_numbuttons() and pad.get_button(b)
        return (max(-1,min(1,x+int(pressed(self.dpad_right))-int(pressed(self.dpad_left)))),max(-1,min(1,y+int(pressed(self.dpad_up))-int(pressed(self.dpad_down)))))
    def neutral(self,pad):
        raw=self.axes(pad)
        return self.permitted(pad) and raw is not None and not any(self.filtered(raw)) and self.boost(pad)==0 and not any(self.crawl(pad))
    def dump(self):return json.dumps(asdict(self))
    @classmethod
    def load(cls,text):
        try:
            data=json.loads(text);m=cls(**{k:v for k,v in data.items() if k in cls.__dataclass_fields__});return m if m.valid() else cls()
        except (ValueError,TypeError,AttributeError):return cls()
