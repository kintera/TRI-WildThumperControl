from PyQt6 import uic
from PyQt6.QtWidgets import QDialog,QMessageBox,QCheckBox,QComboBox
from drivers.Gamepad import Mapping
from utils.paths import ui_file
from drivers.Gamepad.Learn import capture, snapshot
import time

class SettingsDialog(QDialog):
    ENUMS={'drive_mode':['arcade','tank'],'boost_rest':['negative','positive','center_positive','center_negative']}
    AXES=('throttle_axis','steering_axis','left_axis','right_axis','boost_axis')
    BUTTONS=('deadman','stop_button','dpad_up','dpad_down','dpad_left','dpad_right')
    def __init__(self,window):
        super().__init__(window);self.window=window;uic.loadUi(ui_file('settings_dialog.ui'),self);self.resize(850,660)
        self.fields={n:getattr(self,n) for n in Mapping.__dataclass_fields__};self.learning=None;self.pad=None;self.signature=None
        self.applyButton.clicked.connect(self.save);self.cancelButton.clicked.connect(self.reject);self.defaultsButton.clicked.connect(lambda:self.populate(Mapping()));self.sensorEditor.load(window.robotMap.sensors);self.sensorEditor.apply_requested.connect(self.save)
        for n in self.AXES+self.BUTTONS:getattr(self,n+'Set').clicked.connect(lambda _,n=n:self.begin_learn(n))
        self.smoothing_ms.valueChanged.connect(lambda v:self.smoothingValue.setText(f"{v} ms" if v else "Off"))
        self.crawl_power.valueChanged.connect(lambda v:self.crawl_powerValue.setText(f'{v}%'))
        for divisor in (4,3,2):
            self.crawl_divisor.addItem(f'1/{divisor} ({100/divisor:.1f}% of crawl)',divisor)
        self.crawl_divisor.currentIndexChanged.connect(self.update_crawl_example)
        self.crawl_power.valueChanged.connect(self.update_crawl_example)
        self.pad=window.pad;self.rebuild(window.pad);self.populate(window.mapping)
        self.update_crawl_example()
        self.preferredBaud.setCurrentText(str(window.preferences.get('baud',window.baud.currentText())));self.preferredPort.setText(str(window.preferences.get('port',window.port.currentText())))
    def update_crawl_example(self,*args):
        divisor=self.crawl_divisor.currentData() or 3
        power=self.crawl_power.value()
        inner=round(power*4/divisor)/4
        self.crawlRatioExample.setText(f'Forward-left: +{inner:g}% / +{power}% (left / right)')
    def rebuild(self,pad):
        for n in self.AXES+self.BUTTONS+('dpad_hat',):
            w=self.fields[n];old=w.currentData();w.clear();axis=n in self.AXES;hat=n=='dpad_hat';count=(pad.get_numaxes() if axis else pad.get_numhats() if hat else pad.get_numbuttons()) if pad else (16 if axis else 4 if hat else 32)
            if n not in ('throttle_axis','steering_axis','left_axis','right_axis','deadman'):w.addItem('Unassigned',-1)
            for i in range(count):w.addItem(f'{"Axis" if axis else "Hat" if hat else "Button"} {i}',i)
            if old is not None:self.choose(w,old)
        for w,default in ((self.previewLeftX,0),(self.previewRightX,2)):
            old=w.currentData();w.clear();w.addItem('None',-1)
            for i in range(pad.get_numaxes() if pad else 16):w.addItem(f'Axis {i}',i)
            idx=w.findData(default if old is None else old);w.setCurrentIndex(max(0,idx))
        self.signature=(pad.get_instance_id(),pad.get_numaxes(),pad.get_numbuttons(),pad.get_numhats()) if pad else None
    @staticmethod
    def choose(w,value):
        i=w.findData(value)
        if i<0:w.addItem(f'{value} (not available)',value);i=w.count()-1
        w.setCurrentIndex(i)
    def populate(self,m):
        self.learning=None
        for n,w in self.fields.items():
            v=getattr(m,n)
            if n in self.ENUMS:w.setCurrentIndex(self.ENUMS[n].index(v))
            elif isinstance(w,QComboBox):self.choose(w,v)
            elif isinstance(w,QCheckBox):w.setChecked(v)
            else:w.setValue(v)
    def begin_learn(self,n):
        if not self.pad:self.learnHint.setText('Connect a controller first.');return
        self.learning=(n,snapshot(self.pad),time.monotonic());self.learnHint.setText('Move the desired axis' if n in self.AXES else 'Press the desired button')
    def draft_mapping(self):
        return {n: self.ENUMS[n][w.currentIndex()] if n in self.ENUMS else w.currentData() if isinstance(w,QComboBox) else w.isChecked() if isinstance(w,QCheckBox) else w.value() for n,w in self.fields.items()}
    def update_pad(self,pad):
        sig=(pad.get_instance_id(),pad.get_numaxes(),pad.get_numbuttons(),pad.get_numhats()) if pad else None
        if sig!=self.signature:self.learning=None;self.rebuild(pad)
        self.pad=pad;self.device.setText(pad.get_name() if pad else 'No controller');self.live.setText('Axes: '+', '.join(f'{i}: {pad.get_axis(i):+.2f}' for i in range(pad.get_numaxes()))+'\nButtons: '+', '.join(str(i) for i in range(pad.get_numbuttons()) if pad.get_button(i))+' | Hats: '+str([pad.get_hat(i) for i in range(pad.get_numhats())]) if pad else 'Connect a gamepad.')
        draft=self.draft_mapping();draft.update(preview_left_x=self.previewLeftX.currentData(),preview_right_x=self.previewRightX.currentData())
        self.gamepadPreview.set_snapshot(pad,draft)
        self.sensorEditor.update_reading(self.window.robotMap.readings)
        if self.learning and pad:
            n,start,t=self.learning;now=snapshot(pad);found=capture(start,now,n in self.AXES)
            if found is not None:
                self.choose(self.fields[n],found)
                if n=='boost_axis':
                    rest=start[0][found];self.boost_rest.setCurrentIndex(0 if rest<-.5 else 1 if rest>.5 else 2 if now[0][found]>rest else 3)
                self.learnHint.setText(f'{n}: assigned {found}');self.learning=None
            elif time.monotonic()-t>10:self.learnHint.setText('Capture timed out. Select Set again.');self.learning=None
    def save(self):
        data={}
        for n,w in self.fields.items():data[n]=self.ENUMS[n][w.currentIndex()] if n in self.ENUMS else w.currentData() if isinstance(w,QComboBox) else w.isChecked() if isinstance(w,QCheckBox) else w.value()
        m=Mapping(**data)
        if not m.valid():QMessageBox.warning(self,'Mapping','Use distinct drive axes, boost axis and button assignments. Check power and dead zone limits.');return
        try:layout=self.sensorEditor.values()
        except ValueError as e:QMessageBox.warning(self,'Sensors',str(e));return
        self.window.stop();prefs=self.window.preferences;previous=prefs.user.copy();prefs.set('mapping',m.dump());prefs.set('baud',self.preferredBaud.currentText());prefs.set('port',self.preferredPort.text());prefs.set('sensor_layout',layout)
        try:prefs.save()
        except OSError as e:prefs.user=previous;QMessageBox.warning(self,'Settings',str(e));return
        self.window.robotMap.load(layout);self.window.update_sensor_pills();self.window.mapping=m;self.window.apply_mapping();
        if not self.window.link:
            self.window.port.setEditText(self.preferredPort.text());self.window.baud.setCurrentText(self.preferredBaud.currentText())
        self.accept()
