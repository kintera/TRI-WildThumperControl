"""Designer-backed sensor configuration editor. Draft changes never arm or control hardware."""
from copy import deepcopy
from PyQt6 import uic
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QWidget, QFileDialog, QMessageBox
from utils.paths import ui_file
from utils.sensor_layout import TYPES, UNITS, MAX_SENSORS, sensor, snap, format_value
from utils.sensor_profiles import load_profile, save_profile, validate_layout


class SensorSettings(QWidget):
    apply_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi(ui_file('sensor_settings.ui'), self)
        self.items = []
        self.index = -1
        self.loading = False
        self.sensorType.addItems(TYPES)
        self.sensorSelect.currentIndexChanged.connect(self.select)
        self.sensorType.currentTextChanged.connect(self.type_changed)
        self.addSensor.clicked.connect(self.add)
        self.removeSensor.clicked.connect(self.remove)
        self.loadProfile.clicked.connect(self.import_profile)
        self.saveProfile.clicked.connect(self.export_profile)
        self.saveSettings.clicked.connect(self.apply_requested.emit)
        self.load([])

    def load(self, items):
        self.items = deepcopy(items)
        self.index = -1
        self.rebuild(0)

    def rebuild(self, index):
        self.loading = True
        self.sensorSelect.clear()
        for s in self.items:
            self.sensorSelect.addItem(f"S{s['id']} — {s['name']} ({s['type']})")
        self.sensorSelect.setCurrentIndex(index if 0 <= index < len(self.items) else -1)
        self.loading = False
        self.index = -1
        self.select(self.sensorSelect.currentIndex())
        self.addSensor.setEnabled(len(self.items)<MAX_SENSORS)

    def select(self, index):
        if self.loading:return
        old = self.index
        try:self.commit()
        except ValueError as exc:
            self.loading=True;self.sensorSelect.setCurrentIndex(old);self.loading=False
            QMessageBox.warning(self,'Sensors',str(exc));return
        if 0<=old<len(self.items):
            s=self.items[old];self.sensorSelect.setItemText(old,f"S{s['id']} — {s['name']} ({s['type']})")
        self.index=index
        self.sensorFields.setEnabled(index>=0)
        self.removeSensor.setEnabled(index>=0)
        if index<0:return
        s=self.items[index];self.loading=True
        self.name.setText(s['name']);self.channel.setValue(s['id']);self.notes.setText(s.get('notes',''))
        self.sensorType.setCurrentText(s['type']);self.type_changed(s['type']);self.units.setCurrentText(s['units'])
        for key in ('x','y','pill_angle','cone_x','cone_y','cone_angle','spread','length'):
            getattr(self,key).setValue(s[key])
        self.linked.setChecked(s['linked']);self.directional.setChecked(s['directional']);self.reading.setText('—')
        self.loading=False

    def type_changed(self, kind):
        old=self.units.currentText();self.units.clear();self.units.addItems(UNITS.get(kind, ['raw']))
        if old in UNITS.get(kind,[]):self.units.setCurrentText(old)
        if not self.loading:self.directional.setChecked(kind not in ('Temperature','Light','Analog','Digital'))

    def commit(self):
        if self.loading or not 0<=self.index<len(self.items):return
        channel=self.channel.value()
        if any(s['id']==channel for i,s in enumerate(self.items) if i!=self.index):
            raise ValueError(f'S{channel} is already assigned to another sensor.')
        s=self.items[self.index]
        s.update(id=channel,name=self.name.text().strip() or f'S{channel}',notes=self.notes.text(),type=self.sensorType.currentText(),units=self.units.currentText(),linked=self.linked.isChecked(),directional=self.directional.isChecked())
        for key in ('x','y','cone_x','cone_y','length'):s[key]=getattr(self,key).value()
        for key in ('pill_angle','cone_angle'):s[key]=snap(getattr(self,key).value())
        s['spread']=max(5,min(180,round(self.spread.value()/5)*5))

    def values(self):
        self.commit()
        return validate_layout(self.items)

    def add(self):
        try:self.commit()
        except ValueError as exc:QMessageBox.warning(self,'Sensors',str(exc));return
        if len(self.items)>=MAX_SENSORS:return
        used={s['id'] for s in self.items};channel=next(i for i in range(1,256) if i not in used)
        self.items.append(sensor(channel));self.rebuild(len(self.items)-1)

    def remove(self):
        if self.index<0:return
        if QMessageBox.question(self,'Remove sensor','Remove this display sensor from the draft configuration?')!=QMessageBox.StandardButton.Yes:return
        i=self.index;self.items.pop(i);self.rebuild(min(i,len(self.items)-1))

    def import_profile(self):
        path,_=QFileDialog.getOpenFileName(self,'Load sensor configuration','','JSON configuration (*.json);;All files (*)')
        if not path:return
        try:items=load_profile(path)
        except (OSError,ValueError) as exc:QMessageBox.warning(self,'Load configuration',str(exc));return
        if QMessageBox.question(self,'Load configuration',f'Replace the current draft with {len(items)} sensors? Apply and Save will commit it.')!=QMessageBox.StandardButton.Yes:return
        self.load(items)

    def export_profile(self):
        try:items=self.values()
        except ValueError as exc:QMessageBox.warning(self,'Save configuration',str(exc));return
        path,_=QFileDialog.getSaveFileName(self,'Save sensor configuration','wild_thumper_sensors.json','JSON configuration (*.json)')
        if not path:return
        if not path.lower().endswith('.json'):path+='.json'
        try:save_profile(path,items)
        except (OSError,ValueError) as exc:QMessageBox.warning(self,'Save configuration',str(exc));return
        QMessageBox.information(self,'Save configuration','Sensor configuration exported. Apply and Save is separate and commits changes to this application.')

    def update_reading(self, readings):
        if self.index<0:return
        state,reading=readings.get(self.channel.value(),(3,None))
        s={'type':self.sensorType.currentText(),'units':self.units.currentText()}
        text=f'{format_value(s,reading)} — {("Clear","Hazard","Interlock","Offline")[state]}'
        if self.reading.text()!=text:self.reading.setText(text)
