import math
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QPainterPath
from PyQt6.QtWidgets import QWidget

class Instrument(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); self.setMinimumSize(150,150)
    def painter(self):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(self.width()/2,self.height()/2); s=min(self.width(),self.height())/210; p.scale(s,s); return p

