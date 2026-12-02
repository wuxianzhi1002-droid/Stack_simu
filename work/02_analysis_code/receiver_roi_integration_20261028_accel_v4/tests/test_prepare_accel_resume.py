import hashlib,sys,tempfile,unittest
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'code'))
from prepare_accel_resume import preserve_selection,sha

class SelectionCopyTests(unittest.TestCase):
    def test_creates_missing_parent_and_verifies_copy_without_changing_source(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);source=root/'legacy'/'selection.json';source.parent.mkdir();source.write_text('{"A_star":"A_D47"}\n',encoding='utf-8')
            original=sha(source);destination=root/'new'/'nested'/'p2_calibration'/'selection.json'
            self.assertEqual(preserve_selection(source,destination),original)
            self.assertEqual(sha(source),original);self.assertEqual(sha(destination),original)
            self.assertEqual(preserve_selection(source,destination),original)
    def test_refuses_to_replace_different_existing_selection(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);source=root/'selection.json';destination=root/'out'/'selection.json'
            source.write_text('source\n',encoding='utf-8');destination.parent.mkdir();destination.write_text('different\n',encoding='utf-8')
            with self.assertRaisesRegex(RuntimeError,'exists and differs'):
                preserve_selection(source,destination)

if __name__=='__main__':unittest.main()
