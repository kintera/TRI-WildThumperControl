"""Scalable canvas. Geometry is presentation only; never controls safety."""
import math,copy
from PyQt6.QtCore import Qt,QRectF,QPointF,pyqtSignal
from PyQt6.QtGui import QPainter,QColor,QPen,QPainterPath,QTransform,QFont
from PyQt6.QtWidgets import QWidget,QMenu,QInputDialog
from theme import COLORS,SENSOR_COLORS,SENSOR_BACKGROUNDS,SENSOR_PILL_ALPHA
from utils.sensor_layout import normalize_layout,sensor,snap,format_value,TYPES,UNITS,MAX_SENSORS

class RobotMap(QWidget):
    changed=pyqtSignal()
    def __init__(self,parent=None):
        super().__init__(parent);self.setMinimumSize(340,340);self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.sensors=normalize_layout(None);self.readings={};self.editing=False;self.selected=None;self.part='pill';self.drag=None;self.motion=(0,0)
    def set_motion(self,left,right):
        motion=(int(left),int(right))
        if motion!=self.motion:self.motion=motion;self.update()
    def load(self,data):self.sensors=normalize_layout(data);self.selected=None;self.update()
    def set_editing(self,enabled):self.editing=enabled;self.drag=None;self.update()
    def set_readings(self,readings=None):self.readings=dict(readings or {});self.update()
    def notify(self):self.changed.emit();self.update()
    def transform(self):
        scale=min(self.width()/440,self.height()/440);t=QTransform();t.translate((self.width()-440*scale)/2,(self.height()-440*scale)/2);t.scale(scale,scale);return t
    def point(self,e):return self.transform().inverted()[0].map(e.position())
    def center(self,s,part):return QPointF(s['x' if part=='pill' else 'cone_x']*440,s['y' if part=='pill' else 'cone_y']*440)
    def local(self,s,part,pos):
        t=QTransform();c=self.center(s,part);t.translate(c.x(),c.y());t.rotate(s['pill_angle' if part=='pill' else 'cone_angle']);return t.inverted()[0].map(pos)
    def cone_path(self,s):
        r=s['length'];half=s['spread']/2;path=QPainterPath(QPointF(0,0))
        for i in range(25):
            a=math.radians(-half+2*half*i/24);path.lineTo(r*math.sin(a),-r*math.cos(a))
        path.closeSubpath();return path
    def hit(self,pos,cone_first=False):
        for part in (('cone','pill') if cone_first else ('pill','cone')):
            for s in reversed(self.sensors):
                q=self.local(s,part,pos)
                if part=='pill' and QRectF(-56,-13,112,26).contains(q):return s,part
                if part=='cone' and s['directional'] and (self.cone_path(s).contains(q) or math.hypot(q.x(),q.y())<7):return s,part
        return None,None
    def move(self,s,part,p):
        x=max(.04,min(.96,p.x()/440));y=max(.04,min(.96,p.y()/440));kx,ky=('x','y') if part=='pill' else ('cone_x','cone_y');dx=x-s[kx];dy=y-s[ky]
        if s['linked'] and part=='pill':
            s['cone_x']=max(.02,min(.98,s['cone_x']+dx));s['cone_y']=max(.02,min(.98,s['cone_y']+dy))
        s[kx]=x;s[ky]=y;self.update()
    def rotate(self,s,part,delta):
        key='pill_angle' if part=='pill' else 'cone_angle';s[key]=snap(s[key]+delta)
        if part=='pill' and s['linked']:
            a=math.radians(delta);dx=s['cone_x']-s['x'];dy=s['cone_y']-s['y'];s['cone_x']=max(.02,min(.98,s['x']+dx*math.cos(a)-dy*math.sin(a)));s['cone_y']=max(.02,min(.98,s['y']+dx*math.sin(a)+dy*math.cos(a)));s['cone_angle']=snap(s['cone_angle']+delta)
        self.notify()
    def add(self,pos=None):
        if not self.editing or len(self.sensors)>=MAX_SENSORS:return
        used={s['id'] for s in self.sensors};i=next((i for i in range(1,256) if i not in used),None)
        if i is None:return
        p=pos or QPointF(220,220);s=sensor(i,max(.14,min(.86,p.x()/440)),max(.1,min(.9,p.y()/440)));self.sensors.append(s);self.selected=i;self.part='pill';self.notify()
    def remove(self):
        if self.editing:self.sensors=[s for s in self.sensors if s['id']!=self.selected];self.selected=None;self.notify()
    def mousePressEvent(self,e):
        if not self.editing:return
        p=self.point(e);s,part=self.hit(p,bool(e.modifiers()&Qt.KeyboardModifier.ShiftModifier));self.setFocus()
        if s:self.selected=s['id'];self.part=part
        if e.button()==Qt.MouseButton.RightButton:
            if s:self.popup(s,e.globalPosition().toPoint(),part)
            else:
                m=QMenu(self);a=m.addAction('Add sensor here');a.setEnabled(len(self.sensors)<MAX_SENSORS)
                if m.exec(e.globalPosition().toPoint())==a:self.add(p)
        elif e.button()==Qt.MouseButton.LeftButton and s:
            self.drag=(s,part,self.center(s,part)-p)
        self.update()
    def mouseMoveEvent(self,e):
        if self.editing and self.drag:
            s,part,offset=self.drag
            # An explicit cone drag unlocks independent cone placement.
            if part=='cone':s['linked']=False
            self.move(s,part,self.point(e)+offset)
    def mouseReleaseEvent(self,e):
        if self.drag:self.drag=None;self.notify()
    def mouseDoubleClickEvent(self,e):
        if self.editing:
            s,part=self.hit(self.point(e))
            if s:self.drag=None;self.configure(s)
    def wheelEvent(self,e):
        if self.editing:
            s=next((s for s in self.sensors if s['id']==self.selected),None)
            if s and e.angleDelta().y():self.rotate(s,self.part,5 if e.angleDelta().y()>0 else -5);e.accept();return
        super().wheelEvent(e)
    def keyPressEvent(self,e):
        if self.editing and e.key()==Qt.Key.Key_Delete:self.remove();return
        super().keyPressEvent(e)
    def configure(self,s):
        from utils.sensor_config_dialog import SensorConfigDialog
        d=SensorConfigDialog(s,self)
        if d.exec():s.update(d.values());self.notify()
    def popup(self,s,pos,part):
        m=QMenu(self);actions={}
        for label,p,delta in [('Rotate pill +5°','pill',5),('Rotate pill −5°','pill',-5),('Rotate cone +5°','cone',5),('Rotate cone −5°','cone',-5),('Rotate selected +45°',part,45),('Rotate selected −45°',part,-45)]:actions[m.addAction(label)]=(p,delta)
        m.addSeparator();link=m.addAction('Link cone to pill');link.setCheckable(True);link.setChecked(s['linked']);cfg=m.addAction('Configure sensor…');dup=m.addAction('Duplicate layout');dup.setEnabled(len(self.sensors)<MAX_SENSORS);delete=m.addAction('Remove sensor');a=m.exec(pos)
        if a in actions:self.rotate(s,*actions[a])
        elif a==link:s['linked']=not s['linked'];self.notify()
        elif a==cfg:self.configure(s)
        elif a==delete:self.remove()
        elif a==dup:
            old=copy.deepcopy(s);self.add(self.center(s,'pill')+QPointF(15,25));new=self.sensors[-1];i=new['id'];x,y=new['x'],new['y'];new.update(old,id=i,name=f'S{i}',x=x,y=y,cone_x=x,cone_y=y);self.notify()
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing);p.fillRect(self.rect(),QColor(COLORS['C7']));p.setTransform(self.transform());bounds=self.transform().inverted()[0].mapRect(QRectF(self.rect()))
        p.setPen(QPen(QColor(COLORS['hud_grid']),.45))
        # Continue the grid through the full viewport, without stretching the robot.
        for a in range(math.floor(bounds.left()/20)*20, math.ceil(bounds.right()/20)*20+1,20):
            p.setPen(QPen(QColor(COLORS['hud_major' if a%100==0 else 'hud_grid']),.65 if a%100==0 else .45))
            p.drawLine(QPointF(a,bounds.top()),QPointF(a,bounds.bottom()))
        for a in range(math.floor(bounds.top()/20)*20, math.ceil(bounds.bottom()/20)*20+1,20):
            p.setPen(QPen(QColor(COLORS['hud_major' if a%100==0 else 'hud_grid']),.65 if a%100==0 else .45))
            p.drawLine(QPointF(bounds.left(),a),QPointF(bounds.right(),a))
        p.setClipRect(bounds)
        p.setPen(QPen(QColor(COLORS['C6']),1.5));p.setBrush(QColor(COLORS['C1']));p.drawRoundedRect(QRectF(151,104,138,232),9,9)
        for y in (115,190,265):
            for x in (115,285):
                p.setPen(QPen(QColor(COLORS['C6']),1.5));p.setBrush(QColor(COLORS['C7']));p.drawRoundedRect(QRectF(x,y,40,61),6,6);p.setPen(QPen(QColor(COLORS['C0']),2))
                for k in range(5):p.drawLine(QPointF(x+5,y+7+k*10),QPointF(x+35,y+10+k*10))
        # Command direction, not encoder feedback; front is up on the map.
        for x,value in zip((135,305),self.motion):
            if not value:continue
            color=QColor(SENSOR_COLORS[0] if value>0 else SENSOR_COLORS[2]);p.setPen(QPen(color,2.5))
            for y in (145,220,295):
                d=-1 if value>0 else 1;length=12+12*min(1,abs(value)/400);tip=QPointF(x,y+d*length/2)
                p.drawLine(QPointF(x,y-d*length/2),tip);p.drawLine(tip,QPointF(x-6,tip.y()-d*7));p.drawLine(tip,QPointF(x+6,tip.y()-d*7))
        p.setPen(QColor(COLORS['C5']));p.drawText(QRectF(155,106,130,25),Qt.AlignmentFlag.AlignCenter,'▲ FRONT')
        p.setPen(QPen(QColor(COLORS['C4']),1));p.setBrush(QColor(SENSOR_BACKGROUNDS[0]));p.drawRoundedRect(QRectF(176,143,88,63),4,4);p.drawText(QRectF(176,143,88,63),Qt.AlignmentFlag.AlignCenter,'WT-MB01\nCONTROL')
        for x in (172,224):
            p.setPen(QPen(QColor(COLORS['C6']),1));p.setBrush(QColor(COLORS['C0']));p.drawRoundedRect(QRectF(x,225,44,85),4,4);p.setPen(QColor(COLORS['C3']));p.drawText(QRectF(x,225,44,85),Qt.AlignmentFlag.AlignCenter,'BAT')
        p.setFont(QFont('Sans',8));p.setPen(QColor(COLORS['C2']));p.drawText(QRectF(150,315,140,20),Qt.AlignmentFlag.AlignCenter,'WILD THUMPER 6WD')
        # Cones first, so pills always remain readable above them.
        for s in self.sensors:
            if not s['directional']:continue
            state,reading=self.readings.get(s['id'],(3,None));color=QColor(SENSOR_COLORS[state]);fill=QColor(color);fill.setAlpha(37);p.save();p.translate(self.center(s,'cone'));p.rotate(s['cone_angle']);pen=QPen(color,1.4,Qt.PenStyle.DashLine);p.setPen(pen);p.setBrush(fill);p.drawPath(self.cone_path(s));p.setPen(QPen(color,1.3,Qt.PenStyle.DashLine));r=s['length'];p.drawLine(QPointF(0,-8),QPointF(0,-r*.72));p.drawLine(QPointF(0,-r*.72),QPointF(-5,-r*.72+6));p.drawLine(QPointF(0,-r*.72),QPointF(5,-r*.72+6));
            if self.editing and self.selected==s['id']:p.setBrush(color);p.drawEllipse(QPointF(0,0),4,4)
            p.restore()
        for s in self.sensors:
            state,reading=self.readings.get(s['id'],(3,None));color=QColor(SENSOR_COLORS[state]);p.save();p.translate(self.center(s,'pill'));p.rotate(s['pill_angle']);p.setPen(QPen(QColor(COLORS['C5']) if self.editing and self.selected==s['id'] else color,2 if self.editing and self.selected==s['id'] else 1.3));pill_fill=QColor(SENSOR_BACKGROUNDS[state]);pill_fill.setAlpha(SENSOR_PILL_ALPHA);p.setBrush(pill_fill);p.drawRoundedRect(QRectF(-56,-13,112,26),13,13);p.setPen(Qt.PenStyle.NoPen);p.setBrush(color);p.drawEllipse(QPointF(-45,0),4,4);p.setFont(QFont('Sans',9,QFont.Weight.DemiBold));p.setPen(color);text=f"S{s['id']} : {format_value(s,reading)}";text=p.fontMetrics().elidedText(text,Qt.TextElideMode.ElideRight,92);p.drawText(QRectF(-36,-13,90,26),Qt.AlignmentFlag.AlignCenter,text);p.restore()
        p.end()
