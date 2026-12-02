"""Installed API metadata for native source/pupil/Huygens settings; no app."""
from pathlib import Path
import json
from pythonnet import load
load('netfx')
import clr
from System.Reflection import Assembly
from System import Enum
C=Path(__file__).resolve().parent;ROOT=C.parents[2];a=Assembly.LoadFrom(r'D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00\ZOSAPI_Interfaces.dll');out={}
keys=['ILensDataEditor','ILDERow','IFields','IField','RayAiming','ISurfaceSelection','IAS_HuygensPsf','SampleSizes','ZemaxApertureType','FieldType','AnalysisIDM','IAR_DataGrid','IAR_']
for t in a.GetTypes():
 if any(k in str(t.FullName) for k in keys):
  out[str(t.FullName)]={'properties':[str(x) for x in t.GetProperties()],'methods':[str(x) for x in t.GetMethods()]}
  if t.IsEnum:out[str(t.FullName)]['values']=[str(x) for x in Enum.GetNames(t)]
O=ROOT/'work/04_results_and_datasets'/C.name;O.mkdir(parents=True,exist_ok=True);(O/'api_psf_metadata.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
for name,row in out.items():
 if any(k in name for k in ['ILensDataEditor','RayAiming','ZemaxApertureType','IFields','IField','ISurfaceSelection','IAS_HuygensPsf']):print(name,json.dumps(row))
