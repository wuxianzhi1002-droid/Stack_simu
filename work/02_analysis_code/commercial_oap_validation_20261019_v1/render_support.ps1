param([string]$RunName = 'pdf_review_01')
$ErrorActionPreference='Stop'
$taskRoot=(Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$support=Join-Path $taskRoot 'work/05_reference_materials/commercial_oap_20261019_v1/support_01/EO_25469_DUV_203p2'
$out=Join-Path $taskRoot ('work/04_results_and_datasets/commercial_oap_validation_20261019_v1/'+$RunName)
if(Test-Path -LiteralPath $out){throw 'Refuse overwrite'}
New-Item -ItemType Directory -Path $out | Out-Null
& pdftoppm -png -r 110 -singlefile (Join-Path $support 'drawing.pdf') (Join-Path $out 'drawing')
if($LASTEXITCODE -ne 0){throw 'Drawing render failed'}
& pdftoppm -png -r 110 -singlefile (Join-Path $support 'reflectance_curve.pdf') (Join-Path $out 'reflectance_curve')
if($LASTEXITCODE -ne 0){throw 'Reflectance render failed'}
