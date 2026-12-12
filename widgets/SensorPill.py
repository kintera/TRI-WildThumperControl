from PyQt6.QtWidgets import QLabel
from PyQt6.QtCore import Qt
from theme import set_status
from utils.sensor_layout import format_value
class SensorPill(QLabel):
    def __init__(self,parent=None):
        super().__init__(parent);self.setProperty('role','SensorStatusPill');self.setAlignment(Qt.AlignmentFlag.AlignCenter);self._last=None
    def display(self,s,reading):
        state,value=reading;key=(s['id'],state,format_value(s,value))
        if key==self._last:return
        self._last=key;self.setText(f'● S{s["id"]} : {key[2]}');set_status(self,('ok','warn','error','')[state]);self.setToolTip(('Clear','Hazard detected','Movement blocked','Offline')[state])
