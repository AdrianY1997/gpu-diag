#requires -Version 5.1
$ErrorActionPreference='Stop'
$vols=@(Get-Volume | Where-Object { $_.FileSystemLabel -eq 'GPUDIAG' -and $_.DriveLetter })
if ($vols.Count -ne 1) { throw 'Conecta exactamente un USB GPUDIAG preparado con v2.' }
$root="$($vols[0].DriveLetter):\"
$kit=Join-Path $root 'GPU-DIAG'
if (!(Test-Path (Join-Path $kit 'tools\versions.json')) -or !(Test-Path (Join-Path $root 'REPORTS'))) { throw 'No parece un USB GPU-Diag preparado.' }
$pub=& (Join-Path $PSScriptRoot 'Preparar-Clave.ps1')
Copy-Item -LiteralPath $pub -Destination (Join-Path $kit 'ssh-public-key.pub') -Force
foreach ($name in @('ssh-setup.sh','diagnostico.py','diagnostico.sh','LEEME.txt','SSH-LEEME.txt')) { Copy-Item (Join-Path $PSScriptRoot $name) $kit -Force }
Write-Host "Actualizado $root sin formatear; conserva las ISO y los informes."
