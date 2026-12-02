"""Read actual API enum names without changing any optical file."""
import json,sys
from pathlib import Path
from nominal_train import connect
Z,c,app=connect()
try:
    report={'XYSampling':dir(Z.Editors.LDE.XYSampling),'FieldType':dir(Z.SystemData.FieldType)}
    Path(sys.argv[1]).write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report))
finally:app.CloseApplication()
