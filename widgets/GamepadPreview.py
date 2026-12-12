"""Read-only controller test instrument. No drive commands are generated here."""
import math
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QPen, QColor, QFont
from PyQt6.QtWidgets import QWidget
from theme import PALETTE, COLORS

class GamepadPreview(QWidget):
    def __init__(self,parent=None):
        super().__init__(parent)
        self.setMinimumHeight(250)
        self.axes=[]; self.buttons=[]; self.hats=[]; self.mapping={}; self.connected=False
    def set_snapshot(self,pad,mapping):
        self.mapping=mapping; self.connected=pad is not None
        self.axes=[pad.get_axis(i) for i in range(pad.get_numaxes())] if pad else []
        self.buttons=[bool(pad.get_button(i)) for i in range(pad.get_numbuttons())] if pad else []
        self.hats=[pad.get_hat(i) for i in range(pad.get_numhats())] if pad else []
        self.update()
    def axis(self,name,invert=False):
        i=self.mapping.get(name,-1)
        if i is None or not 0<=i<len(self.axes): return 0.
        v=self.axes[i]
        return max(-1.,min(1.,v*(-1 if invert else 1))) if math.isfinite(v) else 0.
    def pressed(self,i): return 0<=i<len(self.buttons) and self.buttons[i]
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rows=max(1,(len(self.buttons)+11)//12); h=224+rows*24
        scale=min(self.width()/600,self.height()/h);p.translate((self.width()-600*scale)/2,(self.height()-h*scale)/2);p.scale(scale,scale)
        c=PALETTE; m=self.mapping
        def text(x,y,w,h,t,color='text_dim',size=10):
            p.setPen(QColor(c[color]));f=QFont();f.setPixelSize(size);p.setFont(f);p.drawText(QRectF(x,y,w,h),Qt.AlignmentFlag.AlignCenter,t)
        def shape(x,y,w,h,active=False,r=5):
            p.setPen(QPen(QColor(c['ok'] if active else c['border']),1.5));p.setBrush(QColor(c['ok_bg'] if active else c['field']));p.drawRoundedRect(QRectF(x,y,w,h),r,r)
        def stick(cx,cy,x,y,dx,dy,label):
            p.setPen(QPen(QColor(c['border']),1.5));p.setBrush(QColor(c['field']));p.drawEllipse(QPointF(cx,cy),49,49)
            p.drawLine(QPointF(cx-49,cy),QPointF(cx+49,cy));p.drawLine(QPointF(cx,cy-49),QPointF(cx,cy+49))
            # Ellipse represents unequal per-axis dead zones; guides mark the exact axial thresholds.
            p.setPen(QPen(QColor(c['warn']),1,Qt.PenStyle.DashLine));p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(cx,cy),max(1,49*dx),max(1,49*dy))
            for a in (-1,1):
                p.drawLine(QPointF(cx+a*49*dx,cy-5),QPointF(cx+a*49*dx,cy+5));p.drawLine(QPointF(cx-5,cy+a*49*dy),QPointF(cx+5,cy+a*49*dy))
            end=QPointF(cx+43*x,cy-43*y);p.setPen(QPen(QColor(COLORS['C5']),2));p.drawLine(QPointF(cx,cy),end);p.setBrush(QColor(COLORS['C5']));p.drawEllipse(end,5,5)
            text(cx-73,cy-70,146,18,label,'text',12);text(cx-73,cy+53,146,18,f'X {x:+.2f}   Y {y:+.2f}',size=11)
        # These are mapped logical axes, not assumptions about a particular controller's SDL ordering.
        tank=m.get('drive_mode')=='tank'
        if tank:
            stick(90,105,self.axis('preview_left_x'),self.axis('left_axis',m.get('invert_left')),m.get('left_deadzone',.15),m.get('left_deadzone',.15),'Left / tank')
        else:
            stick(90,105,self.axis('steering_axis',m.get('invert_steering')),self.axis('throttle_axis',m.get('invert_throttle')),m.get('steering_deadzone',.15),m.get('deadzone',.15),'Arcade stick')
        stick(510,105,self.axis('preview_right_x'),self.axis('right_axis',m.get('invert_right')),m.get('right_deadzone',.15),m.get('right_deadzone',.15),'Right / tank')
        hat=m.get('dpad_hat',-1);hx,hy=self.hats[hat] if 0<=hat<len(self.hats) else (0,0)
        text(158,30,108,20,'D-pad','text',12)
        for name,x,y,active in [('up',199,60,hy>0),('left',168,91,hx<0),('right',230,91,hx>0),('down',199,122,hy<0)]:
            on=active or self.pressed(m.get('dpad_'+name,-1));shape(x,y,28,28,on);text(x,y,28,28,{'up':'↑','down':'↓','left':'←','right':'→'}[name],'ok' if on else 'text',15)
        shape(199,91,28,28);text(199,91,28,28,'•')
        text(310,30,108,20,'Mapped buttons','text',12)
        for k,(name,label) in enumerate([('deadman','Deadman'),('stop_button','Stop')]):
            i=m.get(name,-1);on=self.pressed(i);shape(312,61+k*35,100,27,on);text(312,61+k*35,100,27,f'{label}  B{i}' if i>=0 else label+' —','ok' if on else 'text')
        b=self.axis('boost_axis');rest=m.get('boost_rest','negative');v={'negative':(b+1)/2,'positive':(1-b)/2,'center_positive':b,'center_negative':-b}.get(rest,0)
        if not self.connected or not 0<=m.get('boost_axis',-1)<len(self.axes):v=0
        v=max(0,min(1,v));shape(312,136,100,12);p.setPen(Qt.PenStyle.NoPen);p.setBrush(QColor(c['accent_line']));p.drawRoundedRect(QRectF(314,138,96*v,8),2,2);text(312,150,100,18,f'Boost {v:.0%}')
        text(10,182,580,18,'Raw buttons — every reported index lights up when pressed' if self.connected else 'Connect a controller to test inputs','text',11)
        for i,on in enumerate(self.buttons):
            x=12+(i%12)*48;y=204+(i//12)*24;shape(x,y,44,21,on);text(x,y,44,21,f'B{i}','ok' if on else 'text_dim')
        p.end()
