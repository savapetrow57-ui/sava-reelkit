import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("reelkit", Path(__file__).resolve().parents[1] / "reelkit.py")
r = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(r)

class ReelKitTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "sample.mp4").write_bytes(b"placeholder for validation-only tests")
        self.base = {"version":1,"title":"Test","settings":{"width":720,"height":1280},
            "clips":[{"file":"sample.mp4","start":0,"end":1.2}],
            "captions":[{"start":0,"end":1.2,"text":"Привет"}]}
    def tearDown(self):
        self.temp.cleanup()
    def load(self, obj=None):
        path = self.root / "project.json"
        path.write_text(json.dumps(obj if obj is not None else self.base))
        return r.load_project(path, inspect_assets=False)
    def test_timeline(self):
        p = self.load()
        self.assertAlmostEqual(p["duration"], 1.2)
        self.assertEqual(p["clips"][0]["frames"], 30)
    def test_srt_unicode(self):
        self.assertIn("00:00:00,000 --> 00:00:01,200\nПривет",r.srt(self.load()["captions"]))
    def test_timecode_roundover(self):
        self.assertEqual(r.tc(59.9998),"00:01:00,000")
    def test_path_escape(self):
        self.base["clips"][0]["file"] = "../sample.mp4"
        with self.assertRaises(r.ProjectError):
            self.load()
    def test_url_input(self):
        self.base["clips"][0]["file"] = "https://example.com/clip.mp4"
        with self.assertRaises(r.ProjectError):
            self.load()
    def test_invalid_fit(self):
        self.base["settings"]["fit"] = "stretch"
        with self.assertRaises(r.ProjectError):
            self.load()
    def test_invalid_dimension(self):
        self.base["settings"]["height"] = 1279
        with self.assertRaises(r.ProjectError):
            self.load()
    def test_bad_caption_time(self):
        self.base["captions"][0]["end"] = 2
        with self.assertRaises(r.ProjectError):
            self.load()
    def test_caption_markup_filtered(self):
        self.base["captions"][0]["text"] = "<b>{text}</b>"
        self.assertNotIn("<", self.load()["captions"][0]["text"])
    def test_existing_out_refused(self):
        with self.assertRaises(r.ProjectError):
            r.output_dir(self.root)
    def test_multi_clip_grid(self):
        self.base["clips"].append({"file":"sample.mp4","start":0,"end":.333})
        p = self.load()
        self.assertAlmostEqual(p["clips"][1]["timeline_in"], 1.2)
        self.assertAlmostEqual(p["duration"], 1.52)

if __name__ == "__main__":
    unittest.main()
