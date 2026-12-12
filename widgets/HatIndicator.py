"""Read-only eight-way D-pad instrument; exact direction and active crawl."""
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QPen, QColor, QFont
from PyQt6.QtWidgets import QWidget
from theme import PALETTE
from control.DriveControl import HAT_DIRECTIONS

class HatIndicator(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(86, 120)
        self.setMaximumWidth(135)
        self.direction=(0,0); self.active=False

    def set_input(self, direction=(0,0), active=False):
        new=(tuple(direction), bool(active))
        if new!=(self.direction,self.active):
            self.direction,self.active=new; self.update()

    def paintEvent(self,event):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        scale=min(self.width()/110,self.height()/150)
        p.translate(self.width()/2,self.height()/2); p.scale(scale,scale)
        c=PALETTE
        f=QFont(); f.setPixelSize(16); p.setFont(f)
        for (dx,dy),(symbol,label) in HAT_DIRECTIONS.items():
            on=(dx,dy)==self.direction
            color=c['ok'] if self.active and on else c['accent_line'] if on else c['border']
            p.setPen(QPen(QColor(color),1.5)); p.setBrush(QColor(c['ok_bg'] if self.active and on else c['surface_alt'] if on else c['field']))
            rect=QRectF(dx*30-14,-dy*30-20,28,28)
            p.drawRoundedRect(rect,4,4); p.setPen(QColor(color if on else c['text_dim'])); p.drawText(rect,Qt.AlignmentFlag.AlignCenter,symbol)
        f.setPixelSize(10); p.setFont(f); p.setPen(QColor(c['ok'] if self.active else c['text_dim']))
        label=HAT_DIRECTIONS.get(self.direction,('','UNKNOWN'))[1]
        p.drawText(QRectF(-55,30,110,20),Qt.AlignmentFlag.AlignCenter,label)
        p.drawText(QRectF(-55,48,110,20),Qt.AlignmentFlag.AlignCenter,'CRAWL OVERRIDE' if self.active else 'INPUT ONLY' if any(self.direction) else 'NEUTRAL')
        p.end()
