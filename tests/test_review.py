import unittest,tempfile,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import localize,narration
class Reviewed(unittest.TestCase):
    def test_bad_asr_rejected_and_visual_gate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);localize.init(p)
            a=p/"Analysis"
            localize.write(a/"voice-transcript.json",{"segments":[{"text":"BAD","start":0,"end":1}]})
            with self.assertRaises(ValueError):localize.captions(p,{},"sentence")
            plan={"approved":True,"timing_reviewed":True,"text":"\u0633\u0644\u0627\u0645","segments":[{"text":"BAD","start":0,"end":1}]}
            localize.write(a/"approved-narration.json",plan)
            with self.assertRaises(ValueError):narration.canonical_cues(p,"sentence")
            plan["segments"][0]["text"]=plan["text"];localize.write(a/"approved-narration.json",plan)
            localize.captions(p,{},"sentence")
            self.assertEqual(localize.load(a/"captions.json")[0]["text"],plan["text"])
            with self.assertRaises(ValueError):narration.require_visual_review(p)
            localize.write(a/"visual-review.json",{"reviewed":True,"source_captions":"present","coverage_reviewed":True})
            with self.assertRaises(ValueError):narration.require_visual_review(p)
            localize.write(a/"replacements.json",[{"approved":True,"mask_only":True}]);narration.require_visual_review(p)

    def test_candidate_exact_words(self):
        import align_candidates
        text="\u0633\u0644\u0627\u0645 \u062f\u0646\u06cc\u0627"
        parts=text.split()
        asr={"segments":[{"words":[{"word":parts[0],"start":0,"end":0.4},{"word":parts[1],"start":0.4,"end":0.9}]}]}
        r=align_candidates.align(text,asr)
        self.assertEqual(" ".join(x["text"] for x in r),text)
        self.assertEqual(r[0]["start"],0)
        self.assertEqual(r[-1]["end"],0.9)
