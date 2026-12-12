import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from utils.settings import Settings
class SettingsTests(unittest.TestCase):
    def test_persist_multiple(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"settings.json"
            s=Settings(p); s.set("mapping","test"); s.set("other",42); s.save()
            s=Settings(p); self.assertEqual(s.get("mapping"),"test"); self.assertEqual(s.get("other"),42)
    def test_invalid_json(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"settings.json"; p.write_text("[]")
            self.assertEqual(Settings(p).get("mapping"),"{}")
