from theme import COLORS
import math
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor,QPen,QFont
from .Instrument import Instrument

class Compass(Instrument):
    def __init__(self,parent=None):
        super().__init__(parent);self.heading=self.course=None
    def paintEvent(self,event):
        p=self.painter(); r=80
        p.setPen(QPen(QColor(COLORS['hud_ring']),2));p.setBrush(QColor(COLORS['C1']));p.drawEllipse(QPointF(0,0),r,r)
        for a in range(0,360,5):
            p.save();p.rotate(a);p.setPen(QPen(QColor(COLORS['C2']),2 if a%30==0 else 1));p.drawLine(QPointF(0,-r+3),QPointF(0,-r+(12 if a%30==0 else 6)));p.restore()
        f=QFont();f.setPixelSize(12);p.setFont(f);p.setPen(QColor(COLORS['C3']))
        for a,s in [(0,'N'),(90,'E'),(180,'S'),(270,'W')]:
            x=math.sin(math.radians(a))*(r-21);y=-math.cos(math.radians(a))*(r-21);p.drawText(QRectF(x-10,y-10,20,20),Qt.AlignmentFlag.AlignCenter,s)
        for a,color,length in [(self.course,COLORS['C4'],.63),(self.heading,COLORS['C5'],.79)]:
            if a is None:continue
            p.save();p.rotate(a);p.setPen(QPen(QColor(color),3));p.drawLine(QPointF(0,0),QPointF(0,-r*length));p.drawLine(QPointF(0,-r*length),QPointF(-7,-r*length+12));p.drawLine(QPointF(0,-r*length),QPointF(7,-r*length+12));p.restore()
        p.setPen(QColor(COLORS['C3']));p.drawText(QRectF(-100,83,200,19),Qt.AlignmentFlag.AlignCenter,'Heading unavailable' if self.heading is None else f'{self.heading:03.0f}°');p.end()
