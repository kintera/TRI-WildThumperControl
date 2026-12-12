from theme import COLORS
import math
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QPainterPath
from PyQt6.QtWidgets import QWidget

from .Instrument import Instrument
class Stick(Instrument):
    def __init__(self, parent=None):
        super().__init__(parent); self.raw=None; self.command=(0,0); self.vertical_only=False; self.setMinimumSize(110,150)
    def set_vertical_only(self, enabled):
        self.vertical_only=bool(enabled); self.update()
    def set_input(self,raw,command):
        self.raw,self.command=raw,command; self.update()
    def paintEvent(self,event):
        p=self.painter(); p.setOpacity(1.0 if self.isEnabled() else .32); p.setPen(QPen(QColor(COLORS["C13"]),2)); p.setBrush(QColor(COLORS["C7"])); p.drawEllipse(QPointF(0,0),76,76); p.drawLine(QPointF(-76,0),QPointF(76,0)); p.drawLine(QPointF(0,-76),QPointF(0,76))
        if self.vertical_only:
            p.setPen(QPen(QColor(COLORS['C13']),1,Qt.PenStyle.DashLine)); p.setBrush(Qt.BrushStyle.NoBrush); p.drawRoundedRect(QRectF(-10,-76,20,152),5,5)
        for x,y,t in [(0,-90,'FWD'),(0,90,'REV'),(-90,0,'L'),(90,0,'R')]:
            if self.vertical_only and t in ('L','R'): continue
            p.setPen(QColor(COLORS["C14"])); p.drawText(QRectF(x-25,y-10,50,20),Qt.AlignmentFlag.AlignCenter,t)
        for v,c in [(self.raw,COLORS["C5"]),(self.command,COLORS["C15"])]:
            if v is None: continue
            x,y=v; x=0 if self.vertical_only else x; scale=max(1,math.hypot(x,y)); end=QPointF(70*x/scale,-70*y/scale); p.setPen(QPen(QColor(c),3)); p.drawLine(QPointF(0,0),end); p.setBrush(QColor(c)); p.drawEllipse(end,5,5)
