param([Parameter(Mandatory=$true)][string]$OutputRoot)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$taskOutput = [System.IO.Path]::GetFullPath($OutputRoot)
if (Test-Path -LiteralPath $taskOutput) { throw 'Use a new, nonexistent output directory; preserve prior results.' }
New-Item -ItemType Directory -Path $taskOutput | Out-Null
$zemaxPython = Join-Path $repo 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe'
$sciencePython = Join-Path $repo 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe'
function Invoke-SavedStage([string]$Name,[string]$Python,[string[]]$Arguments) {
    $stdout = Join-Path $taskOutput ($Name + '.stdout')
    $stderr = Join-Path $taskOutput ($Name + '.stderr')
    & $Python @Arguments 1> $stdout 2> $stderr
    if ($LASTEXITCODE -ne 0) { throw ($Name + ' failed; evidence preserved. Inspect ' + $stderr) }
}
Push-Location $repo
try {
    Invoke-SavedStage 'native' $zemaxPython @((Join-Path $PSScriptRoot 'native_initial.py'),'--output',(Join-Path $taskOutput 'native_initial_01'))
    Invoke-SavedStage 'pack' $sciencePython @((Join-Path $PSScriptRoot 'pack_fields.py'),'--native',(Join-Path $taskOutput 'native_initial_01'),'--output',(Join-Path $taskOutput 'packed_initial_01'))
    Invoke-SavedStage 'instrument' $sciencePython @((Join-Path $PSScriptRoot 'prepare_instrument.py'),'--output',(Join-Path $taskOutput 'instrument_01'))
    Invoke-SavedStage 'CPU_reference' $sciencePython @((Join-Path $PSScriptRoot 'cpu_smoke.py'),'--packed',(Join-Path $taskOutput 'packed_initial_01'),'--output',(Join-Path $taskOutput 'cpu_smoke_01'))
    Write-Output 'Native input preparation and one-wavelength CPU reference finished. This is NOT the full-band calculation or GPU qualification.'
} finally { Pop-Location }
