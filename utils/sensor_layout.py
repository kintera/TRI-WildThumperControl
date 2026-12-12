"""Portable map profile. Sensor IDs are telemetry channels, not list indices."""
import math
TYPES=['Ultrasonic','ToF','Infrared','Bumper','Cliff','Temperature','Light','Analog','Digital','Custom']
UNITS={'Ultrasonic':['m','cm','mm'],'ToF':['m','cm','mm'],'Infrared':['m','cm','mm'],'Bumper':['state'],'Cliff':['state'],'Temperature':['°C','°F'],'Light':['lx'],'Analog':['V','raw'],'Digital':['state'],'Custom':['raw']}
MAX_SENSORS=32

def snap(a):
    return int(round(float(a)/5)*5)%360

def number(v,default,lo,hi):
    try:
        n=float(v)
        return max(lo,min(hi,n)) if math.isfinite(n) else default
    except (ValueError,TypeError,OverflowError):return default

def sensor(i,x=.5,y=.5,a=0):
    return dict(id=i,name=f'S{i}',notes='',type='ToF',units='m',x=x,y=y,pill_angle=0,cone_x=x,cone_y=y,cone_angle=snap(a),spread=45,length=65,linked=True,directional=True)

def normalize_layout(data):
    if not isinstance(data,list):return [sensor(i,*p) for i,p in enumerate([(.5,.18,0),(.22,.32,315),(.78,.68,90),(.5,.82,180),(.22,.68,270),(.78,.32,45)],1)]
    out=[];used=set()
    for index,d in enumerate(data[:MAX_SENSORS],1):
        if not isinstance(d,dict):continue
        try:i=int(d.get('id',index))
        except (ValueError,TypeError,OverflowError):continue
        if not 1<=i<=255 or i in used:continue
        used.add(i);s=sensor(i);s['name']=str(d.get('name',s['name']))[:24];s['notes']=str(d.get('notes',''))[:256];s['type']=d.get('type') if d.get('type') in TYPES else 'Custom';s['units']=d.get('units') if d.get('units') in UNITS[s['type']] else UNITS[s['type']][0]
        for k in ('x','y'):s[k]=number(d.get(k),.5,.02,.98)
        for k,base in [('cone_x','x'),('cone_y','y')]:s[k]=number(d.get(k),s[base],.02,.98)
        s['pill_angle']=snap(number(d.get('pill_angle'),0,-36000,36000));s['cone_angle']=snap(number(d.get('cone_angle',d.get('angle')),0,-36000,36000));s['spread']=int(round(number(d.get('spread'),45,5,180)/5)*5);s['length']=number(d.get('length'),65,15,150);s['linked']=bool(d.get('linked',True));s['directional']=bool(d.get('directional',s['type'] not in ('Temperature','Light','Analog','Digital')));out.append(s)
    return out

def format_value(s,reading):
    if reading is None:return '—'
    raw,kind=reading;u=s['units'];t=s['type']
    if kind=='range' and t not in ('Ultrasonic','ToF','Infrared'):return f'{raw} mm'
    if t in ('Ultrasonic','ToF','Infrared'):
        return f'{raw/1000:.2f} m' if u=='m' else f'{raw/10:.1f} cm' if u=='cm' else f'{raw} mm'
    if t in ('Bumper','Cliff','Digital'):return 'Active' if raw else 'Clear'
    if t=='Temperature':return f'{raw/100*9/5+32:.1f}°F' if u=='°F' else f'{raw/100:.1f}°C'
    if t=='Light':return f'{raw} lx'
    if t=='Analog' and u=='V':return f'{raw/1000:.2f} V'
    return str(raw)
