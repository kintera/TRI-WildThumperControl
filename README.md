# Wild Thumper Control Station v0.5 — development

![Wild Thumper Control Station splash artwork](assets/splash_background.png)

Run `python main.py`. Startup checks every dependency in `requirements.txt` before importing the GUI. If a dependency cannot be imported, the application lists the affected packages and prints the install command for the current Python interpreter, then exits with status 1. It never installs dependencies automatically.

Standard installation: `python -m pip install -r requirements.txt`. On Manjaro, prefer system packages (no virtual environment required):
`sudo pacman -S python-pyqt6 python-pygame python-pyserial`.

Select Simulation for offline testing. The dashboard contains compass, aviation attitude, stick and signed throttle, and an editable robot map on the right. The template's purple theme and uppercase UI directory are retained.

## Basic Mega 2560 firmware

The [motor-only Arduino sketch and setup guide](firmware/WildThumper/README.md)
support an ATmega2560, dual Pololu VNH5019 motor shield and XBee S1 transparent
serial link at 19200 baud. The sketch uses the official Pololu library, reports
motor status without sensor readings, and retains arming, STOP, fault latching
and a 250 ms drive watchdog. Confirm the shield wiring profile before upload.
The guide also records the available MinIMU-9 v2 as a future expansion.

## Potential hardware changes

See the [hardware planning notes](hardware/potential_hardware_changes.md) for
candidate motors, encoder feedback, custom motor mounts and a proposed
motherboard with six VNH5019 driver channels. These changes are under evaluation;
the current firmware still controls two motor banks.

## Map editing
- Edit disarms the robot and prevents arming while the editor is open.
- Drag a pill to reposition it. Drag a cone separately (Shift+drag prioritizes cones); dragging a cone unlinks it.
- Right-click a pill or cone to rotate in 5° or 45° steps, link/unlink, configure, duplicate or remove. Mouse wheel rotates the selected part in 5° steps.
- Double-click to configure sensor type, units, directional flag, pill/cone angles, cone length and spread. Right-click blank canvas or Add to create a sensor. Remove or Delete removes the selection.
- Done saves the layout in the user's WildThumper/settings.json; Cancel restores the prior layout. Up to 32 display sensors, with IDs 1–255. Layout changes do not configure physical sensors or disable safety interlocks.
- Pill and dashed translucent cone colors represent clear, hazard, movement interlock and offline. Simulated example readings are provided for IDs 1–6 only; added IDs default offline. Simulation interlock colors are illustrative, not simulated collision protection.

## Protocol
Existing Mega firmware and binary protocol retained. NAV pitch/roll drive the passive horizon. New optional packet type 20 is a sequence of four-byte records `<BBh`: channel ID, status (0 clear, 1 hazard, 2 interlock, 3 unavailable), signed measurement. Distance in mm, temperature in centidegrees Celsius, voltage in mV, digital 0/1, light/raw integer. Max 12 records per frame; split larger groups. Status 2 must be produced by the robot's actual interlock. Legacy RANGE packet only indicates distance-based caution, not confirmed stops. Stale sensor records become offline after one second. Sensor types in UI only determine formatting; must match firmware configuration. The current firmware does not emit sensor or IMU telemetry. Robot-side inclination zeroing/calibration remains unimplemented; no fake display calibration is provided.

## Validation
`python -m unittest discover -s tests -v` and `python -m compileall -q .`. GUI runtime not tested because PyQt6/pygame/serial dependencies are unavailable here. Physical hardware not tested; bench test with wheels raised, independent hardware stop and verified mappings before operation. Existing Mega firmware supports two banks only. Optional XBee API, Wi-Fi, STM32 six-channel firmware are future work. Standard dashboard layouts are Designer XML; the sensor popup is currently constructed in Python. See README_v04_reference.md for original protocol details.

## Controller settings update (version remains 0.5)
Settings has Controller, Axes, Power / D-pad, Sensors, Communications and General tabs. Choose an axis/button from the dropdown or press Set and deliberately move the axis or press the button. The capture times out after ten seconds. Each drive axis has its own dead zone and inversion. Boost learns the resting polarity; manually verify its rest mode. The normal ceiling defaults to 50%; a separately mapped axis adds up to another 50%, capped at 100%. The dashboard slider may reduce the normal ceiling. Tank mode maps the two stick axes independently and shows two input instruments in gamepad mode. D-pad hat or individually assigned buttons override sticks at a configurable 10–25% crawl ceiling, without boost; zero dashboard power disables crawl. Deadman and arming are still required. Center drive axes and release boost/D-pad before arming with deadman held. Sensor status pills below the map show all configured IDs; scroll horizontally for larger layouts. Map pill backgrounds are semi-transparent (165/255 alpha); outlines, text and LEDs remain opaque. The sensor configuration tab provides access to the map editor; robot-side zeroing remains unsupported. No firmware changes in this update; sensor interlocks are reported, not implemented by the PC. GUI and real controller testing remain outstanding.

### Controller live test and always-visible sticks (v0.5 development)

Open Settings → Controller while disarmed. The test panel shows mapped arcade or tank inputs, dead-zone rings (ellipses for unequal X/Y thresholds, with exact axial threshold ticks), mapped D-pad and stop/deadman buttons, boost level, and all raw SDL button indices. Test left/right X dropdowns are preview-only and do not change driving assignments. The right Y axis follows the tank-right mapping. Controller-specific physical button labels vary; raw indices are intentionally shown instead of guessing Xbox/PlayStation labels. Raw values are also shown below the preview. Adjust dead zones in Axes / dead zones and return to Controller to observe the draft mapping before saving. Both dashboard sticks remain visible; the right stick is dimmed and neutral in arcade mode. Tank mode enables the right display; select Gamepad on Drive to use physical tank controls. Firmware and protocol unchanged. GUI runtime and physical controller validation still required.

### Input smoothing and simplified drive modes (v0.5 development)
Settings → Power / D-pad → Input smoothing: 0–2000 ms, default 400 ms. This is the nominal time to slew from zero to 100% motor command (a 50% target takes about 200 ms at the default). The final mixed left/right commands are limited using elapsed monotonic time at the 20 ms GUI update, before the existing 25 Hz radio transmission. It applies to arcade, tank, touch/keyboard and D-pad. A reversal passes through zero when smoothing is enabled. Lowered power ceilings are enforced immediately; entering/leaving crawl resets the filter. Neutral, disarming, deadman release, stop and disconnect bypass smoothing/reset it. The robot's existing local motor ramp and watchdog remain unchanged; PC smoothing is not a hardware safety system. Timed movement and its duration controls have been removed; touchscreen and keyboard movements now require holding a direction. Settings persist using the existing mapping storage. Both input indicators remain visible. 45 unit tests passed; Python compilation and Designer XML checks passed. GUI and hardware not tested (PyQt6 unavailable).

### Drive dashboard: D-pad / tank input

The read-only D-pad (hat) indicator sits between the left and right sticks. Purple shows physical input; green shows an armed crawl override (not motor feedback). Hat or mapped buttons override both arcade and tank modes while held. Crawl remains capped at its configured 10–25% and does not inherit boost. Both sticks remain displayed; tank uses only each mapped forward/reverse axis and displays vertical-only vectors. Right stick is dimmed in arcade. Existing smoothing, stop behavior and protocol are unchanged. Test with Simulation before connecting hardware.


## Latest drive panel additions

- Wheel motion preview showing the commanded direction for each of the six wheels.
- Deadman status indicator on the Drive workspace (green when pressed, red when released).

### Simulation arming and Drive status update
- Simulation can arm with neutral gamepad axes before the deadman is held. Movement still requires the mapped deadman; release immediately zeros the simulated commands. Physical robot arming still requires a held deadman and fresh, fault-free motor telemetry.
- If no gamepad is present, pressing ARM in simulation automatically selects Touch / keyboard.
- The Drive workspace now has a Designer-defined red/green deadman pill and an arming feedback label. Wheel command arrows appear directly on the existing robot map, pointing toward the front or rear of the chassis; they are command indicators, not encoder feedback.
- 55 headless tests passed; GUI and physical controller/robot validation remain outstanding.

### Eight-way HAT display
The drive HAT highlights exactly one of eight directions or neutral. Left/right spin in place with opposite bank commands; diagonal inputs keep both banks moving in the same direction, with the slower bank configurable to 1/4, 1/3 (default), or 1/2 of crawl speed in Settings → Power / D-pad. The configured crawl limit and smoothing still apply. The display reports commanded direction, not measured motion.

### Three-state Drive deadman indicator
Red: released or controller unavailable. Yellow: held but not armed (including pending arm acknowledgment). Green: held and armed. This is a display-only change; existing arming checks and stop logic are unchanged. Green is not a guarantee of motion or absence of sensor interlocks.

The diagonal ratio persists with the gamepad mapping; existing settings without it default to 1/3. Straight directions and spin commands are unchanged.

### Simulation input visibility fix (v0.5 development)
Simulation selects Gamepad automatically when a controller has already been detected. If connected later, select Gamepad in the Drive input selector. Raw mapped stick readings remain visible independently of the selected input source and arming state; the inactive right stick remains dimmed in arcade mode. The blue throttle marker shows raw mapped longitudinal input (mean of the two vertical axes in tank mode); the filled bar and numeric percentage show the actual smoothed command. To move in simulation, center the sticks, release boost and D-pad, arm, and hold the mapped deadman. Physical arming and motor output interlocks are unchanged. If raw readings are absent, check axis assignments and mapping validity in Settings.

### Mixed throttle gauge (v0.5 development)
The filled bar and main percentage show the signed mean of the two mixed target motor banks, including dead zones, the base ceiling and additive boost. Full forward at the default 50% ceiling reads +50%; full boost gives +100%. A spin reads zero; at 15% crawl with a 1/3 diagonal ratio, forward-left reads +10%. Boost alone does not command motion. Gamepad demand is visible even when disarmed; the blue marker and Cmd label show the separately safety-gated, smoothed PC command, not measured motion or robot acknowledgment. The preview cannot authorize movement. D-pad ignores boost. Firmware and safety/transmit paths unchanged.


## Sensor configuration editor (v0.5 development)

Open Settings → Sensors. The selector is populated from the current robot map, including previously added or removed sensors. Edit name, telemetry channel (unique ID 1–255), type, units, mounting/wiring notes, normalized pill and cone positions, independent rotations, cone spread/length, link and directional options. The read-only reading shows current telemetry if available. Apply & Save commits all settings and refreshes the map and bottom status pills; Cancel discards the staged changes. Finish or cancel map editing before opening Settings.

Save configuration exports the current draft to a standalone versioned JSON file. Load configuration validates the file and replaces the draft only after confirmation; use Apply & Save to activate it. Export does not automatically activate the draft. A configuration contains layout and metadata only, not live values or hazard/interlock states. Up to 32 sensors are supported. Sensor IDs are wire telemetry channels, not physical pin numbers. Changing display configuration never changes firmware safety interlocks.

Settings tabs scroll independently with a fixed Apply & Save / Cancel footer. A second Apply & Save button is available in the Sensors editor.

Validation: 74 unit tests passed, Python compilation and archive integrity checked. Qt runtime and physical hardware are not validated in the build environment.

### Drive workspace sensor status layout (v0.5 development)

The status pills below the robot map now wrap into additional rows according to available width, without a horizontal scroll area. The compact legend directly below the map shows Clear (green), Hazard (yellow), Blocked (red), and Offline (gray). Adding/removing sensors or loading a saved profile updates the status panel. With very large sensor profiles, the window may need to be enlarged to accommodate all rows. No robot-side changes are required.

### Sensor panel layout refinement (v0.5 development)
The map receives the available vertical space. Its background grid extends across the viewport without stretching the chassis or changing saved sensor coordinates. The legend is a compact 32-pixel maximum-height strip; the summary pills wrap into a content-height panel without a scrollbar. Existing sensor profiles are unchanged. Qt runtime verification remains required.

### Navigation display refinement (v0.5)
- Compass and Unit Tilt share equal grid cells and the same drawing scale; numerical readings are below the dial rather than overlapping the horizon.
- Visible Apply and Save labels no longer use Qt ampersand mnemonics.
- Optional GPS display shows signed latitude/longitude (decimal degrees) and satellite count. No fix, absent telemetry and stale telemetry are distinguished. Simulation supplies a clearly labeled synthetic fix at 0°, 0°.
- Optional binary GPS packet type 21, payload `<BiiB` (10 bytes): fix status 0=none, 1=2D, 2=3D; latitude and longitude in signed degrees × 10^7; satellite count. Send at 1 Hz (17 bytes/s including framing). GPS becomes stale after 3 seconds. Existing firmware does not emit this packet yet; no firmware changes were made.
- Validation: 80 tests passed, one Qt runtime test skipped (PyQt6 unavailable). GUI alignment requires visual verification on target.

### Navigation startup hotfix (v0.5 development)

Corrected both incomplete Designer `sizePolicy` elements in `UI/drive_workspace.ui` by adding the horizontal and vertical stretch children required by PyQt6 `uic.loadUi`. No navigation or drive behavior changes. Regression tests now check all Designer size policies and, when PyQt6 is installed, load every UI form. Run `python -m unittest discover -s tests -v` to validate. The actual Qt loader test requires PyQt6 and is skipped if unavailable.


### Drive layout refinement (v0.5 development)
Removed the generic navigation/ground-speed label from Drive. Battery and GPS remain above the deadman indicator. Navigation packets are still decoded; ground speed is retained in `ground_speed_kmh` for future mapping. Mapping and autonomous navigation are not implemented.

### Branding update (v0.5 development)
The approved rover badge is the application/window icon (PNG and multi-resolution ICO), and appears in the Designer-based Help/About dialog. The 960 × 540 splash uses the approved widescreen artwork with a real Qt loading bar and startup text covering the illustrated progress area. The artwork already contains the title, so no duplicate text is overlaid.


## Final splash artwork — visual test
The splash uses the approved title-free rover badge with the single standalone title above the real cyan Qt loading bar. The application icon and Help badge remain unchanged. The temporary splash testing delay has been removed. The main window appears as soon as initialization completes.

## Splash-inspired HUD theme
The centralized theme uses deep violet surfaces, cyan control accents, purple instrument rings, a technical map grid and the original badge in the header. Safety status colors and drive logic remain unchanged.
