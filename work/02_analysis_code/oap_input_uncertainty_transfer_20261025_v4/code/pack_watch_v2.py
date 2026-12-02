"""Continue exact immutable packed smoke inputs; never overwrite or refit them."""
from pathlib import Path
source=Path(__file__).with_name('pack_watch.py')
text=source.read_text(encoding='utf-8')
needle="    try:\n        while True:"
extra="""    try:
        for meta in sorted(data.glob('field_*.json')):
            md=json.loads(meta.read_text(encoding='utf-8'));npz=data/md['file']
            assert sha(npz)==md['sha256'] and md['native_source_config_sha256']==sha(HERE/'config.json')
            row={'wavelength_nm':md['wavelength_nm'],'file':npz.name,'metadata':meta.name,'sha256':sha(npz),'metadata_sha256':sha(meta)}
            if args.upload:save(folder/f'upload_{len(records):03}.json',upload(npz,meta))
            records.append(row);done.add(md['wavelength_nm'])
        while True:"""
assert text.count(needle)==1;text=text.replace(needle,extra)
exec(compile(text,str(source)+' [exact immutable smoke continuation]','exec'),{'__name__':'__main__','__file__':__file__})
