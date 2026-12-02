"""Read installed API metadata only; no application or trace."""
import json
from pathlib import Path
from pythonnet import load
load('netfx')
import clr
from System.Reflection import Assembly
root=Path(__file__).resolve().parents[3]; code=Path(__file__).resolve().parent
a=Assembly.LoadFrom(r'D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00\ZOSAPI_Interfaces.dll')
types={}
keys=('CircularAperture','SurfaceAperture','Huygens','GlassCatalog','ISDFields','ISDAperture','IAS_Huygens')
for t in a.GetTypes():
    if any(k in t.FullName for k in keys):
        types[str(t.FullName)]={'properties':[str(x) for x in t.GetProperties()], 'methods':[str(x) for x in t.GetMethods()]}
p=root/'work/04_results_and_datasets'/code.name/'api_metadata.json'; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(types,indent=2),encoding='utf-8')
print(json.dumps(types,indent=2))
