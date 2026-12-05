# VBIOS: diagnóstico y respaldo (no flasheo)

## MSI-01
- PCI 1002:731f / subsystem 1462:3810, Navi10, 40 CU, Samsung GDDR6, 8176 MiB utilizables, en riser Gen1 x1.
- Etiqueta 602-V381-170, MSI Radeon RX 5700 XT MECH OC.
- AMDVBFLASH 4.71: adapter 0, bus 03:00, flash MX25L8006E 1024 KiB, test pass, product 113-MSITV381MH.102, config 102.bin, BIOS 017.001.000.049.000000, 2019/11/12 20:21. Legacy 59392 B y EFI 44032 B.
- Dos lecturas de 1.048.576 bytes idénticas: MSI-01-BACKUP.rom y MSI-01-VERIFICACION.rom. SHA256 `80a3ec2dc10674b825c68defefd5fba9c6221f19a89debccc99f73a008d61253`, checksum flash 0x57F5. Conservar fuera del repo.
- Tabla actual: SCLK 800–1450 MHz, MCLK máximo actual 900 MHz, rango permitido 625–970, curva 800/1125/1450 MHz a aproximadamente 700/713/798 mV; rango voltaje 700–850 mV. Cap 140 W por defecto, mínimo 70 W; máximo observado 140 o 168 W según sesión. LACT sin perfil activo.
- Candidato previo `MSI.RX5700XT.8192.1737770021.rom` (512 KiB, .101, IDs coincidentes; tablas Samsung/Micron, 2100 MHz GPU, 875 memoria, 195 W, 1200 mV, timings distintos): **no está validado para 602-V381-170**, no flashear. Los tamaños diferentes no prueban por sí solos incompatibilidad; una lectura de todo el chip no es equivalente a una ROM distribuida.
- Solicitar firmware oficial a MSI para SKU exacto/revisión y fabricante de memoria. Comparar straps, identificadores, tablas PowerPlay y estructura EFI. No usar coincidencia de versión como única validación.

- 2026-12-05: segundo archivo candidato `MSI.RX5700XT.8192.190805.rom` (524288 bytes). Comparación con `MSI.RX5700XT.8192.1737770021.rom` mediante cmp: idénticos byte por byte; ambos SHA256 `f39b9de5e2a2d9c72924333ac445547d76fcdeb2f3fe9e4ce3ad8dc33139a44b`. Ambos contienen 113-MSITV381MH.101 y versión 017.001.000.049.000000. No constituye una versión adicional ni confirma compatibilidad para SKU 602-V381-170. Sin escritura realizada.

## Otras MSI
- MSI-02 y MSI-04-B: ROM legacy de 59392 bytes con SHA256 idéntico `0d604f679e8d4ae380efe5406421a2e05e2ff45622e6409141ac86142a72e613`, variante .103 de aspecto fábrica. No es respaldo completo ni confirmación oficial.
- MSI-03: .modificada, límites 1450/900 MHz y 130 W según comparación previa. Hash legacy distinto (ver evidence/results.csv).
- MSI-04 inicial: distinto hash legacy; resolver etiqueta física antes de asignar ROM.
- Nunca copiar .103 a MSI-01 por compartir modelo comercial. Prioridad: respaldo completo de MSI-02, MSI-03 y luego MSI-04.

## Respaldo reproducible en Linux
Instalar amdvbflash de una fuente confiable y comprobar SHA256 publicado antes de ejecutar como root. Ya instalado en /usr/local/bin/amdvbflash en el banco. Con una sola AMD presente:
```bash
sudo amdvbflash -i
sudo amdvbflash -ai
```
Confirmar que adaptador 0 sea la tarjeta etiquetada. Ejemplo MSI-02 (reemplazar etiqueta para las otras):
```bash
mkdir -p ~/VBIOS/MSI-02
cd ~/VBIOS/MSI-02
sudo amdvbflash -s 0 MSI-02-BACKUP.rom
sudo amdvbflash -s 0 MSI-02-VERIFICACION.rom
sudo chown "$USER:$(id -gn)" *.rom
ls -l *.rom
sha256sum *.rom
cmp MSI-02-BACKUP.rom MSI-02-VERIFICACION.rom && echo "OK: RESPALDOS IDENTICOS"
```
Desde Windows:
```powershell
scp -r gpu-diag:VBIOS/MSI-02 "$env:USERPROFILE\Desktop"
```
No se ha ejecutado ningún flasheo. Antes de cualquier escritura exigir compatibilidad exacta, fuente fiable, respaldo verificable, alimentación estable, plan de recuperación y autorización expresa.
