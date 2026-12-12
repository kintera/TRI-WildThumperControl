from PyQt6.QtWidgets import QDialog,QFormLayout,QLineEdit,QComboBox,QSpinBox,QCheckBox,QDialogButtonBox
from utils.sensor_layout import TYPES,UNITS
class SensorConfigDialog(QDialog):
    def __init__(self,s,parent=None):
        super().__init__(parent);self.setWindowTitle(f"Sensor S{s['id']}");l=QFormLayout(self)
        self.name=QLineEdit(s['name']);self.type=QComboBox();self.type.addItems(TYPES);self.type.setCurrentText(s['type']);self.units=QComboBox();self.type.currentTextChanged.connect(self.fill_units);self.fill_units(s['type']);self.units.setCurrentText(s['units'])
        self.pill=QSpinBox();self.cone=QSpinBox();self.spread=QSpinBox();self.length=QSpinBox()
        for w,k in [(self.pill,'pill_angle'),(self.cone,'cone_angle'),(self.spread,'spread'),(self.length,'length')]:
            w.setRange(5 if k=='spread' else 15 if k=='length' else 0,180 if k=='spread' else 150 if k=='length' else 355);w.setSingleStep(5);w.setValue(int(s[k]))
        self.link=QCheckBox();self.link.setChecked(s['linked']);self.directional=QCheckBox();self.directional.setChecked(s['directional'])
        for label,w in [('Name',self.name),('Type',self.type),('Units',self.units),('Pill angle',self.pill),('Cone angle',self.cone),('Cone spread',self.spread),('Cone length',self.length),('Link cone',self.link),('Directional',self.directional)]:l.addRow(label,w)
        b=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel);b.accepted.connect(self.accept);b.rejected.connect(self.reject);l.addRow(b)
    def fill_units(self,t):self.units.clear();self.units.addItems(UNITS[t])
    def values(self):
        from utils.sensor_layout import snap
        return dict(name=self.name.text(),type=self.type.currentText(),units=self.units.currentText(),pill_angle=snap(self.pill.value()),cone_angle=snap(self.cone.value()),spread=max(5,min(180,round(self.spread.value()/5)*5)),length=self.length.value(),linked=self.link.isChecked(),directional=self.directional.isChecked())
