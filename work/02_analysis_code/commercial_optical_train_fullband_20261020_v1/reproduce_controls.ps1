param([Parameter(Mandatory=$true)][string]$OutputRoot)
$ErrorActionPreference = 'Stop'
$TaskCode = $PSScriptRoot
$TaskRoot = (Resolve-Path (Join-Path $TaskCode '../../..')).Path
$ZemaxPython = Join-Path $TaskRoot 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe'
$SciencePython = Join-Path $TaskRoot 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe'
if (Test-Path -LiteralPath $OutputRoot) { throw 'Use a new output folder; existing evidence must not be overwritten.' }
New-Item -ItemType Directory -Path $OutputRoot | Out-Null
$TaskOutput = (Resolve-Path -LiteralPath $OutputRoot).Path
function Invoke-LocalStage([string]$Name,[string]$Executable,[string[]]$StageArguments) {
    & $Executable @StageArguments 1> (Join-Path $TaskOutput ($Name+'.stdout.log')) 2> (Join-Path $TaskOutput ($Name+'.stderr.log'))
    if ($LASTEXITCODE -ne 0) { throw "Stage $Name failed; retained all evidence. No full-band release." }
}
# Only owned standalone ZOS-API instances are opened; no user model is loaded.
Invoke-LocalStage 'rays' $ZemaxPython @((Join-Path $TaskCode 'trace_train_v2.py'),'--output',(Join-Path $TaskOutput 'rays'))
Invoke-LocalStage 'physical_POP' $ZemaxPython @((Join-Path $TaskCode 'pop_split_v3.py'),'--alignment',(Join-Path $TaskOutput 'rays/ray_report.json'),'--output',(Join-Path $TaskOutput 'split'),'--waves-nm','200','400','600','--pols','x','y','--coarse-grid','1024','--grid','1024','--width-mm','3.2')
Invoke-LocalStage 'analytic' $SciencePython @((Join-Path $TaskCode 'test_nominal.py'),'--output',(Join-Path $TaskOutput 'analytic'))
Invoke-LocalStage 'cavity' $SciencePython @((Join-Path $TaskCode 'evaluate_smoke.py'),'--series',(Join-Path $TaskOutput 'split/split_report.json'),'--output',(Join-Path $TaskOutput 'cavity'),'--grid','512')
Write-Host 'Three-wave nominal controls completed. NOT a full-band spectrum, EQ99X ensemble, or real-coating qualification.'
