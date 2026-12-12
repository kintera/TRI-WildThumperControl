import tempfile
import unittest
from pathlib import Path
from utils.dependencies import check_requirements, install_command


class DependencyTests(unittest.TestCase):
    def test_all_importable(self):
        seen = []
        self.assertEqual(check_requirements(importer=seen.append), [])
        self.assertIn('PyQt6.QtWidgets', seen)
        self.assertIn('serial.tools.list_ports', seen)
        self.assertIn('pygame.joystick', seen)

    def test_missing_and_broken_modules(self):
        def probe(name):
            if name == 'PyQt6.QtCore':
                raise ImportError('native binding missing')
            if name == 'serial.tools.list_ports':
                raise ModuleNotFoundError('list_ports missing')
        self.assertEqual([p for p, _ in check_requirements(importer=probe)], ['PyQt6', 'pyserial'])

    def test_manifest_drives_checks(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'requirements.txt'
            path.write_text('# comment\n\npyserial # serial transport\n', encoding='utf-8')
            seen = []
            self.assertEqual(check_requirements(path, seen.append), [])
            self.assertEqual(seen, ['serial', 'serial.tools.list_ports'])
            self.assertIn(str(path), install_command(path))
