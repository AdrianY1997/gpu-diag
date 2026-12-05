#requires -Version 5.1
$ErrorActionPreference='Stop'
$dir=Join-Path $env:LOCALAPPDATA 'GPU-Diag-SSH'
New-Item -ItemType Directory -Force $dir | Out-Null
$key=Join-Path $dir 'id_ed25519'
if (!(Get-Command ssh-keygen.exe -ErrorAction SilentlyContinue)) { throw 'Instala Cliente OpenSSH en Caracteristicas opcionales de Windows.' }
if (!(Test-Path $key)) {
    Write-Host 'Generando clave exclusiva para el banco. Puedes protegerla con una frase de paso.'
    & ssh-keygen.exe -t ed25519 -f $key -C 'GPU-Diag-Windows' | Out-Host
    if ($LASTEXITCODE -ne 0) { throw 'No se genero la clave.' }
}
if (!(Test-Path "$key.pub")) { throw 'Falta la clave publica; revisa la carpeta GPU-Diag-SSH.' }
# Output only the public-key pathname.
Write-Output "$key.pub"
