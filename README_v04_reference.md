# Wild Thumper v0.4

Qt Designer layout refactor of v0.3. Launch from this directory with `python WildThumper.py`. On Manjaro install `python-pyqt6 python-pyserial python-pygame` with pacman.

UI files in ui/ own layouts; theme.py owns colors and QSS; application/ binds events; widgets/ draws instruments; protocol/ defines the unchanged WT Binary v1; control/ contains the mixer; drivers/ contains serial and gamepad mapping; simulation/ contains synthetic telemetry. Settings are saved in the Qt application configuration directory, not in the source tree. XBee transparent serial is supported; API mode and Wi-Fi are placeholders. Existing Arduino firmware is unchanged.

Use Simulation before connecting hardware. Bench test with wheels clear of ground and an independent hardware stop. The existing firmware is two-channel only. No altitude sensor or six-channel firmware is implemented.

Tests: `python -m unittest discover -s tests -v`. Qt runtime and RF hardware validation are outstanding if dependencies are absent. Exact ViavTestPy source was not available; this follows the agreed proposed layout.

# Wild Thumper Control Station v0.2 — development prototype

A PyQt6 PC controller and matching compact binary Arduino Mega firmware. Legacy source and v0.1 ASCII firmware retained. STM32F303/Nucleo interposer, six-driver PCB and sensor hardware are future targets, not implemented hardware backends.

## Run on Manjaro

    sudo pacman -S python-pyqt6 python-pyserial python-pygame
    cd controller
    python main.py

Windows/other platforms: install requirements.txt into a suitable Python environment. `python -m unittest discover -v` from controller runs pure Python tests. Click Simulation for synthetic six-wheel telemetry without a serial port. Click ARM, choose touch/keyboard or timed movement; gamepad requires button 4 (generic SDL mapping; verify before use). Escape or STOP disarms; changing tabs/mode or losing application focus disarms. Timed movements are PC-scheduled (not yet onboard); link watchdog remains independent. Gamepad mapping is not calibrated and button numbering varies. Simulation is not a physics model.

## Bench firmware

Open firmware/WildThumper/WildThumper.ino with Arduino Mega 2560 selected. Requires original DualVNH5019MotorShieldMega.h library (not supplied). Serial1 at 19200 baud, matching both XBee transparent-mode UART configurations; for USB bench testing use Serial instead. Do not flash onto a different wiring arrangement. Existing polarity retained (M1=-right, M2=left). The sketch is for existing dual-channel driver only. Six-wheel, battery and navigation telemetry in simulation are synthetic; live hardware only reports bank currents. Test with wheels raised, current-limited supply, independent hardware motor disable and verified polarity before ground testing. STOP commands set zero PWM; this is not a certified emergency stop. No authentication, session nonce, replay-proof protocol, or hardware E-stop implementation yet. Use isolated bench setup; do not use unattended or in public. Radio delay/retry behavior must be tested. Firmware is not compiled against actual library in this release.

## Protocol

Transparent serial transport (not XBee API mode). All integer fields little endian. Frame: A5 5A | payload length (0–48) | type | sequence | payload | CRC16-CCITT-FALSE (poly 1021 init FFFF, over length/type/sequence/payload). 7 bytes overhead. CRC detects accidental corruption, not authentication. Each sender has its own modulo-256 sequence; firmware rejects duplicate/out-of-order DRIVE within an arm period. STOP always accepted. ARM resets targets to zero and returns an ACK. A fresh session/nonce and authentication are future work. 250 ms robot watchdog on accepted drive packets, 500 ms PC motor telemetry timeout, explicit rearm. 50 ms firmware inter-byte parser timeout. Parser drops malformed frames. PC sends neutral while awaiting arm acknowledgment. Current firmware latches faults until reset.

| Type | ID | Payload | Planned cadence |
|---|---:|---|---|
| ARM | 1 | empty | on request |
| STOP | 2 | empty | on request |
| DRIVE | 3 | int16 left,right (-400..400) | up to 25 Hz |
| ACK | 4 | uint8 echoed ARM seq | on arm |
| MOTOR | 16 | uint8 flags (bit0 armed, bit1 fault), uint8 capability (2 or 6), int16 applied L,R, uint16 currents[6] mA | 10 Hz |
| POWER | 17 | uint16 mV, int16 current in 10 mA units, uint32 consumed mAh, uint32 consumed mWh | 5 Hz future |
| NAV | 18 | uint16 heading and course centidegrees, int16 pitch and roll centidegrees, uint16 speed cm/s | 10 Hz future |

Unknown current, heading, course and speed: 65535. Motor slots FL ML RL FR MR RR; capability 2 maps slot 0 to left bank and slot 3 to right bank, others unknown. Heading and course require validated sensor feedback; no derived course from compass alone. POWER and NAV are decoded by GUI but not emitted by bench firmware. No individual wheel PWM/fault/speed telemetry in this protocol revision; future extension should use new packet types.

Budget: DRIVE 11*25=275 B/s; MOTOR 25*10=250 B/s; POWER 19*5=95 B/s; NAV 17*10=170 B/s. Total nominal 790 B/s application framed traffic, 7.9 kbps UART 8N1 equivalent, before RF overhead. No separate heartbeat: DRIVE also serves as keepalive. 19200 baud is initial target; RF throughput and queue delay need measurement. 115200 selectable only when robot and radios match. No measured throughput improvement yet.

## Status

Python protocol and drive-mixing unit tests pass; Python syntax checked. GUI runtime, serial loopback, Arduino build, radio and physical motor tests remain unverified. Future: STM32 hardware backend, six MD15A output channels, onboard timed movement, full telemetry, safe session establishment, API-mode transport and hardware protection.

## v0.3 controller update

Launch as before: `cd controller && python main.py`. The Drive page now contains compass, terrain attitude (pitch/roll, not elevation), and input-vector gauges. Blue shows the mapped stick before dead-zone filtering, green shows the armed and power-limited requested input, not measured wheel motion. Navigation becomes unavailable when telemetry expires. Simulation supplies synthetic pitch/roll; the existing Mega firmware still does not transmit navigation. The binary protocol and firmware are unchanged from v0.2.

Settings provides manual SDL axis/button indexing, live input inspection, inversion, dead zone, deadman and optional stop-button assignment. Apply & save disarms the robot and persists the mapping using QSettings. The first detected joystick is used; verify mapping for each controller before arming. Keyboard controls remain WASD/QE and Escape. The separate QSS is a provisional industrial theme, not a verified ViavPy match: actual ViavPy source was unavailable. GUI rendering and real gamepad/serial operation were not tested in the build environment (PyQt6, pygame and pyserial unavailable). Do not deploy on moving hardware until bench safety testing succeeds.
