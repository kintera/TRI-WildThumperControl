from simulation.Robot import update as simulate
import sys,time,struct,math
import serial
from drivers.Serial.Transport import list_ports, open_serial
from PyQt6.QtCore import Qt,QTimer,QPointF
from PyQt6.QtGui import QPainter,QColor,QPen,QFont,QShortcut,QKeySequence
from PyQt6.QtWidgets import *
from protocol import *
from control import mix,deadzone
from control.DriveControl import select_drive, longitudinal_fraction, gamepad_throttle_preview
from control.InputSmoothing import InputSmoothing
from widgets.SensorPill import SensorPill
from control.Arming import arm_blocker, deadman_pressed, deadman_status
try: import pygame
except ImportError: pygame=None

from utils.settings_dialog import SettingsDialog
from drivers.Gamepad import Mapping
from PyQt6 import uic
from utils.paths import ui_file
from utils.settings import Settings
from theme import set_status
from pathlib import Path

class RobotWorkspaceController(QWidget):
    def __init__(self):
        super().__init__();self.preferences=Settings();self.mapping=Mapping.load(self.preferences.get("mapping","{}"))
        self.link=None;self.sim=False;self.seq=0;self.parser=Parser();self.armed=False;self.pending=0;self.arm_seq=None;self.last_rx=0;self.last_motor=0;self.last_send=0;self.held=set();self.pad=None;self.sim_heading=0.;self.sim_wh=0.;self.sim_ah=0.;self.sim_last=time.monotonic();self.motor_flags=0;self.cap=0;self.last_power=0;self.last_nav=0;self.last_gps=None;self.last_range=0;self.txbytes=self.rxbytes=0;self.txrate=self.rxrate=0;self.rate_time=time.monotonic();self.smoother=InputSmoothing();self.was_crawl=False
        if pygame: pygame.init();pygame.joystick.init()
        uic.loadUi(ui_file('robot_workspace.ui'), self)
        for page, names in [('Drive','mode speed speed_label compass attitude robotMap stick rightStick hatIndicator throttleGauge powerlabel gpsLabel'),('Telemetry','wheels drive_label energy_label'),('Diagnostics','stats log')]:
            view=uic.loadUi(ui_file(page.lower()+'_workspace.ui')); self.tabs.addTab(view,page)
            for name in names.split(): setattr(self,name,getattr(view,name))
            if page=='Drive': self.drive_view=view
        for name,fn in [('refreshButton',self.refresh),('connectButton',self.connect_serial),('simulationButton',self.start_sim),('disconnectButton',lambda: self.disconnect())]: getattr(self,name).clicked.connect(fn)
        self.mode.currentIndexChanged.connect(self.stop)
        self.mode.currentIndexChanged.connect(lambda _:self.apply_mapping())
        self.speed.valueChanged.connect(lambda x:self.speed_label.setText(f'Power limit: {x/4:.0f}%'))
        for name,key in [('spinL','q'),('forward','w'),('spinR','e'),('left','a'),('right','d'),('reverse','s')]:
            button=getattr(self.drive_view,name); button.setMinimumHeight(48); button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.pressed.connect(lambda k=key:self.press(k)); button.released.connect(lambda k=key:self.held.discard(k))
        self.drive_view.stopButton.clicked.connect(self.stop); self.drive_view.armButton.clicked.connect(self.arm)
        self.wheels.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.wheels.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.log.document().setMaximumBlockCount(200)
        self.sensor_readings={};self.sensor_times={};self.map_edit=False;self.map_backup=None
        self.robotMap.load(self.preferences.get('sensor_layout'))
        self.drive_view.mapEdit.clicked.connect(self.toggle_map)
        self.drive_view.mapAdd.clicked.connect(lambda:self.robotMap.add())
        self.drive_view.mapRemove.clicked.connect(self.robotMap.remove)
        self.drive_view.mapCancel.clicked.connect(self.cancel_map)
        self.sensor_pills={}
        self.robotMap.changed.connect(self.update_sensor_pills)
        self.deadmanLabel=self.drive_view.deadmanLabel;self.armFeedback=self.drive_view.armFeedback
        self.update_deadman_indicator()
        self.map_buttons();self.clear_telemetry();self.apply_mapping()
        self.escape_shortcut=QShortcut(QKeySequence('Escape'),self); self.escape_shortcut.activated.connect(self.stop)
        self.settings=None
        self.refresh(); self.port.setEditText(str(self.preferences.get("port",self.port.currentText())));self.baud.setCurrentText(str(self.preferences.get("baud",self.baud.currentText()))); self.timer=QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(20)
        self.tabs.currentChanged.connect(self.stop)
        QApplication.instance().applicationStateChanged.connect(lambda state:self.stop() if state!=Qt.ApplicationState.ApplicationActive else None)
    def apply_mapping(self):
        self.speed.setMaximum(self.mapping.base_power*4);self.speed.setValue(self.mapping.base_power*4)
        self.speed_label.setText(f'Power limit: {self.speed.value()/4:.0f}%')
        tank=self.mapping.drive_mode=='tank'
        self.rightStick.show();self.drive_view.rightStickTitle.show()
        self.stick.set_vertical_only(tank);self.rightStick.set_vertical_only(tank)
        self.rightStick.setEnabled(tank);self.drive_view.rightStickTitle.setEnabled(tank)
        self.drive_view.rightStickTitle.setText('Right stick' if tank else 'Right stick (inactive)')
        self.drive_view.stickTitle.setText('Left stick' if tank else 'Controller input')
    def update_deadman_indicator(self):
        text,state=deadman_status(self.mapping,self.pad,self.armed)
        if self.deadmanLabel.text()!=text:self.deadmanLabel.setText(text)
        if self.deadmanLabel.property('state')!=state:set_status(self.deadmanLabel,state)

    def update_sensor_pills(self):
        sensors=self.robotMap.sensors;ids=[s['id'] for s in sensors]
        if list(self.sensor_pills)!=ids:
            for w in self.sensor_pills.values():self.drive_view.sensorStatusPanel.remove_pill(w)
            self.sensor_pills={}
            for i in ids:
                w=SensorPill();self.drive_view.sensorStatusPanel.add_pill(w);self.sensor_pills[i]=w
        for s in sensors:self.sensor_pills[s['id']].display(s,self.robotMap.readings.get(s['id'],(3,None)))
    def map_buttons(self):
        self.drive_view.mapEdit.setText('Done' if self.map_edit else 'Edit')
        for name in ('mapAdd','mapRemove','mapCancel'):getattr(self.drive_view,name).setVisible(self.map_edit)
        self.drive_view.armButton.setEnabled(not self.map_edit)
    def toggle_map(self):
        import copy
        self.stop()
        if not self.map_edit:
            self.map_backup=copy.deepcopy(self.robotMap.sensors);self.map_edit=True
        else:
            self.preferences.set('sensor_layout',self.robotMap.sensors)
            try:self.preferences.save()
            except OSError as e:QMessageBox.warning(self,'Save failed',str(e));return
            self.map_edit=False
        self.robotMap.set_editing(self.map_edit);self.map_buttons()
    def cancel_map(self):
        self.robotMap.load(self.map_backup);self.map_edit=False;self.robotMap.set_editing(False);self.map_buttons();self.stop()
    def clear_telemetry(self):
        self.last_gps=None;self.gpsLabel.setText('GPS unavailable')
        self.sensor_readings.clear();self.sensor_times.clear();self.robotMap.set_readings();self.update_sensor_pills();self.attitude.set_attitude();self.throttleGauge.set_value(0);self.last_range=0
        self.robotMap.set_motion(0,0);self.update_deadman_indicator()
        for i,n in enumerate(['Front left','Middle left','Rear left','Front right','Middle right','Rear right']):
            for j,v in enumerate([n,'—','Unavailable']):self.wheels.setItem(i,j,QTableWidgetItem(v))
        self.compass.heading=self.compass.course=None;self.compass.update();self.ground_speed_kmh=None;self.powerlabel.setText('Battery telemetry unavailable');self.gpsLabel.setText('GPS unavailable');self.energy_label.setText('Battery energy unavailable');self.drive_label.setText('Applied motor power unavailable')
    def refresh(self): self.port.clear();self.port.addItems([p.device for p in list_ports.comports()])
    def send(self,t,p=b''):
        self.seq=(self.seq+1)&255;data=frame(t,self.seq,p)
        if self.link:
            try:
                if self.link.write(data)!=len(data):raise OSError('short write')
                self.txbytes+=len(data)
            except (OSError,serial.SerialException):self.disconnect(False)
    def stop(self,*args):
        self.armed=False;self.pending=0;self.held.clear();self.smoother.reset();self.throttleGauge.set_value(0);self.robotMap.set_motion(0,0);self.update_deadman_indicator();self.send(STOP)
    def disconnect(self,notify=True):
        if notify:self.stop()
        l,self.link=self.link,None
        if l:
            try:l.close()
            except OSError:pass
        self.sim=False;self.armed=False;self.pending=0;self.held.clear();self.smoother.reset();self.last_rx=self.last_motor=0;self.parser=Parser();self.clear_telemetry();self.status.setText('Disconnected')
    def connect_serial(self):
        self.disconnect()
        try:self.link=open_serial(self.port.currentText(),int(self.baud.currentText()));self.send(STOP);self.status.setText('Waiting for binary firmware');self.log.appendPlainText('Serial opened')
        except (OSError,ValueError,serial.SerialException) as e:self.status.setText(str(e))
    def start_sim(self):
        self.disconnect();self.sim=True;self.sim_last=time.monotonic();self.sim_heading=0.;self.sim_wh=self.sim_ah=0.
        if self.pad is not None:self.mode.setCurrentIndex(1)
        self.status.setText('SIMULATION — no hardware commands')
        self.armFeedback.setText('Simulation ready — center sticks, press ARM, then hold deadman to drive.' if self.mode.currentIndex()==1 else 'Simulation ready — press ARM. Select Gamepad to use a controller.')
    def arm(self):
        if self.map_edit or self.settings is not None or self.tabs.currentIndex()!=0:
            self.armFeedback.setText('Finish editing and return to Drive before arming.');return
        if self.sim and self.mode.currentIndex()==1 and self.pad is None:
            self.mode.setCurrentIndex(0)
        reason=arm_blocker(self.mapping,self.pad,gamepad=self.mode.currentIndex()==1,
                           simulation=self.sim,connected=bool(self.link),
                           fresh=time.monotonic()-self.last_motor<.5,fault=bool(self.motor_flags&2))
        if reason:
            self.armFeedback.setText(reason);return
        self.held.clear();self.smoother.reset();self.send(ARM);self.arm_seq=self.seq
        self.pending=0 if self.sim else time.monotonic();self.armed=self.sim;self.setFocus()
        self.armFeedback.setText('Simulation armed — hold a direction or gamepad deadman to drive.' if self.sim else 'Waiting for robot arm acknowledgment…')
    def gamepad_neutral(self):
        try:
            raw=self.mapping.axes(self.pad)
            return self.mapping.neutral(self.pad)
        except Exception:return False
    def press(self,k):
        if self.map_edit or self.settings is not None or not self.armed or self.tabs.currentIndex()!=0:return
        if self.mode.currentIndex()==0:self.held.add(k)
    def keyPressEvent(self,e):
        if e.key()==Qt.Key.Key_Escape:self.stop()
        elif e.text().lower() in 'wasdqe' and e.text() and not e.isAutoRepeat():self.press(e.text().lower())
        else:super().keyPressEvent(e)
    def keyReleaseEvent(self,e):
        if not e.isAutoRepeat():self.held.discard(e.text().lower())
    def inputs(self,now):
        if self.mode.currentIndex()==1:
            if not self.mapping.permitted(self.pad):
                if self.armed or self.pending:
                    if self.sim and self.pad is not None and self.mapping.axes(self.pad) is not None and not self.mapping.stopped(self.pad):
                        self.smoother.reset()
                    else:self.stop()
                return 0,0
            turn,throttle=self.mapping.filtered(self.mapping.axes(self.pad))
            return throttle,turn
        keys=self.held
        return int('w'in keys)-int('s'in keys),int(bool(keys&{'d','e'}))-int(bool(keys&{'a','q'}))
    def drive_commands(self,now):
        gamepad=self.mode.currentIndex()==1
        tank=gamepad and self.mapping.drive_mode=='tank'
        raw=self.mapping.axes(self.pad)
        throttle,turn=self.inputs(now)
        limit=self.mapping.power_limit(self.pad,self.speed.value()/4) if gamepad else self.speed.value()/4
        hat=self.mapping.crawl(self.pad) if self.pad is not None else (0,0)
        crawl=hat if gamepad and self.mapping.permitted(self.pad) else (0,0)
        self.hatIndicator.set_input(hat, self.armed and any(crawl) and self.speed.value()>0)
        base=self.speed.value()/4
        self.speed_label.setText(f'Power limit: {limit:.0f}% (base {base:.0f}% + boost {limit-base:.0f}%)')
        self.update_deadman_indicator()
        l,r,ceiling=select_drive(throttle,turn,limit,tank=tank,crawl=crawl,
                                 crawl_power=self.mapping.crawl_power,crawl_divisor=self.mapping.crawl_divisor,base_enabled=self.speed.value()>0)
        # Display-only request uses the same mixer and power ceiling, but does not
        # require arming/deadman. Never feed this preview into the transmit path.
        demand = (gamepad_throttle_preview(self.mapping, raw, limit, hat, self.speed.value()>0)
                  if gamepad else longitudinal_fraction(l,r))
        # Smooth final mixed bank commands, including changes in boost and steering.
        # Switching between crawl and analog starts from neutral; crawl cannot inherit boost.
        crawling=any(crawl)
        if crawling != self.was_crawl:
            self.smoother.reset()
        self.was_crawl=crawling
        l,r=self.smoother.update((l,r),now,self.mapping.smoothing_ms,
                                 ceiling=ceiling,enabled=self.armed)
        self.throttleGauge.set_value(demand, longitudinal_fraction(l,r))
        if self.mapping.drive_mode=='tank':
            self.stick.set_input((0,raw[0]) if raw else None,(0,l/400));self.rightStick.set_input((0,raw[1]) if raw else None,(0,r/400))
        else:
            self.stick.set_input(raw,((l-r)/800,(l+r)/800));self.rightStick.set_input(None,(0,0))
        self.robotMap.set_motion(l,r)
        return l,r
    def handle(self,t,p,now):
        if t==ACK and len(p)==1:
            if self.pending and p[0]==self.arm_seq and now-self.pending<.5:self.armed=True;self.pending=0;self.armFeedback.setText('Robot armed.')
        elif t==MOTOR and len(p)==MOTOR_FMT.size:
            flags,cap,l,r,*curr=MOTOR_FMT.unpack(p);self.last_motor=now;self.motor_flags=flags;self.cap=cap
            if flags&2:self.stop();self.motor_flags=flags
            elif not flags&1:self.armed=False
            for i,v in enumerate(curr):
                name=(('Left bank' if i==0 else 'Right bank' if i==3 else 'Not fitted') if cap==2 else ['Front left','Middle left','Rear left','Front right','Middle right','Rear right'][i]);self.wheels.setItem(i,0,QTableWidgetItem(name));self.wheels.setItem(i,1,QTableWidgetItem('—' if v==UNKNOWN else f'{v/1000:.2f} A'));self.wheels.setItem(i,2,QTableWidgetItem('Fault (system)' if flags&2 else 'Available' if v!=UNKNOWN else 'Unavailable'))
            self.drive_label.setText(f'Applied power: L {l} / R {r} (±400)');self.last_rx=now
        elif t==POWER and len(p)==POWER_FMT.size:
            mv,ca,mah,mwh=POWER_FMT.unpack(p);self.powerlabel.setText(f'Battery {mv/1000:.2f} V  |  {ca/100:.2f} A');self.energy_label.setText(f'Consumed {mah/1000:.3f} Ah / {mwh/1000:.3f} Wh');self.last_power=now
        elif t==NAV and len(p)==NAV_FMT.size:
            h,c,pitch,roll,s=NAV_FMT.unpack(p);self.compass.heading=h/100 if h<36000 else None;self.compass.course=c/100 if c<36000 else None;self.compass.update();self.attitude.set_attitude(pitch/100 if abs(pitch)<=18000 else None,roll/100 if abs(roll)<=18000 else None);self.ground_speed_kmh=None if s==UNKNOWN else s*.036;self.last_nav=now
        elif t==GPS and len(p)==GPS_FMT.size:
            position,sats=decode_gps(p);self.last_gps=now
            prefix='GPS (simulated)' if self.sim else 'GPS'
            self.gpsLabel.setText(f'{prefix}: no fix | {sats} satellites' if position is None else f'{prefix}: {position[0]:.6f}°, {position[1]:.6f}° | {sats} satellites')
        elif t==RANGE and len(p)==RANGE_FMT.size:
            for i,v in enumerate(RANGE_FMT.unpack(p),1):
                self.sensor_readings[i]=(3,None) if v==UNKNOWN else (1 if v<700 else 0,(v,'range'));self.sensor_times[i]=now
            self.last_range=now
        elif t==SENSOR and len(p)%4==0:
            for i,state,value in SENSOR_FMT.iter_unpack(p):
                if i and state<=3:
                    self.sensor_readings[i]=(state,None if state==3 else (value,'generic'));self.sensor_times[i]=now
    def tick(self):
        now=time.monotonic()
        try:
            if pygame:
                for event in pygame.event.get():
                    if event.type in (pygame.JOYDEVICEADDED,pygame.JOYDEVICEREMOVED):self.pad=None;self.stop()
                if self.pad is None and pygame.joystick.get_count():self.pad=pygame.joystick.Joystick(0);self.pad.init()
            if self.link:
                data=self.link.read(min(self.link.in_waiting,4096));self.rxbytes+=len(data)
                for t,s,p in self.parser.feed(data):self.handle(t,p,now)
                if now-self.last_motor>.5:
                    if self.armed or self.pending:self.stop()
                    self.status.setText('Telemetry unavailable / stale — disarmed');self.clear_telemetry()
                else:self.status.setText('FAULT — reset robot' if self.motor_flags&2 else 'Armed' if self.armed else 'Connected — disarmed')
                if now-self.last_power>1:self.powerlabel.setText('Battery telemetry unavailable / stale');self.energy_label.setText('Battery energy unavailable / stale')
                if now-self.last_nav>1:self.attitude.set_attitude();self.compass.heading=self.compass.course=None;self.compass.update();self.ground_speed_kmh=None
            if self.last_gps is not None and now-self.last_gps>3:
                self.gpsLabel.setText('GPS unavailable / stale');self.last_gps=None
            self.robotMap.set_readings({i:r for i,r in self.sensor_readings.items() if now-self.sensor_times.get(i,0)<=1});self.update_sensor_pills();self.update_deadman_indicator()
            if self.pending and now-self.pending>.5:self.stop();self.armFeedback.setText('Arm acknowledgment timed out.')
            if self.settings is not None: self.settings.update_pad(self.pad)
            if self.mapping.stopped(self.pad) and (self.armed or self.pending):self.stop()
            l,r=self.drive_commands(now)
            if now-self.last_send>=.04:
                self.last_send=now
                if self.armed or self.pending:self.send(DRIVE,struct.pack('<hh',l,r))
                if self.sim:
                    simulate(self,now,l,r)
            if now-self.rate_time>=1:
                dt=now-self.rate_time;self.txrate=self.txbytes/dt;self.rxrate=self.rxbytes/dt;self.txbytes=self.rxbytes=0;self.rate_time=now
            set_status(self.status, "error" if self.link and self.motor_flags&2 else "ok" if self.armed else "warn" if self.sim or self.link else "")
            self.stats.setText(f'TX {self.txrate:.0f} B/s | RX {self.rxrate:.0f} B/s | CRC/framing errors {self.parser.errors}\nGamepad: {self.pad.get_name() if self.pad else "none"} | Motor channels: {self.cap or "unknown"}')
        except Exception as e:self.stop();self.disconnect(False);self.log.appendPlainText(str(e));self.armFeedback.setText(f'Input or communication error: {e}')
    def show_settings(self):
        self.stop()
        if self.map_edit:
            QMessageBox.information(self,"Sensor map","Finish or cancel map editing before opening Settings.");return
        self.settings=SettingsDialog(self)
        try: self.settings.exec()
        finally:
            self.settings=None;self.stop()
    def shutdown(self):
        self.timer.stop(); self.disconnect()
    def closeEvent(self,e):self.shutdown();e.accept()

