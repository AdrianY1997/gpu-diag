#requires -Version 5.1
#requires -RunAsAdministrator
[CmdletBinding()]
param([int]$DiskNumber = -1)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$cache = Join-Path $env:LOCALAPPDATA 'GPU-Diag-Cache'
New-Item -ItemType Directory -Force $cache | Out-Null
$pub = & (Join-Path $PSScriptRoot 'Preparar-Clave.ps1')
$headers = @{'User-Agent'='GPU-Diag-Kit/2.1';'Accept'='application/vnd.github+json'}
function Download([string]$Url,[string]$Path) {
    if (Test-Path $Path) { return }
    Write-Host "Descargando $Url"
    $tmp = "$Path.part"
    & curl.exe -fL --retry 3 --output $tmp $Url
    if ($LASTEXITCODE -ne 0) { throw "Descarga fallida: $Url" }
    Move-Item -Force $tmp $Path
}
function Verify-Hash([string]$Path,[string]$Hash) {
    $actual = (Get-FileHash -Algorithm SHA256 $Path).Hash.ToLowerInvariant()
    if ($actual -ne $Hash.ToLowerInvariant()) { throw "SHA256 incorrecto: $Path. Borra ese archivo del cache y reintenta." }
}
function Release-Asset([string]$Repo,[string]$Pattern) {
    $r = Invoke-RestMethod -Headers $headers -Uri "https://api.github.com/repos/$Repo/releases/latest"
    $a = @($r.assets | Where-Object { $_.name -match $Pattern })
    if ($a.Count -ne 1) { throw "No se encontro un unico archivo compatible para $Repo en $($r.tag_name)." }
    $a = $a[0]
    $p = Join-Path $cache $a.name
    Download $a.browser_download_url $p
    if ($a.digest -match '^sha256:([a-fA-F0-9]{64})$') { Verify-Hash $p $Matches[1] }
    else { Write-Warning "Sin SHA256 publicado por GitHub para $($a.name); se registra el hash local." }
    [pscustomobject]@{Path=$p;Name=$a.name;Tag=$r.tag_name;Url=$a.browser_download_url;Sha256=(Get-FileHash $p -Algorithm SHA256).Hash;PublishedDigest=$a.digest}
}
function Eligible($d) { $d.BusType -eq 'USB' -and -not $d.IsBoot -and -not $d.IsSystem -and $d.Size -ge 28GB -and -not $d.IsOffline -and -not $d.IsReadOnly }
$disks = @(Get-Disk | Where-Object { Eligible $_ })
if (!$disks.Count) { throw 'No hay USB elegible (minimo 32 GB nominales, no disco de sistema).' }
$disks | Select-Object Number,FriendlyName,SerialNumber,@{N='GB';E={[math]::Round($_.Size/1GB,1)}} | Format-Table -AutoSize
if ($DiskNumber -lt 0) { $DiskNumber = [int](Read-Host 'Numero del USB a borrar') }
$d = Get-Disk -Number $DiskNumber
if (!(Eligible $d)) { throw 'Disco no elegible.' }
$sourceLetter = (Split-Path -Qualifier $PSScriptRoot).TrimEnd(':')
$sourcePart = Get-Partition -DriveLetter $sourceLetter -ErrorAction SilentlyContinue
if ($sourcePart -and $sourcePart.DiskNumber -eq $DiskNumber) { throw 'Extrae el kit en el disco de Windows, no en el USB de destino.' }
$size = $d.Size; $serial = [string]$d.SerialNumber; $unique = [string]$d.UniqueId; $friendly = [string]$d.FriendlyName
Write-Host "USB elegido: disco $DiskNumber / $friendly / $size bytes. Descargas antes de borrar."
$base = 'https://releases.ubuntu.com/24.04/'
$manifest = Join-Path $cache 'SHA256SUMS'
Remove-Item $manifest -ErrorAction SilentlyContinue
Download "${base}SHA256SUMS" $manifest
$entries = @(Get-Content $manifest | ForEach-Object { if ($_ -match '^([a-fA-F0-9]{64})\s+\*?(ubuntu-(24\.04(?:\.\d+)*)-desktop-amd64\.iso)$') { [pscustomobject]@{Hash=$Matches[1];Name=$Matches[2];Version=[version]$Matches[3]} } })
$iso = $entries | Sort-Object Version -Descending | Select-Object -First 1
if (!$iso) { throw 'No se encontro Ubuntu Desktop 24.04 LTS amd64 en SHA256SUMS.' }
$isoPath = Join-Path $cache $iso.Name
Download "$base$($iso.Name)" $isoPath
Verify-Hash $isoPath $iso.Hash
# Pinned official System76 24.04 NVIDIA build, verified against the published checksum.
$popName = 'pop-os_24.04_amd64_nvidia_29.iso'
$popUrl = "https://iso.pop-os.org/24.04/amd64/nvidia/29/$popName"
$popHash = 'e0e5644c274976f7c66314d6c3d20d5d33f3d3bdf420cd0c7c98b3a4c1d5c214'
$popPath = Join-Path $cache $popName
Download $popUrl $popPath
Verify-Hash $popPath $popHash
$needed = (Get-Item $isoPath).Length + (Get-Item $popPath).Length + 1GB
if ($size -lt $needed) { throw 'USB demasiado pequeno para las dos ISO.' }
$ventoy = Release-Asset 'ventoy/Ventoy' '^ventoy-[\d.]+-windows\.zip$'
$memtest = Release-Asset 'GpuZelenograd/memtest_vulkan' '^memtest_vulkan-.*DesktopLinux_X86_64\.tar\.xz$'
$ventDir = Join-Path $cache ('ventoy-extracted-'+$ventoy.Tag)
if (Test-Path $ventDir) { Remove-Item -Recurse -Force $ventDir }
Expand-Archive -LiteralPath $ventoy.Path -DestinationPath $ventDir
$exe = Get-ChildItem $ventDir -Recurse -Filter Ventoy2Disk.exe | Select-Object -First 1
if (!$exe) { throw 'Ventoy2Disk.exe no encontrado.' }
function Assert-Target {
    $now = Get-Disk -Number $DiskNumber
    if (!(Eligible $now) -or $now.Size -ne $size -or [string]$now.SerialNumber -ne $serial -or [string]$now.UniqueId -ne $unique -or [string]$now.FriendlyName -ne $friendly) { throw 'El disco ha cambiado. Cancelado por seguridad.' }
}
Assert-Target
Write-Warning "SE BORRARA TODO EL DISCO USB $DiskNumber ($friendly). Desconecta los otros USB de almacenamiento antes de iniciar, sin retirar el elegido."
if ((Read-Host "Escribe BORRAR $DiskNumber para continuar") -cne "BORRAR $DiskNumber") { throw 'Cancelado.' }
Assert-Target
$done = Join-Path $exe.DirectoryName 'cli_done.txt'
Remove-Item $done -ErrorAction SilentlyContinue
$p = Start-Process -FilePath $exe.FullName -WorkingDirectory $exe.DirectoryName -ArgumentList @('VTOYCLI','/I',"/PhyDrive:$DiskNumber",'/FS:EXFAT') -PassThru
$deadline = (Get-Date).AddMinutes(15)
while (!(Test-Path $done)) { if ((Get-Date) -gt $deadline) { throw "Ventoy no informo el resultado. Revisa cli_log.txt en $($exe.DirectoryName)." }; Start-Sleep -Seconds 2 }
if ((Get-Content $done -Raw).Trim() -ne '0') { throw "Ventoy fallo. Revisa $($exe.DirectoryName)\cli_log.txt" }
$vol = $null
for ($i=0; $i -lt 45; $i++) {
    Update-HostStorageCache
    $now = Get-Disk -Number $DiskNumber -ErrorAction SilentlyContinue
    if ($now -and $now.BusType -eq 'USB' -and $now.Size -eq $size -and [string]$now.SerialNumber -eq $serial -and !$now.IsBoot -and !$now.IsSystem) {
        $vol = Get-Partition -DiskNumber $DiskNumber | Where-Object DriveLetter | ForEach-Object { Get-Volume -DriveLetter $_.DriveLetter -ErrorAction SilentlyContinue } | Where-Object { $_.FileSystem -eq 'exFAT' -and $_.Size -gt 10GB } | Select-Object -First 1
    }
    if ($vol) { break }; Start-Sleep 2
}
if (!$vol) { throw 'No se encontro la particion exFAT de Ventoy. No se copiara nada a otro disco.' }
$root = "$($vol.DriveLetter):\"
if ($vol.SizeRemaining -lt $needed) { throw 'Espacio insuficiente en el USB.' }
Set-Volume -DriveLetter $vol.DriveLetter -NewFileSystemLabel 'GPUDIAG'
$kit = Join-Path $root 'GPU-DIAG'
New-Item -ItemType Directory -Force $kit,(Join-Path $kit 'tools'),(Join-Path $root 'REPORTS') | Out-Null
Copy-Item $isoPath $root
Copy-Item $popPath $root
Verify-Hash (Join-Path $root $popName) $popHash
Verify-Hash (Join-Path $root $iso.Name) $iso.Hash
Copy-Item (Join-Path $PSScriptRoot 'diagnostico.py'),(Join-Path $PSScriptRoot 'diagnostico.sh'),(Join-Path $PSScriptRoot 'LEEME.txt') $kit
Copy-Item -LiteralPath $pub -Destination (Join-Path $kit 'ssh-public-key.pub')
Copy-Item (Join-Path $PSScriptRoot 'ssh-setup.sh'),(Join-Path $PSScriptRoot 'SSH-LEEME.txt') $kit
Copy-Item $memtest.Path (Join-Path $kit 'tools\memtest.tar.xz')
Verify-Hash (Join-Path $kit 'tools\memtest.tar.xz') $memtest.Sha256
$provenance = [ordered]@{KitVersion='2.1';PopOS=@{Name=$popName;Sha256=$popHash;Source=$popUrl};Ubuntu=@{Name=$iso.Name;Sha256=$iso.Hash;Source=$base};Ventoy=$ventoy;Memtest=$memtest}
# Remove local cache paths from reportable metadata.
$provenance.Ventoy = @{Name=$ventoy.Name;Tag=$ventoy.Tag;Url=$ventoy.Url;Sha256=$ventoy.Sha256;PublishedDigest=$ventoy.PublishedDigest}
$provenance.Memtest = @{Name=$memtest.Name;Tag=$memtest.Tag;Url=$memtest.Url;Sha256=$memtest.Sha256;PublishedDigest=$memtest.PublishedDigest}
$provenance | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 (Join-Path $kit 'tools\versions.json')
Write-Host "LISTO: $root. Expulsa el USB de forma segura. Arranca desde el: Ubuntu para AMD; Pop!_OS NVIDIA para RTX. Usa modo Live, no instalar. Lee GPU-DIAG\LEEME.txt."
