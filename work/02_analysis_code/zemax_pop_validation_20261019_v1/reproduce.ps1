param([string]$RunName = ('replay_' + (Get-Date -Format 'yyyyMMdd_HHmmss')))
$ErrorActionPreference = 'Stop'
if ($RunName -notmatch '^[a-zA-Z0-9_-]+$') { throw 'RunName must be a unique ASCII name' }
$taskRoot = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$pythonExe = Join-Path $taskRoot 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe'
$resultRoot = Join-Path $taskRoot 'work/04_results_and_datasets/zemax_pop_validation_20261019_v1'
$runFolder = Join-Path $resultRoot $RunName
$readbackFolder = Join-Path $resultRoot ($RunName + '_readback')
$deliveryFolder = Join-Path $resultRoot ($RunName + '_delivery')
if ((Test-Path -LiteralPath $runFolder) -or (Test-Path -LiteralPath $readbackFolder) -or (Test-Path -LiteralPath $deliveryFolder)) { throw 'Refuse overwrite' }
& $pythonExe -B -u (Join-Path $PSScriptRoot 'run_pop_v3.py') --output $runFolder 1> (Join-Path $resultRoot ($RunName + '_pop.stdout.txt')) 2> (Join-Path $resultRoot ($RunName + '_pop.stderr.txt'))
if ($LASTEXITCODE -ne 0) { throw 'POP control failed; artifacts preserved' }
& $pythonExe -B -u (Join-Path $PSScriptRoot 'verify_outputs_v2.py') --run $runFolder --output $readbackFolder 1> (Join-Path $resultRoot ($RunName + '_verify.stdout.txt')) 2> (Join-Path $resultRoot ($RunName + '_verify.stderr.txt'))
if ($LASTEXITCODE -ne 0) { throw 'Readback failed; artifacts preserved' }
& $pythonExe -B -u (Join-Path $PSScriptRoot 'finalize_delivery.py') --run $runFolder --readback $readbackFolder --output $deliveryFolder 1> (Join-Path $resultRoot ($RunName + '_delivery.stdout.txt')) 2> (Join-Path $resultRoot ($RunName + '_delivery.stderr.txt'))
if ($LASTEXITCODE -ne 0) { throw 'Conversion control failed; artifacts preserved' }
Write-Output $deliveryFolder
