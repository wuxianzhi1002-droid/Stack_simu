"""Read installed ZOS-API type metadata only; no optical application or analysis."""
from common import OUT,save,sha
from pathlib import Path
from pythonnet import load
load('netfx')
import clr, System
install=Path('D:/Program Files/Ansys Zemax OpticStudio 2024 R1.00')
library=install/'ZOSAPI_Interfaces.dll'
clr.AddReference(str(library))
assembly=System.Reflection.Assembly.LoadFrom(str(library));rows=[]
for t in assembly.GetTypes():
    if 'PhysicalOptics' not in str(t.FullName) and 'POPData' not in str(t.Name):continue
    row={'name':str(t.FullName),'enum':bool(t.IsEnum)}
    if t.IsEnum:row['values']=[str(v) for v in System.Enum.GetNames(t)]
    else:
        row['properties']=[{'name':str(p.Name),'type':str(p.PropertyType)} for p in t.GetProperties()]
        row['methods']=[str(m) for m in t.GetMethods()]
    rows.append(row)
output=OUT/'api_metadata_01';output.mkdir(exist_ok=False)
save(output/'pop_types.json',{'library':str(library),'sha256':sha(library),'types':rows})
print(rows,flush=True)
