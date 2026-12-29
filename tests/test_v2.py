import json,tempfile,unittest,sys,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import flow_packet,audio_mix,localize
class FlowAndAudio(unittest.TestCase):
    def test_exact_flow_model_and_tags(self):
        plan={"style":"Warm","speaker":"Sulafat","speaker_reason":"Warm","text":"سلام! <short pause> دنیا"}
        out=flow_packet.packet(plan);self.assertIn("gemini-3.8-flash-tts",out);self.assertIn("=== STYLE",out);self.assertIn("=== TEXT",out)
        for override in ({"model":"other"},{"text":"سلام <shout>"},{"text":"English"}):
            with self.assertRaises(ValueError):flow_packet.packet(dict(plan,**override))
    def test_audio_rights_and_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);localize.init(p);(p/"Assets/a.wav").write_bytes(b"synthetic test")
            plan=[{"kind":"sfx","rights":"original","approved":True,"path":"Assets/a.wav","start":1,"gain_db":-12}]
            localize.write(p/"Analysis/audio-plan.json",plan)
            self.assertEqual(len(audio_mix.audio_plan(p,3)),1)
            plan[0]["rights"]="unknown";localize.write(p/"Analysis/audio-plan.json",plan)
            with self.assertRaises(ValueError):audio_mix.audio_plan(p,3)
    @unittest.skipUnless(importlib.util.find_spec("PIL"),"Pillow absent")
    def test_tracks_cut_and_motion(self):
        from visual import tracks,position
        rows=[{"seconds":t,"lines":[{"caption_candidate":True,"text":"BONJOUR","box":[round(100+t*5),140,100,20]}]} for t in (0,.5,1,1.5)]
        r=tracks(rows,.5,(300,250),[1.0]);self.assertEqual(len(r),2);self.assertFalse(r[0]["approved"]);self.assertEqual(len(r[0]["keyframes"]),2);self.assertEqual(position(r[0],.25)[0],101)
if __name__=="__main__":unittest.main()
