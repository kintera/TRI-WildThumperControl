# Mega 2560 motor-only firmware

Open `WildThumper.ino` in Arduino IDE. This sketch connects the current PC
Control Station to an ATmega2560 and a Pololu **Dual VNH5019 Motor Driver
Shield**. It drives two banks; the PC performs arcade/tank mixing, crawl,
boost and input smoothing. The robot applies a local ramp and link watchdog.

## Build and upload

1. Install **Arduino AVR Boards** and select **Arduino Mega or Mega 2560**,
   processor **ATmega2560**, and the board's USB port.
2. In Library Manager install **DualVNH5019MotorShield by Pololu**, version
   3.0.0 or later. The previous custom `DualVNH5019MotorShieldMega.h` is no
   longer required.
3. Set `WT_MEGA_REWIRED_SHIELD` in the sketch to match the physical wiring
   below. The default is `1`, retaining the project's older Mega wiring
   assumption; confirm this before upload. Select `0` for an unmodified shield.
4. Leave `WT_USB_SERIAL` at `0` for the XBee S1 / Serial1 connection.
   Set it to `1` only to control directly over USB instead of the radio.
5. Upload, then select the **PC-side XBee adapter** serial port and **19200**
   baud in Control Station. Select Connect, wait for motor status, then ARM.
   In gamepad mode, center the controls and hold the configured deadman to arm.

The protocol is binary. Arduino Serial Monitor text commands such as `ARM`
will not control this sketch. Keep the selected control UART free of debug text.

## Shield wiring

Both configurations use M1 INA/INB = pins 2/4 and M2 INA/INB = pins 7/8.

| Signal | Rewired Mega (`1`, default) | Unmodified shield (`0`) |
|---|---:|---:|
| M1 PWM | 11 | 9 |
| M2 PWM | 12 | 10 |
| M1 EN/DIAG | 6 | 6 |
| M2 EN/DIAG | 5 | 12 |
| M1 CS / M2 CS | A0 / A1, unused | A0 / A1, unused |

These are alternative wiring profiles. Changing the setting does not physically
reroute a shield. Verify any cut traces/jumpers on the older Mega installation.
M1 is the **right bank**, M2 the **left bank**. Existing polarity is retained:
right is inverted and left is normal. `RIGHT_POLARITY` and `LEFT_POLARITY`
allow correction after checking each bank with wheels raised.

The official library uses Arduino `analogWrite` on the Mega; this build does
not retain the custom library's 20 kHz timer setup. No current sensing is enabled.
See [Pololu's library documentation](https://github.com/pololu/dual-vnh5019-motor-shield)
and [shield connections](https://www.pololu.com/docs/0J49/3.c).

## XBee S1 connection

Use the two radios in transparent serial mode (`AP=0`), with matching PAN/channel
and destinations configured to address each other. Set both UARTs to **19200,
8 data bits, no parity, 1 stop bit**. Disable sleep and UART flow control for
this basic three-wire UART setup. Save the settings in XCTU. The sketch does
not configure the radios; it sends the application's WT Binary v1 frames.

| Mega 2560 | Robot-side carrier signal |
|---|---|
| TX1, pin 18 | DIN, through carrier's input level conditioning |
| RX1, pin 19 | DOUT |
| GND | GND |

The exact SparkFun carrier model is still to be confirmed. The **XBee Explorer
Regulated WRL-11373** provides 5 V input regulation and serial level shifting;
other breakout/USB/shield models can differ. Use that carrier's documented
power input and logic levels. Do not apply Mega 5 V TX directly to a bare XBee
DIN pin, and do not assume every carrier pad is level shifted. If using a shield
that routes UART to pins 0/1, it must be rerouted to 18/19 for this configuration.

References: [Digi S1 user guide](https://docs.digi.com/resources/documentation/digidocs/pdfs/90000982.pdf),
[SparkFun Explorer Regulated](https://www.sparkfun.com/sparkfun-xbee-explorer-regulated.html),
[Arduino Mega interfaces](https://store.arduino.cc/products/arduino-mega-2560-rev3).

## Behavior and telemetry

- Starts disarmed. ARM zeros both banks and acknowledges the request.
- DRIVE is signed left/right power in the range -400 through +400, at 25 Hz.
- STOP and a two-bank neutral request zero PWM immediately. STOP disarms;
  neutral keeps the session armed. Zero PWM coasts; it is not active braking.
- A 250 ms gap without an accepted DRIVE disarms and zeros both outputs.
  Duplicate/old sequences and invalid CRCs do not refresh that watchdog.
- Shield faults latch until board reset and prevent rearming.
- Normal commands ramp by 12 units per 10 ms; reversals pass through zero.
- MOTOR status is sent at 10 Hz, capability 2, with armed/fault flags and
  applied software bank commands. All six current fields are **unavailable**.
  These commands are not encoder feedback or measured wheel speed.
- No POWER, NAV, GPS, range or generic sensor packets are emitted. Battery,
  compass, tilt and sensor readings remain unavailable in the PC dashboard.

First verify motor polarity and radio-loss stopping with wheels raised and an
independent motor-power disconnect. The radio protocol does not authenticate
commands; its CRC and sequence checks detect corruption/order, not hostile
senders. Software STOP is not a hardware emergency stop.

## Optional later IMU

The available [Pololu #1268 MinIMU-9 v2](https://www.pololu.com/product/1268)
contains an L3GD20 gyro and LSM303DLHC accelerometer/compass. It is the preferred
candidate for a later attitude/heading build. It is **not enabled by this sketch**.

For that carrier, future wiring is Mega **5 V to VIN**, **GND to GND**,
**20/SDA to SDA**, **21/SCL to SCL**. Leave **VDD unconnected** when powering VIN.
Its regulator and I2C level shifting support this 5 V arrangement. Keep its
compass away from motor wiring; calibration and attitude estimation remain
future work. The SparkFun 5DOF board needs its exact part number identified
before selecting power, wiring or software.

## Validation

`python -m unittest discover -s tests -v` includes host-compiled tests of this
actual sketch, with fake serial, time and motor hardware. Both wiring/transport
build configurations are checked. These verify framing, command ranges,
arming, watchdog, faults, sequence wrap, stops, ramping and motor-only telemetry.
They require `g++`. They do not validate the actual Pololu implementation,
Arduino preprocessing, AVR compilation, pin routing, radio or physical motors.
No Arduino CLI/AVR toolchain is installed in the current development environment.
