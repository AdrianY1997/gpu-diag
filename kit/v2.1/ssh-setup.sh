#!/usr/bin/env bash
set -euo pipefail
[[ $EUID == 0 ]] || { echo 'Ejecuta con sudo.'; exit 1; }
base=$(cd -- "$(dirname -- "$0")" && pwd)
root=$(dirname "$base")
mountpoint -q "$root" || { echo 'El USB GPUDIAG debe estar montado.'; exit 1; }
[[ -d "$root/REPORTS" && -f "$base/tools/versions.json" ]] || { echo 'USB invalido.'; exit 1; }
user=${SUDO_USER:-}
[[ $user =~ ^[a-z_][a-z0-9_-]{0,31}$ && $user != root ]] || { echo 'Ejecuta desde la cuenta Live mediante sudo, no desde un shell root.'; exit 1; }
home=$(getent passwd "$user" | cut -d: -f6)
[[ -d "$home" ]] || exit 1
sudo -u "$user" sudo -n true || { echo 'La cuenta Live no permite sudo sin contrasena. No se habilitara SSH.'; exit 1; }
key="$base/ssh-public-key.pub"
[[ -f $key ]] || { echo 'Falta la clave publica. Actualiza el USB desde Windows.'; exit 1; }
# Validate one ED25519 key only. Do not trust options from USB.
[[ $(grep -cve '^[[:space:]]*$' "$key") == 1 ]] || exit 1
pub=$(tr -d '\r' < "$key" | awk 'NF {print $1 " " $2}')
[[ $pub =~ ^ssh-ed25519\ [A-Za-z0-9+/=]+$ ]] || { echo 'Clave invalida.'; exit 1; }
# Only run on a live session. Do not configure installed Linux systems by mistake.
if ! grep -Eq '(^|[[:space:]])boot=casper([[:space:]]|$)' /proc/cmdline && ! findmnt -rn -o FSTYPE / | grep -qx overlay; then
  echo 'No se detecto un sistema Live; cancelado.'; exit 1
fi
if ! command -v sshd >/dev/null; then
  echo 'Instalando OpenSSH Server en la sesion Live (requiere Internet).'
  # Suppress auto-start of the distro's default SSH service; use our own config.
  systemctl mask --runtime ssh.service ssh.socket
  apt-get -o Acquire::Retries=2 update
  DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=2 install -y --no-install-recommends openssh-server
fi
ssh-keygen -l -f "$key" >/dev/null
ip -4 -o addr show scope global
mapfile -t ips < <(ip -4 -o addr show scope global | awk '{print $4}' | cut -d/ -f1 | sort -u)
if (( ${#ips[@]} == 1 )); then
  listen=${ips[0]}
elif (( ${#ips[@]} == 0 )); then
  echo 'No hay IPv4 global. Revisa el cable y DHCP.'; exit 1
else
  read -rp 'IPv4 del banco conectada a tu router (o Ethernet directo): ' listen
fi
ip -4 -o addr show scope global | awk '{print $4}' | cut -d/ -f1 | grep -Fxq "$listen" || { echo 'La IPv4 no pertenece al banco.'; exit 1; }
[[ $listen =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]] || exit 1
state=/run/gpu-diag-ssh
install -d -m 0755 "$state" /run/sshd
printf '%s\n' "$pub" > "$state/authorized_keys"
chmod 644 "$state/authorized_keys"
[[ -f $state/host_ed25519 ]] || ssh-keygen -q -t ed25519 -N '' -f "$state/host_ed25519"
cat > "$state/sshd_config" <<CFG
Port 2222
AddressFamily inet
ListenAddress $listen
HostKey $state/host_ed25519
PidFile $state/sshd.pid
AuthorizedKeysFile $state/authorized_keys
AllowUsers $user
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
AuthenticationMethods publickey
PubkeyAuthentication yes
PermitEmptyPasswords no
UsePAM yes
AllowTcpForwarding no
AllowAgentForwarding no
X11Forwarding no
PermitTunnel no
PermitUserEnvironment no
Subsystem sftp internal-sftp
CFG
# Root-owned launcher, with shell quoting for USB paths.
{
  printf '#!/bin/bash\nset -e\nexec bash %q "$@"\n' "$base/diagnostico.sh"
} > /usr/local/bin/gpu-diag
chmod 755 /usr/local/bin/gpu-diag
if [[ -e "$home/gpu-diag-reports" && ! -L "$home/gpu-diag-reports" ]]; then
  echo 'Ya existe una carpeta gpu-diag-reports; no se reemplazara.'; exit 1
fi
sudo -u "$user" ln -sfn "$root/REPORTS" "$home/gpu-diag-reports"
sudo -u "$user" test -r "$root/REPORTS" && sudo -u "$user" test -x "$root/REPORTS" || echo 'AVISO: la cuenta Live no puede leer REPORTS; descarga SCP podria fallar.'
/usr/sbin/sshd -t -f "$state/sshd_config"
if [[ -f $state/sshd.pid ]]; then
  old=$(cat "$state/sshd.pid")
  if [[ $old =~ ^[0-9]+$ && -r /proc/$old/cmdline ]] && tr '\0' ' ' < /proc/$old/cmdline | grep -Fq "$state/sshd_config"; then kill "$old"; sleep 1; fi
fi
/usr/sbin/sshd -f "$state/sshd_config" -E "$state/sshd.log"
echo 'SSH listo (solo clave publica, configuracion temporal Live).'
printf 'Usuario: %s\nIPv4: %s\nPuerto: 2222\n' "$user" "$listen"
ssh-keygen -lf "$state/host_ed25519.pub"
echo 'Compara esta huella con Windows antes de aceptar.'
echo 'Ejemplo remoto: sudo gpu-diag --card MSI-01 --mode standard'
