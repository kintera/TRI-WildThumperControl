from theme import COLORS
import math
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QPainterPath, QFont
from PyQt6.QtWidgets import QWidget

from .Instrument import Instrument
class Attitude(Instrument):
    def __init__(self, parent=None):
        super().__init__(parent); self.pitch=self.roll=None
    def set_attitude(self,pitch=None,roll=None):
        self.pitch,self.roll=pitch,roll; self.update()
    def paintEvent(self,event):
        p=self.painter(); p.setPen(QPen(QColor(COLORS["hud_ring"]),2)); p.setBrush(QColor(COLORS["C7"])); p.drawEllipse(QPointF(0,0),80,80)
        if self.pitch is None or self.roll is None:
            p.setPen(QColor(COLORS["C8"])); p.drawText(QRectF(-80,-20,160,40),Qt.AlignmentFlag.AlignCenter,'TILT N/A'); p.end(); return
        p.save(); clip=QPainterPath(); clip.addEllipse(QPointF(0,0),78,78); p.setClipPath(clip); f=QFont();f.setPixelSize(10);p.setFont(f); p.rotate(-self.roll); p.translate(0,max(-90,min(90,self.pitch))*2)
        p.fillRect(QRectF(-400,-400,800,400),QColor(COLORS["C9"])); p.fillRect(QRectF(-400,0,800,400),QColor(COLORS["C10"])); p.setPen(QPen(QColor(COLORS["C11"]),2)); p.drawLine(QPointF(-300,0),QPointF(300,0))
        for a in range(-80,81,10):
            if a: p.drawLine(QPointF(-20,-a*2),QPointF(20,-a*2)); p.drawText(QPointF(25,-a*2+4),str(a))
        p.restore(); p.setPen(QPen(QColor(COLORS["C12"]),3)); p.drawLine(QPointF(-48,0),QPointF(-12,0)); p.drawLine(QPointF(12,0),QPointF(48,0)); p.drawEllipse(QPointF(0,0),3,3)
        p.setPen(QColor(COLORS["C3"])); f=QFont();f.setPixelSize(12);p.setFont(f); p.drawText(QRectF(-100,83,200,19),Qt.AlignmentFlag.AlignCenter,f'P {self.pitch:+.1f}°  R {self.roll:+.1f}°')

        p.end()
