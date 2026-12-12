from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QPainter, QColor, QPen
from PyQt6.QtWidgets import QWidget
from theme import COLORS

class Throttle(QWidget):
    """Mixed longitudinal demand; secondary marker is the gated/smoothed command."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(100,160)
        self.setMaximumWidth(120)
        self.value=0.0
        self.command=0.0
        self.setToolTip('Mixed forward/reverse demand including boost; blue line and Cmd show the smoothed command, not measured speed.')

    def set_value(self,value,command=0.0):
        self.value=max(-1.,min(1.,float(value)))
        self.command=max(-1.,min(1.,float(command)))
        self.update()

    def paintEvent(self,event):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(self.width()/2,0)
        top=24; bottom=self.height()-60; mid=(top+bottom)/2; half=(bottom-top)/2
        p.setPen(QPen(QColor(COLORS['C13']),1)); p.setBrush(QColor(COLORS['C7']))
        p.drawRoundedRect(QRectF(-15,top,30,bottom-top),5,5)
        end=mid-self.value*half
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(COLORS['C15'] if self.value>=0 else COLORS['reverse']))
        p.drawRect(QRectF(-13,min(mid,end),26,abs(end-mid)))
        p.setPen(QPen(QColor(COLORS['C3']),2)); p.drawLine(-20,int(mid),20,int(mid))
        marker=mid-self.command*half
        p.setPen(QPen(QColor(COLORS['C5']),3)); p.drawLine(-18,int(marker),18,int(marker))
        for y,t in [(top-20,'FWD'),(mid-10,'0'),(bottom+2,'REV')]:
            p.setPen(QColor(COLORS['C3'])); p.drawText(QRectF(20 if t=='0' else -48,y,20 if t=='0' else 96,20),Qt.AlignmentFlag.AlignCenter,t)
        p.drawText(QRectF(-48,self.height()-38,96,18),Qt.AlignmentFlag.AlignCenter,f'{self.value*100:+.0f}%')
        p.setPen(QColor(COLORS['C5']))
        p.drawText(QRectF(-48,self.height()-19,96,18),Qt.AlignmentFlag.AlignCenter,f'Cmd {self.command*100:+.0f}%')
        p.end()
