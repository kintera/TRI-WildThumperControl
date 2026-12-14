# Potential hardware changes

Motor and driver planning notes, recorded 2026-12-13. No replacement motor has
been selected or mechanically validated. The custom motherboard, interposer pin
allocation, six-channel firmware and encoder feedback are not implemented.

## Current platform

The current ATmega2560 sketch operates a dual Pololu VNH5019 shield as two
left/right motor banks, with three motors in parallel per bank. XBee S1
transparent serial uses Serial1 at 19200 baud. The dashboard currently displays
software commands, not encoder-measured wheel motion. See the
[current firmware guide](../firmware/WildThumper/README.md).

Existing motor dimensions supplied by the owner:

| Dimension | Existing Wild Thumper motor |
|---|---:|
| Body diameter | 25 mm |
| Output shaft diameter | 4 mm |
| Output shaft length | 10 mm |
| Total length, including output shaft | 68 mm |

Confirm the installed gearbox ratio before ordering any partial replacement.
The owner can modify the existing holders or design and 3D print new mounts.
This makes custom mounting feasible, but does not establish a verified fit.

## Motor candidates

Figures below are manufacturer/seller specifications at the stated voltage.
Stall torque and stall current are not normal working conditions or continuous
output ratings. Differences in rated voltage also prevent treating these as
direct efficiency comparisons.

| Candidate | Voltage | Gear ratio | No-load speed | Stall torque | Stall current | Encoder | Assessment |
|---|---:|---:|---:|---:|---:|---|---|
| [DAGU RS003A-encoder](https://www.robotshop.com/products/dagu-wild-thumper-encoders-rs003-enco-w-motor-751) | 6 V RS003A reference; verify encoder revision | 75:1 | 133 RPM RS003A reference | Verify encoder assembly | Verify encoder assembly | Dual Hall channels | Candidate for feedback while retaining the existing motor family; match installed gearing. |
| [Pololu #3476](https://www.pololu.com/product/3476) | 12 V | 62.5:1 | 220 RPM | 4.6 kg·cm | 1.6 A | No | Smaller 20 mm option; lower torque makes it a less attractive choice for this terrain platform. |
| [Pololu #4846](https://www.pololu.com/product/4846/specs) | 12 V | 74.83:1 | 130 RPM | 22 kg·cm, extrapolated | 5 A | 48 counts/motor revolution | Leading candidate for evaluating a complete 12 V drivetrain conversion. |
| [Pololu #3206](https://www.pololu.com/product/3206/specs) | 12 V | 74.83:1 | 130 RPM | 22 kg·cm, extrapolated | 5 A | No | Matching non-encoder option for wheels initially operated without individual feedback. |

### DAGU RS003A reference

[Jameco's RS003A listing, part 2150491](https://www.jameco.com/z/RS003A-Dagu-HiTech-Electronic-Motor-Geared-75-1-Ratio-133-RPM-6V-Steel-Gears-4mm-Shaft_2150491.html)
provides a published reference for the owner's 133 RPM correction:

| Specification | Jameco RS003A listing |
|---|---:|
| Rated voltage | 6 V; maximum 7.5 V |
| Gear ratio | 75:1 nominal; 74.8:1 in the description |
| Listed output speed | 133 RPM, +/-5% |
| No-load current | 350 mA |
| Stall current | 5.5 A |
| Listed stall torque | 12 kg·cm |
| Output shaft | 4 mm D-shaft |

This is a base-motor listing, not confirmation that the separately sold
RS003A-encoder assembly has identical electrical specifications. Confirm that
assembly's exact motor revision before sizing its supply or protection. Jameco
also labels some fields differently in its structured specifications; the values
above follow its product overview and are not bench measurements.

For a separate comparison, Pololu lists the original 75:1 chassis motors at 160 RPM
no-load, 11 kg·cm stall torque and 6.6 A stall current at 7.2 V. Those reference
figures do not establish the exact motor revision installed on this chassis.
The Jameco 133 RPM figure is associated with a 6 V motor listing, while Pololu's
160 RPM reference is specified at 7.2 V; retain those voltage conditions when
comparing them.
[Original chassis specifications](https://www.pololu.com/product/1563).

### Pololu #4846 fit and operating limits

- Approximately 25 mm body diameter; 4 mm D-shaft extending 12.5 mm.
- The stated 69 mm length excludes the output shaft: approximately 81.5 mm
  overall, about 13.5 mm longer than the owner's existing motor measurement.
- Encoder resolution is approximately 3592 counts/output revolution when both
  edges of both channels are counted. Encoder supply should be 5 V for direct
  Mega inputs; keep this separate from motor power.

Sources: [#4846 specifications](https://www.pololu.com/product/4846/specs) and
[encoder documentation](https://www.pololu.com/product/4846#tab-description).

The 22 kg·cm figure must not be used as a permissible operating torque. Pololu
recommends gearbox loads no greater than 4 kg·cm continuously or 8 kg·cm
intermittently; motor heating also constrains usable output. The intended load,
skid turns and climbs need testing against those limits.
[Manufacturer operating guidance](https://www.pololu.com/product/4846).

Prototype a mount around the actual motor. Check gearbox support, mounting
holes, hub engagement, wheel offset and clearance for the encoder and cable
through the full suspension travel. Provide strain relief and retention without
loading the encoder cap or deforming the motor can. Material selection and
printed-part strength require a loaded temperature/vibration test.

## Encoder rollout

One matching encoder motor on each side can provide bank speed feedback and
basic wheel odometry. Corresponding middle-wheel positions are an initial
candidate, subject to contact and clearance testing. A sampled wheel can slip or
lift, so its speed is not a guaranteed measurement of chassis travel.

Six encoders would allow per-wheel speed comparison and, with six independent
drivers, individual wheel speed loops. Encoders measure rotation; GNSS/IMU data
would still be useful for correcting accumulated odometry error and slip.

Possible complete 12 V configurations:

- Two #4846 motors, one per side, plus four matching #3206 motors: bank feedback
  initially, with independent electrical outputs if six drivers are fitted.
- Six #4846 motors: hardware prepared for individual wheel feedback.

Do not mix the proposed 12 V motors with the original low-voltage motors on a
shared supply, or assume that matching nominal gearbox ratios makes different
motor families speed-matched. A partial stock-family encoder upgrade is a
separate option from the complete 12 V conversion.

## Six-channel driver motherboard

The owner already has single-channel VNH5019 carrier boards. These can prototype
one driver per motor. A later motherboard could integrate six VNH5019A-E ICs,
with the controller interposer mounted centrally and the board extending across
the chassis. Driver sections would sit near their corresponding motors, spaced
apart for cooling and short motor connections. Heatsinks are planned.

The Pololu single carrier is rated for 5.5–24 V and 12 A continuous/30 A peak.
Those are carrier ratings, not automatically the ratings of a new PCB. For the
proposed motors, the arithmetic stall load at 12 V is 5 A per channel, 15 A per
three-motor bank and 30 A for six motors. None is a desired sustained load.
[Carrier specifications](https://www.pololu.com/product/1451/specs).

A custom implementation needs the supporting components and layout, not just
six ICs. Design provisions include:

- Local decoupling and short switching-current return loops at each driver.
- Main power distribution sized for the combined load, plus suitable branch
  connections, bulk capacitance and motor-transient management.
- Protected battery input and separate regulated controller/radio power.
- Independent PWM/direction, fault reporting, conditioned current-sense inputs
  and connectors for all six encoders.
- A hardware motor inhibit that defaults off during reset or interposer removal.
- PCB copper and thermal vias following each exposed pad's electrical net;
  avoid routing sensitive encoder/analog signals through motor return paths.
- Heatsink electrical isolation where needed, suspension clearance and enough
  board supports to avoid vibration or chassis flex stressing the PCB.

The IC's headline 30 A figure does not establish continuous board capacity.
Its internal protections also do not replace motor-specific overload limits.
Heatsinks supplement the PCB heat path; verify temperatures under load before
setting current limits or making service-life claims. Exposed pads are on
different nets and must not be shorted together by copper or a shared heatsink.

References: [ST VNH5019A-E datasheet](https://www.st.com/resource/en/datasheet/vnh5019a-e.pdf)
and [Pololu carrier reference schematic](https://www.pololu.com/file/0J503/VNH5019_carrier_schematic.pdf).

## Battery and software implications

An 11.1 V nominal 3S LiPo is a candidate for the 12 V motors; it reaches 12.6 V
fully charged. Validate operation at that maximum voltage and select the battery,
protection, connectors, wiring and regulated electronics supply accordingly.
Previous 2S LiFePO4 capacity/runtime discussions concerned the original drivetrain;
they are not validated runtime predictions for this conversion.

Firmware would need six motor outputs, per-wheel polarity/calibration, an
explicit PWM timer/encoder interrupt plan and overload handling. Preserve
startup disarming, hardware/software stops, local watchdog behavior and immediate
neutral handling when adding speed loops. Encoder failure must not cause a
controller to keep increasing power indefinitely.

The current binary MOTOR packet carries two applied bank commands and six
current slots; it does not carry six individual commands, wheel speeds or encoder
counts. Introduce compatible optional telemetry packets for those values rather
than silently changing the existing format. Distinguish measured wheel motion
from requested power throughout the desktop UI.

## Validation before committing to the conversion

1. Confirm the existing gear ratio, mount dimensions and full suspension envelope.
2. Fit and load-test one candidate motor and printed mount.
3. Validate one driver channel's fault handling, current measurement and cooling.
4. Verify encoder direction/counting and bounded speed-loop behavior.
5. Test the assembled system's power distribution, transients, radio-loss stop,
   controller reset/removal and loaded temperatures.
6. Measure representative driving power before estimating battery runtime.

No motor conversion, motherboard fabrication, encoder runtime test or physical
driver validation has been completed by these documentation changes.
