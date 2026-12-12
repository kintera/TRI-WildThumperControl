import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
class BrandingTests(unittest.TestCase):
    def test_assets(self):
        for name in ('app_icon.png','app_icon.ico','splash_background.png'):
            self.assertGreater((ROOT/'assets'/name).stat().st_size,1000)
    def test_splash_layout(self):
        ui=ET.parse(ROOT/'UI/splash_screen.ui')
        for name in ('backgroundImage','loadingPanel','loadingProgress','loadingText','versionText'):
            self.assertIsNotNone(ui.find(f'.//widget[@name="{name}"]'))
        self.assertIsNone(ui.find('.//widget[@name="appTitle"]'))
        geom=ui.find('./widget/property[@name="geometry"]/rect')
        self.assertEqual((geom.findtext('width'),geom.findtext('height')),('960','540'))
    def test_help_layout(self):
        ui=ET.parse(ROOT/'UI/help_dialog.ui')
        for name in ('logoLabel','versionLabel','closeButton'):
            self.assertIsNotNone(ui.find(f'.//widget[@name="{name}"]'))

    def test_splash_preview_delay(self):
        import json
        config=json.loads((ROOT/'config/app_config.json').read_text())
        self.assertNotIn('splash_test_delay_ms',config)
        self.assertIn('splash.finish(window, delay_ms=0)', (ROOT/'main.py').read_text())
    def test_loading_panel_covers_artwork_bar(self):
        ui=ET.parse(ROOT/'UI/splash_screen.ui')
        r=ui.find('.//widget[@name="loadingPanel"]/property[@name="geometry"]/rect')
        x,y,w,h=[int(r.findtext(k)) for k in ('x','y','width','height')]
        self.assertLessEqual(x,212); self.assertGreaterEqual(x+w,744)
        self.assertLessEqual(y,431); self.assertGreaterEqual(y+h,488)
        self.assertGreater(y,415)
