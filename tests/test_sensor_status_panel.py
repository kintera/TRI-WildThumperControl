import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]

class SensorPanelStructureTests(unittest.TestCase):
    def test_map_legend_and_panel_order(self):
        root = ET.parse(ROOT / 'UI/drive_workspace.ui')
        right = root.find('.//layout[@name="rightDashboard"]')
        widgets = [item.find('widget').get('name') for item in right.findall('item') if item.find('widget') is not None]
        self.assertEqual(widgets[widgets.index('robotMap') + 1], 'sensorLegendBar')
        self.assertIn('sensorStatusPanel', widgets)
        self.assertIsNone(root.find('.//widget[@name="sensorScroll"]'))
        for state in ('ok', 'warn', 'error', 'offline'):
            self.assertIsNotNone(root.find(f'.//widget[@name="legend_{state}"]'))

    def test_compact_panel_and_map_stretch(self):
        root = ET.parse(ROOT / 'UI/drive_workspace.ui')
        right = root.find('.//layout[@name="rightDashboard"]')
        self.assertEqual(right.get('stretch'), '0,1,0,0,0')
        legend = root.find('.//widget[@name="sensorLegendBar"]')
        self.assertEqual(legend.find('property[@name="maximumSize"]/size/height').text, '32')
        self.assertEqual(legend.find('property[@name="sizePolicy"]/sizepolicy').get('vsizetype'), 'Fixed')
        panel = root.find('.//widget[@name="sensorStatusPanel"]')
        self.assertEqual(panel.find('property[@name="sizePolicy"]/sizepolicy').get('vsizetype'), 'Fixed')

try:
    from PyQt6.QtWidgets import QApplication, QLabel
    from widgets.SensorStatusPanel import SensorStatusPanel
    QT = True
except ImportError:
    QT = False

@unittest.skipUnless(QT, 'PyQt6 not installed')
class SensorPanelQtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import os
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        cls.app = QApplication.instance() or QApplication([])

    def test_wrap_and_remove(self):
        panel = SensorStatusPanel()
        labels = [QLabel(f'S{i} : 1.24 m') for i in range(6)]
        for label in labels:
            label.setMinimumSize(100, 30)
            panel.add_pill(label)
        narrow = panel.heightForWidth(220)
        wide = panel.heightForWidth(640)
        self.assertGreater(narrow, wide)
        panel.remove_pill(labels[0])
        self.assertEqual(panel.flow.count(), 5)
        panel.close()
