"""Independent local builder repair: Windows extended paths and a fresh payload.

The original failed builder/payload remain intact. Only the builder's output
folder literal is changed in memory; scientific relocation/AST gates are the
original ones. Every executed helper is included in the local frozen bundle.
"""
from pathlib import Path
import datetime
import json
import traceback
import build


def extended(path):
    value=str(path.resolve())
    return Path('\\\\?\\'+value) if not value.startswith('\\\\?\\') else Path(value)


def main():
    original=Path(__file__).with_name('build.py')
    text=original.read_text(encoding='utf-8')
    assert text.count("payload=OUT/'payload';") == 1
    text=text.replace("payload=OUT/'payload';", "payload=OUT/'payload_attempt002';")
    namespace={'__name__':'local_preserved_builder_v2','__file__':str(original)}
    exec(compile(text,str(original), 'exec'),namespace)
    for key in ('HERE','ROOT','OUT','SNAPSHOT'):
        namespace[key]=extended(namespace[key])
    namespace['RUNTIME']=[*namespace['RUNTIME'],'build_v2.py']
    try:
        namespace['main']()
    except Exception as error:
        target=build.OUT/('build_failure_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json')
        build.save(target,dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        raise


if __name__=='__main__':main()
