/*
 * Wild Thumper Control Station: ATmega2560 + Pololu dual VNH5019.
 * Install Pololu's DualVNH5019MotorShield library (version 3.0.0 or later).
 * No external sensors; MOTOR packets report commands and shield faults only.
 * See README.md in this sketch directory before selecting wiring/transport.
 */
#include <Arduino.h>
#include <DualVNH5019MotorShield.h>

#if !defined(__AVR_ATmega2560__) && !defined(WT_HOST_TEST)
#error "Select Arduino Mega or Mega 2560 / ATmega2560."
#endif

// 1: project's rewired Mega shield. 0: unmodified Pololu shield.
#ifndef WT_MEGA_REWIRED_SHIELD
#define WT_MEGA_REWIRED_SHIELD 1
#endif
// 0: Serial1 radio UART. 1: USB Serial for a direct PC connection.
#ifndef WT_USB_SERIAL
#define WT_USB_SERIAL 0
#endif

#if WT_USB_SERIAL
#define ROBOT_LINK Serial
#else
#define ROBOT_LINK Serial1
#endif

#if WT_MEGA_REWIRED_SHIELD
// INA1, INB1, PWM1, EN1/DIAG1, CS1, INA2, INB2, PWM2, EN2/DIAG2, CS2.
DualVNH5019MotorShield motors(2, 4, 11, 6, A0, 7, 8, 12, 5, A1);
#else
DualVNH5019MotorShield motors;
#endif

const uint32_t LINK_BAUD = 19200;
const uint32_t DRIVE_TIMEOUT_MS = 250;
const uint32_t FRAME_GAP_MS = 50;
const uint32_t RAMP_INTERVAL_MS = 10;
const uint32_t REPORT_INTERVAL_MS = 100;
const int16_t MAX_COMMAND = 400;
const int16_t RAMP_STEP = 12;
// Existing chassis convention: M1 drives right, M2 drives left.
const int8_t LEFT_POLARITY = 1;
const int8_t RIGHT_POLARITY = -1;

const uint8_t ARM = 1;
const uint8_t STOP = 2;
const uint8_t DRIVE = 3;
const uint8_t ACK = 4;
const uint8_t MOTOR = 16;
const uint8_t MAX_PAYLOAD = 48;
const uint16_t UNAVAILABLE = 65535;

uint8_t receiveBuffer[MAX_PAYLOAD + 7];
uint8_t receiveLength = 0;
uint8_t expectedLength = 0;
uint8_t transmitSequence = 0;
uint8_t lastDriveSequence = 0;
uint32_t lastByteAt = 0;
uint32_t lastDriveAt = 0;
uint32_t lastRampAt = 0;
uint32_t lastReportAt = 0;
bool armed = false;
bool faultLatched = false;
int16_t leftTarget = 0;
int16_t rightTarget = 0;
int16_t leftApplied = 0;
int16_t rightApplied = 0;

uint16_t crc16(const uint8_t *data, uint8_t length) {
  uint16_t crc = 0xffff;
  while (length--) {
    crc ^= uint16_t(*data++) << 8;
    for (uint8_t bit = 0; bit < 8; ++bit) {
      crc = (crc & 0x8000) ? (crc << 1) ^ 0x1021 : crc << 1;
    }
  }
  return crc;
}

void put16(uint8_t *destination, uint16_t value) {
  destination[0] = value & 0xff;
  destination[1] = value >> 8;
}

uint16_t get16(const uint8_t *source) {
  return uint16_t(source[0]) | (uint16_t(source[1]) << 8);
}

void applyMotors() {
  motors.setSpeeds(RIGHT_POLARITY * rightApplied,
                   LEFT_POLARITY * leftApplied);
}

void stopMotors() {
  armed = false;
  leftTarget = rightTarget = leftApplied = rightApplied = 0;
  applyMotors();  // Zero PWM immediately; never ramp a stop/disarm.
}

bool checkFaults() {
  if (motors.getM1Fault() || motors.getM2Fault()) {
    faultLatched = true;
  }
  if (faultLatched) {
    stopMotors();
  }
  return faultLatched;
}

// Nonblocking: skip a report rather than wait for serial transmit space.
bool sendPacket(uint8_t type, const uint8_t *payload, uint8_t length) {
  uint8_t packet[MAX_PAYLOAD + 7];
  if (length > MAX_PAYLOAD || ROBOT_LINK.availableForWrite() < length + 7) {
    return false;
  }
  packet[0] = 0xa5;
  packet[1] = 0x5a;
  packet[2] = length;
  packet[3] = type;
  packet[4] = transmitSequence++;
  for (uint8_t i = 0; i < length; ++i) {
    packet[5 + i] = payload[i];
  }
  put16(packet + 5 + length, crc16(packet + 2, length + 3));
  return ROBOT_LINK.write(packet, length + 7) == size_t(length + 7);
}

void handleCommand(const uint8_t *packet) {
  const uint8_t length = packet[2];
  const uint8_t type = packet[3];
  const uint8_t sequence = packet[4];
  if (type == STOP && length == 0) {
    stopMotors();  // STOP does not depend on sequence order or armed state.
    return;
  }
  if (type == ARM && length == 0) {
    stopMotors();
    if (!checkFaults()) {
      lastDriveSequence = sequence;
      lastDriveAt = millis();
      lastRampAt = lastDriveAt;
      armed = true;
      if (!sendPacket(ACK, &sequence, 1)) {
        stopMotors();  // Do not stay armed when acknowledgment cannot be sent.
      }
    }
    return;
  }
  if (type != DRIVE || length != 4 || !armed || faultLatched) {
    return;
  }
  const uint8_t delta = uint8_t(sequence - lastDriveSequence);
  if (delta == 0 || delta >= 128) {
    return;  // Duplicate or old DRIVE packets do not refresh the watchdog.
  }
  const int16_t left = int16_t(get16(packet + 5));
  const int16_t right = int16_t(get16(packet + 7));
  if (left < -MAX_COMMAND || left > MAX_COMMAND ||
      right < -MAX_COMMAND || right > MAX_COMMAND) {
    stopMotors();
    return;
  }
  lastDriveSequence = sequence;
  lastDriveAt = millis();
  leftTarget = left;
  rightTarget = right;
  if (left == 0 && right == 0) {
    leftApplied = rightApplied = 0;
    applyMotors();  // Neutral stops immediately but keeps the session armed.
  }
}

void receiveByte(uint8_t value) {
  const uint32_t now = millis();
  if (uint32_t(now - lastByteAt) > FRAME_GAP_MS) {
    receiveLength = expectedLength = 0;
  }
  lastByteAt = now;
  if (receiveLength == 0) {
    if (value == 0xa5) receiveBuffer[receiveLength++] = value;
    return;
  }
  if (receiveLength == 1 && value != 0x5a) {
    receiveLength = 0;
    if (value == 0xa5) receiveBuffer[receiveLength++] = value;
    return;
  }
  receiveBuffer[receiveLength++] = value;
  if (receiveLength == 3) {
    if (value > MAX_PAYLOAD) {
      receiveLength = expectedLength = 0;
      return;
    }
    expectedLength = value + 7;
  }
  if (expectedLength && receiveLength == expectedLength) {
    if (crc16(receiveBuffer + 2, expectedLength - 4) ==
        get16(receiveBuffer + expectedLength - 2)) {
      handleCommand(receiveBuffer);
    }
    receiveLength = expectedLength = 0;
  }
}

int16_t rampToward(int16_t current, int16_t target) {
  // Reversals reach zero before changing direction.
  if ((current > 0 && target < 0) || (current < 0 && target > 0)) {
    target = 0;
  }
  if (current < target) return min(int(current + RAMP_STEP), int(target));
  return max(int(current - RAMP_STEP), int(target));
}

void reportMotors() {
  uint8_t payload[18] = {};
  payload[0] = (armed ? 1 : 0) | (faultLatched ? 2 : 0);
  payload[1] = 2;  // Two motor banks, not six independently driven wheels.
  put16(payload + 2, leftApplied);
  put16(payload + 4, rightApplied);
  for (uint8_t i = 0; i < 6; ++i) {
    put16(payload + 6 + 2 * i, UNAVAILABLE);
  }
  // No current/sensor sampling in this basic build. Do not report false zeros.
  sendPacket(MOTOR, payload, sizeof(payload));
}

void setup() {
  motors.init();
  stopMotors();
  ROBOT_LINK.begin(LINK_BAUD);
  checkFaults();
}

void loop() {
  const uint32_t now = millis();
  checkFaults();
  if (armed && uint32_t(now - lastDriveAt) >= DRIVE_TIMEOUT_MS) {
    stopMotors();
  }
  // Bound receive work so the motor watchdog and fault checks keep running.
  for (uint8_t i = 0; i < 64 && ROBOT_LINK.available(); ++i) {
    receiveByte(uint8_t(ROBOT_LINK.read()));
  }
  // Serial processing may have advanced millis(); use a fresh time for the ramp.
  const uint32_t afterReceive = millis();
  if (uint32_t(afterReceive - lastRampAt) >= RAMP_INTERVAL_MS) {
    lastRampAt = afterReceive;
    if (armed && !checkFaults()) {
      leftApplied = rampToward(leftApplied, leftTarget);
      rightApplied = rampToward(rightApplied, rightTarget);
      applyMotors();
    }
  }
  if (uint32_t(afterReceive - lastReportAt) >= REPORT_INTERVAL_MS) {
    lastReportAt = afterReceive;
    reportMotors();
  }
}
