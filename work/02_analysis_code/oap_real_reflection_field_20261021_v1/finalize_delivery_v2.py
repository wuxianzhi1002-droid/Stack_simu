"""Independent packaging-only index/dependency checks, no numerical code changes.

The original packaging helper is retained at its native-run manifest hash.
This independent wrapper adds checks without altering any frozen run helper.
"""
from pathlib import Path
source=Path(__file__).with_name('finalize_delivery.py')
text=source.read_text(encoding='utf-8')
text=text.replace("    names=['all_segments_03/all_segments.json'", "    index=(ROOT/'wiki/05_CodeNotes/Analysis_Code_Function_Index.md').read_text(encoding='utf-8-sig')\n    assert all(p.name in index for p in HERE.glob('*.py')),'Local analysis code index incomplete'\n    names=['all_segments_03/all_segments.json'")
needle="        assert all(sha(HERE/k)==v for k,v in m['code_sha256'].items()),(run,'source changed')"
text=text.replace(needle,needle+"\n        assert sha(READER)==m['zbf_reader_sha256'] and sha(OLD/'zbf_stop.py')==m['stop_source_sha256']")
assert 'Local analysis code index incomplete' in text
exec(compile(text,str(source)+' [packaging checks v2]','exec'),{'__name__':'__main__','__file__':__file__})
