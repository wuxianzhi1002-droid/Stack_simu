"""Read installed Biconic/Toroidal native interface metadata; no application."""
from pathlib import Path
import json,hashlib
from pythonnet import load
load('netfx')
import clr
from System.Reflection import Assembly
from System import Enum
C=Path(__file__).resolve().parent;ROOT=C.parents[2];dll=Path(r'D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00\ZOSAPI_Interfaces.dll');asm=Assembly.LoadFrom(str(dll));found={}
for t in asm.GetTypes():
 if any(x in str(t.FullName).lower() for x in ['biconic','toroid']):
  found[str(t.FullName)]={'properties':[str(x) for x in t.GetProperties()],'methods':[str(x) for x in t.GetMethods()]}
  if t.IsEnum:found[str(t.FullName)]['names']=[str(x) for x in Enum.GetNames(t)]
out={'task_id':'TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01','report_id':'REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01','entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'assembly_sha256':hashlib.sha256(dll.read_bytes()).hexdigest(),'interfaces':found,'scope':'installed API assembly metadata only; no model or trace'}
O=ROOT/'work/04_results_and_datasets'/C.name;O.mkdir(parents=True,exist_ok=True);(O/'biconic_api.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(found,indent=2))
