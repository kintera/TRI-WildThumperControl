import math
from PyQt6.QtCore import QPointF,QRectF,Qt
from PyQt6.QtGui import QColor,QPen
from .Instrument import Instrument
from theme import COLORS

class Proximity(Instrument):
    """Six directional range readings, mm; None means unavailable, not clear."""
    def __init__(self):
        super().__init__(); self.ranges=[None]*6
    def set_ranges(self,values=None):
        self.ranges=list(values) if values is not None else [None]*6
        self.update()
    def paintEvent(self,event):
        p=self.painter(); p.setPen(QPen(QColor(COLORS['C13']),1)); p.setBrush(QColor(COLORS['C7']))
        p.drawEllipse(QPointF(0,0),82,82)
        p.setBrush(Qt.BrushStyle.NoBrush); p.drawEllipse(QPointF(0,0),50,50)
        for i,(name,angle) in enumerate(zip(('F','FR','RR','B','RL','FL'),(0,60,120,180,240,300))):
            a=math.radians(angle); dx,dy=math.sin(a),-math.cos(a); value=self.ranges[i]
            color=COLORS['C13'] if value is None else COLORS['reverse'] if value<300 else COLORS['C12'] if value<700 else COLORS['C15']
            p.setPen(QPen(QColor(color),3)); p.drawLine(QPointF(dx*27,dy*27),QPointF(dx*47,dy*47))
            p.setPen(QColor(COLORS['C3'])); p.drawText(QRectF(dx*73-27,dy*73-15,54,30),Qt.AlignmentFlag.AlignCenter,name+'\n'+('—' if value is None else f'{value/1000:.1f}m'))
        p.setPen(QPen(QColor(COLORS['C13']),1)); p.setBrush(QColor(COLORS['C1'])); p.drawRoundedRect(QRectF(-12,-23,24,46),4,4)
        p.setPen(QColor(COLORS['C5'])); p.drawText(QRectF(-12,-23,24,20),Qt.AlignmentFlag.AlignCenter,'↑')
        if all(v is None for v in self.ranges):
            p.setPen(QColor(COLORS['C14'])); p.drawText(QRectF(-100,87,200,18),Qt.AlignmentFlag.AlignCenter,'No sensor data')
