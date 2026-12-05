# Operación del banco

## Hardware y arranque
Banco de minería con vídeo de la integrada, GPU objetivo separada, SSD de diagnóstico Pop!_OS 24.04 LTS; GPU-Diag en /opt/gpu-diag/GPU-DIAG. BIOS: opciones de minería tales como Above 4G decoding, vídeo primario IGD y Gen1 para ensayos con riser (nombres dependen de placa). No cambiar globalmente ReBAR, CSM o Secure Boot sin anotar estado previo y necesidad. Se utilizó Corsair HX1000 con seis puertos modulares compartidos CPU/PCIe, uno ocupado por CPU, sin Add2PSU. No planificar cinco GPUs simplemente por número de puertos: verificar capacidad por cable/conector y potencia total, usar exclusivamente cables compatibles con el modelo exacto de PSU y alimentar GPU y riser desde la misma fuente. No usar SATA para risers; no conectar dos entradas de alimentación al riser. Conectar todos los PCIe requeridos de la GPU (6+8 en modelos que lo requieren). Apagar, desconectar y esperar descarga antes de cambiar hardware.

## SSH / Tailscale
El alias de Windows es gpu-diag; usuario Linux gpudiag. La dirección Tailscale concreta se guarda solo localmente en ~/.ssh/config de Windows. Config de ejemplo (reemplazar placeholders, usar clave privada solo local):
```sshconfig
Host gpu-diag
    HostName <IP_TAILSCALE_DEL_BANCO>
    User gpudiag
    IdentityFile ~/.ssh/<CLAVE_PRIVADA_LOCAL>
    ServerAliveInterval 30
    ServerAliveCountMax 4
```
En Pop!_OS, instalar y habilitar OpenSSH y Tailscale siguiendo fuentes oficiales. Copiar solo la clave pública a ~/.ssh/authorized_keys, chmod 700 ~/.ssh y chmod 600 authorized_keys. Evitar publicar puerto SSH a Internet. Confirmar acceso desde segunda sesión antes de modificar una configuración existente.
```bash
sudo systemctl enable --now tailscaled ssh
tailscale status
ip route
sudo ss -lntp | grep ':22'
nmcli connection show
sudo nmcli connection modify "Wired connection 2" connection.autoconnect yes connection.autoconnect-retries 0
```
El nombre de conexión debe comprobarse antes de modificar. Tethering USB del celular funciona si provee conectividad. Para diagnosticar caída desde PowerShell:
```powershell
tailscale status
tailscale ping gpu-diag
Test-NetConnection gpu-diag -Port 22
ssh -vv gpu-diag
```
Si el alias SSH no resuelve como DNS, usar la IP Tailscale obtenida de status. En banco: `tailscale netcheck`, `ping -c 30 -i 1 1.1.1.1`, journal de ssh/tailscaled/NetworkManager. No habilitar password login indiscriminadamente.

## Pruebas persistentes
En Windows:
```powershell
ssh gpu-diag
```
En Linux, una GPU discreta de prueba a la vez:
```bash
lspci -Dnnk | grep -A4 -Ei 'VGA|3D|Display'
sudo lact cli list
sudo lact cli stats
tmux new -s diagnostico
sudo gpu-diag --card MSI-03 --mode quick
# Solo si está térmicamente apta, supervisada:
sudo gpu-diag --card MSI-03 --mode standard --note "riser Gen1"
```
El ejemplo no autoriza carga inmediata de una tarjeta con parada térmica. Standard dos fases, extended seis, quick inventario. Comprobar `gpu-diag --help` si wrapper difiere. Ctrl+B, luego D separa tmux sin terminar. Volver: `tmux ls`, `tmux attach -t diagnostico`. Recuperar scrollback si sigue sesión: `tmux capture-pane -pt diagnostico -S - > ~/diagnostico-tmux.log`. Si la sesión terminó, recuperar ZIP/carpeta del REPORTS, no se recupera scrollback de sesión destruida. No iniciar carga sin tmux si se perderá red; la carga local no necesita Internet, pero no dejar tarjeta sospechosa sin supervisión.

```bash
sudo gpu-sensors
sudo journalctl -k -b --no-pager | grep -Ei 'amdgpu|NVRM|Xid|timeout|reset|fault|AER'
sudo journalctl -k -b -1 --no-pager
# Activar journal persistente si se confirma que no existe:
sudo mkdir -p /var/log/journal
sudo systemd-tmpfiles --create --prefix /var/log/journal
sudo journalctl --flush
```
Monitor LACT integrado por parche 2.1.1, no necesita otro gpu-sensors durante prueba normal. Para localizar y descargar resultados:
```bash
sudo find /opt/gpu-diag -type f -name '*.zip'
```
Desde Windows (no desde el SSH Linux):
```powershell
scp "gpu-diag:/ruta/real/REPORTS/archivo.zip" "$env:USERPROFILE\Desktop"
scp "$env:USERPROFILE\Desktop\script.sh" gpu-diag:~/
```
Si SCP falla, verificar ruta/permiso en Linux primero, no cambiar permisos globales del sistema.

## Lectura AMD y parámetros
```bash
GPU=/sys/bus/pci/devices/0000:03:00.0
echo on | sudo tee "$GPU/power/control"
sudo cat "$GPU/pp_od_clk_voltage"
sudo cat "$GPU/pp_dpm_sclk"
sudo cat "$GPU/pp_dpm_mclk"
sudo grep -H . "$GPU"/hwmon/hwmon*/power1_cap*
sudo lact cli info
sudo lact cli stats
sudo cat /etc/lact/config.yaml
```
Verificar BDF antes de usar; si se mueve riser puede cambiar. En runtime suspendido, los ficheros pueden faltar o rechazar escritura. No aplicar globalmente ajustes de MSI-01 a otras GPUs. LACT CLI disponible: list/info/stats/snapshot/power-limit/profile/detach/reattach; en la versión instalada no existe subcomando fan. Ventilador automático se verifica en stats. Cambios manuales de frecuencia/potencia solo tras confirmar capacidad y estado; registrar antes y después. Config LACT última versión 7, perfil null, auto_switch_profiles false. El cambio temporal a 875 no se presupone persistente tras reinicio.

## NVIDIA
```bash
nvidia-smi
nvidia-smi -q -d TEMPERATURE
```
No interpretar N/A como temperatura cero. RTX 3070 sin hotspot/VRAM en Linux: prueba supervisada o solo inventario. Windows: GPU-Z/HWiNFO si exponen sensores, comprobar driver NVIDIA, Administrador de dispositivos, eventos Display/WHEA, latencia y bus bajo una carga controlada antes de investigar tirones de escritorio. No se han completado resultados Windows.

## Futuro
Una vez térmico y VBIOS resueltos: pruebas directas y riser por tarjeta, comprobar IDs con múltiples tarjetas solo inventario primero, medir potencia real de pared, validar conectores y PSU, carga de minería incremental, luego estabilidad prolongada. Sin scripts de minería ni perfiles finales todavía.
