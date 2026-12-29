import unittest,tempfile,sys,json,subprocess,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import localize
class Core(unittest.TestCase):
    def test_init(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);localize.init(p)
            self.assertEqual(localize.load(p/"config.json")["target_language"],"fa")
            (p/"config.json").write_text("{}");localize.init(p)
            self.assertEqual((p/"config.json").read_text(),"{}")
    def test_cues(self):
        localize.validate_cues([{"start":0,"end":1,"text":"سلام"}])
        with self.assertRaises(ValueError):localize.validate_cues([{"start":1,"end":0,"text":"سلام"}])
    def test_config_error(self):
        c=localize.load(localize.ROOT/"config.example.json");localize.validate_config(c)
        c["preview_fps"]=-1
        with self.assertRaises(ValueError):localize.validate_config(c)
    def test_signature(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test";p.write_text("test")
            self.assertEqual(len(localize.hash_file(p)),64)
    def test_genuine_video_probe_and_timing(self):
        if not shutil.which("ffmpeg"):self.skipTest("FFmpeg absent")
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"video.mp4"
            localize.run("ffmpeg","-v","error","-f","lavfi","-i","color=s=160x240:r=24:d=2","-c:v","libx264",f)
            self.assertAlmostEqual(localize.probe(f)["duration"],2,places=1)
            localize.validate(f,2,24)
            r=json.loads(localize.run(sys.executable,Path(localize.__file__).parent/"timing.py",f,"--wpm","120","--reserve","0").stdout)
            self.assertEqual(r["word_budget"],4)
    def test_captions(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);localize.init(p)
            localize.write(p/"Analysis/voice-transcript.json",{"segments":[{"start":0,"end":1,"text":"سلام","words":[{"start":0,"end":1,"word":"سلام"}]}]})
            with self.assertRaises(ValueError):localize.captions(p,{},"word")
            localize.write(p/"Analysis/approved-narration.json",{"approved":True,"timing_reviewed":True,"text":"سلام","words":[{"start":0,"end":1,"text":"سلام"}]})
            localize.captions(p,{},"word")
            self.assertIn("سلام",(p/"Analysis/captions.srt").read_text(encoding="utf8"))
if __name__=="__main__":unittest.main()
