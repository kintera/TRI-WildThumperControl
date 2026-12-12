"""Host tests of the actual Arduino sketch; no board or AVR compiler required.

Fake hardware does not validate pin wiring, electrical behavior or AVR codegen.
"""
import shutil
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from protocol import ARM, STOP, DRIVE, ACK, MOTOR, MOTOR_FMT, UNKNOWN, Parser, frame

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which('g++'), 'g++ is required for sketch host tests')
class FirmwareTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.binaries = []
        for usb, rewired in ((0, 1), (1, 0)):
            binary = Path(cls.temp.name) / f'firmware-{usb}-{rewired}'
            subprocess.run([
                'g++', '-std=c++11', '-Wall', '-Wextra', '-Werror',
                '-DWT_HOST_TEST', f'-DWT_USB_SERIAL={usb}',
                f'-DWT_MEGA_REWIRED_SHIELD={rewired}',
                '-I', str(ROOT / 'tests/firmware'),
                str(ROOT / 'tests/firmware/runner.cpp'), '-o', str(binary),
            ], check=True, capture_output=True, text=True)
            cls.binaries.append(binary)

    def run_steps(self, *steps, binary=0):
        lines = []
        for step in steps:
            now, data, *options = step
            fault1, fault2, capacity = options or (0, 0, 64)
            lines.append(f'{now} {fault1} {fault2} {capacity} {data.hex() or "-"}')
        result = subprocess.run([str(self.binaries[binary])],
                                input='\n'.join(lines) + '\n', text=True,
                                capture_output=True, check=True)
        states = []
        for line in result.stdout.splitlines():
            *values, data = line.split()
            states.append((tuple(map(int, values)),
                           Parser().feed(bytes.fromhex(data) if data != '-' else b'')))
        return states

    @staticmethod
    def drive(seq, left=400, right=400):
        return frame(DRIVE, seq, struct.pack('<hh', left, right))

    def test_disarmed_drive_and_arm_ack(self):
        first, second = self.run_steps((10, self.drive(1)), (20, frame(ARM, 2)))
        self.assertEqual(first[0], (0, 0, 0, 0, 0, 0))
        self.assertEqual(second[0], (1, 0, 0, 0, 0, 0))
        self.assertEqual(second[1][0][::2], (ACK, b'\x02'))

    def test_ramp_and_bank_polarity(self):
        states = self.run_steps((1, frame(ARM, 1)), (11, self.drive(2)), (21, b''))
        self.assertEqual(states[1][0], (1, 0, 12, 12, -12, 12))
        self.assertEqual(states[2][0][2:4], (24, 24))

    def test_neutral_and_stop_are_immediate(self):
        states = self.run_steps((1, frame(ARM, 1)), (11, self.drive(2)),
                                (12, self.drive(3, 0, 0)), (22, self.drive(4)),
                                (23, frame(STOP, 0)), (24, self.drive(5)))
        self.assertEqual(states[2][0], (1, 0, 0, 0, 0, 0))
        for state, _ in states[4:]:
            self.assertEqual(state, (0, 0, 0, 0, 0, 0))

    def test_watchdog_requires_explicit_rearm(self):
        states = self.run_steps((1, frame(ARM, 1)), (11, self.drive(2)),
                                (260, b''), (261, b''), (262, self.drive(3)))
        self.assertEqual(states[2][0][0], 1)
        self.assertEqual(states[3][0], (0, 0, 0, 0, 0, 0))
        self.assertEqual(states[4][0][0], 0)

    def test_duplicate_and_old_drive_do_not_refresh_watchdog(self):
        states = self.run_steps((1, frame(ARM, 1)), (11, self.drive(2)),
                                (200, self.drive(2)), (240, self.drive(1)),
                                (261, b''))
        self.assertEqual(states[-1][0][0], 0)

    def test_sequence_and_millis_wraparound(self):
        states = self.run_steps((0xfffffff0, frame(ARM, 255)),
                                (0xfffffffa, self.drive(0)), (20, b''), (244, b''))
        self.assertEqual(states[1][0][0], 1)
        self.assertEqual(states[2][0][0], 1)
        self.assertEqual(states[3][0][0], 0)

    def test_out_of_range_command_disarms(self):
        states = self.run_steps((1, frame(ARM, 1)), (11, self.drive(2)),
                                (12, self.drive(3, 401, 0)))
        self.assertEqual(states[-1][0], (0, 0, 0, 0, 0, 0))

    def test_fault_latches_and_blocks_rearm(self):
        for faults in ((1, 0), (0, 1)):
            states = self.run_steps((1, frame(ARM, 1)), (11, self.drive(2)),
                                    (12, b'', *faults, 64),
                                    (13, frame(ARM, 3)))
            self.assertEqual(states[-2][0], (0, 1, 0, 0, 0, 0))
            self.assertEqual(states[-1][0], (0, 1, 0, 0, 0, 0))

    def test_corrupt_fragmented_and_oversized_frames(self):
        arm = frame(ARM, 1)
        corrupt = bytearray(arm)
        corrupt[-1] ^= 1
        states = self.run_steps((1, bytes(corrupt)), (2, b'\xa5\x5a\xff'),
                                (3, arm[:3]), (4, arm[3:]))
        self.assertEqual([state[0][0] for state in states], [0, 0, 0, 1])

    def test_incomplete_frame_expires(self):
        arm = frame(ARM, 1)
        states = self.run_steps((1, arm[:3]), (52, arm[3:]), (53, arm))
        self.assertEqual([state[0][0] for state in states], [0, 0, 1])

    def test_arm_without_transmit_space_disarms(self):
        state, _ = self.run_steps((1, frame(ARM, 1), 0, 0, 0))[0]
        self.assertEqual(state, (0, 0, 0, 0, 0, 0))

    def test_motor_telemetry_has_no_fake_sensor_readings(self):
        states = self.run_steps((1, frame(ARM, 1)), (11, self.drive(2)), (100, b''))
        packets = states[-1][1]
        self.assertEqual(len(packets), 1)
        kind, _, payload = packets[0]
        self.assertEqual(kind, MOTOR)
        self.assertEqual(MOTOR_FMT.unpack(payload), (1, 2, 24, 24, *([UNKNOWN] * 6)))

    def test_reversal_reaches_zero(self):
        states = self.run_steps((1, frame(ARM, 1)), (11, self.drive(2)), (21, b''),
                                (31, self.drive(3, -400, -400)), (41, b''), (51, b''))
        self.assertEqual([s[0][2] for s in states], [0, 12, 24, 12, 0, -12])

    def test_usb_and_stock_shield_configuration(self):
        states = self.run_steps((1, frame(ARM, 1)), (11, self.drive(2)), binary=1)
        self.assertEqual(states[-1][0], (1, 0, 12, 12, -12, 12))
