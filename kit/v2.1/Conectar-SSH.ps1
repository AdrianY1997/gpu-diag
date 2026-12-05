#requires -Version 5.1
$ErrorActionPreference='Stop'
$dir=Join-Path $env:LOCALAPPDATA 'GPU-Diag-SSH'
$key=Join-Path $dir 'id_ed25519'
if (!(Test-Path $key)) { throw 'Primero prepara o actualiza el USB en este usuario de Windows.' }
foreach ($cmd in @('ssh.exe','scp.exe')) { if (!(Get-Command $cmd -ErrorAction SilentlyContinue)) { throw 'Instala Cliente OpenSSH en Windows.' } }
$ip=Read-Host 'IPv4 que muestra el banco Linux'
$parsed=$null
if (![System.Net.IPAddress]::TryParse($ip,[ref]$parsed) -or $parsed.AddressFamily -ne [System.Net.Sockets.AddressFamily]::InterNetwork -or $ip -notmatch '^\d{1,3}(\.\d{1,3}){3}$') { throw 'IPv4 invalida.' }
$user=Read-Host 'Usuario SSH que muestra Linux'
if ($user -notmatch '^[a-z_][a-z0-9_-]{0,31}$') { throw 'Usuario invalido.' }
if (!(Test-NetConnection -ComputerName $ip -Port 2222 -InformationLevel Quiet -WarningAction SilentlyContinue)) { throw 'No se alcanza TCP 2222. Revisa IP, Wi-Fi, anclaje USB y aislamiento de red.' }
# Live OS regenerates its host key each boot. Each invocation uses an isolated known_hosts;
# user MUST compare the fingerprint on the physical console on the first connection.
$known=Join-Path $dir ('known_hosts_'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType File -Path $known | Out-Null
$opts=@('-i',$key,'-o','IdentitiesOnly=yes','-o',"UserKnownHostsFile=$known",'-o','GlobalKnownHostsFile=NUL','-o','HostKeyAlgorithms=ssh-ed25519')
$target="$user@$ip"
try {
    Write-Host 'Compara la huella SHA256 con la que muestra el banco. Acepta solo si coincide.'
    & ssh.exe @opts -o 'StrictHostKeyChecking=ask' -p 2222 -t $target
    if ($LASTEXITCODE -ne 0) { Write-Warning 'La sesion SSH termino con error.' }
    if ((Get-Item $known).Length -gt 0 -and (Read-Host 'Descargar los ZIP de informes a este PC? (S/N)') -match '^[sS]$') {
        $dest=Join-Path (Join-Path $env:USERPROFILE 'Downloads') 'GPU-Diag-Reports'
        New-Item -ItemType Directory -Force $dest | Out-Null
        & scp.exe @opts -o 'StrictHostKeyChecking=yes' -P 2222 "${target}:gpu-diag-reports/*.zip" $dest
        if ($LASTEXITCODE -ne 0) { Write-Warning 'No se descargaron todos los archivos. Verifica que haya ZIP y permisos de lectura.' } else { Write-Host "Informes en $dest" }
    }
} finally { Remove-Item $known -ErrorAction SilentlyContinue }
