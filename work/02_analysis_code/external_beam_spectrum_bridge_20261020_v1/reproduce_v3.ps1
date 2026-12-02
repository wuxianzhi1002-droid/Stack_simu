param([Parameter(Mandatory=$true)][string]$OutputRoot,[switch]$UseRetainedNative)
$ErrorActionPreference='Stop'
$projectRoot=(Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$targetRoot=[IO.Path]::GetFullPath($OutputRoot,$projectRoot)
if (Test-Path -LiteralPath $targetRoot) { throw 'Use a new output directory; never overwrite prior evidence.' }
New-Item -ItemType Directory -Path $targetRoot | Out-Null
$cpuPython=Join-Path $projectRoot 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe'
$zemaxPython=Join-Path $projectRoot 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe'
function Invoke-RetainedStep([string]$Runtime,[string]$Entry,[string[]]$Parameters,[string]$Label) {
    & $Runtime (Join-Path $PSScriptRoot $Entry) @Parameters 1> (Join-Path $targetRoot ($Label+'.stdout.log')) 2> (Join-Path $targetRoot ($Label+'.stderr.log'))
    if ($LASTEXITCODE -ne 0) { throw ('Failed '+$Label+'; inspect retained output, no files removed.') }
}
Push-Location $projectRoot
try {
    Invoke-RetainedStep $cpuPython 'test_bridge_v2.py' @('--output',(Join-Path $targetRoot 'tests')) 'tests'
    if ($UseRetainedNative) {
        $nativeRoot=Join-Path $projectRoot 'work/04_results_and_datasets/external_beam_spectrum_bridge_20261020_v1/native_series_01'
    } else {
        $nativeRoot=Join-Path $targetRoot 'native'
        Invoke-RetainedStep $zemaxPython 'export_series_v2.py' @('--output',$nativeRoot) 'native'
    }
    $runRoot=Join-Path $targetRoot 'converted_run'
    Invoke-RetainedStep $cpuPython 'run_local_v3.py' @('--native',$nativeRoot,'--output',$runRoot) 'convert_and_simulate'
    $replayRoot=Join-Path $targetRoot 'file_replay'
    Invoke-RetainedStep $cpuPython 'run_local_v3.py' @('--bundle',(Join-Path $runRoot 'field_bundle_manifest.json'),'--output',$replayRoot) 'file_only_replay'
    Invoke-RetainedStep $cpuPython 'verify_delivery_v2.py' @('--run',$runRoot,'--replay',$replayRoot,'--output',(Join-Path $targetRoot 'audit')) 'audit'
} finally { Pop-Location }
Write-Output ('Local field-file pipeline complete; evidence: '+$targetRoot)




