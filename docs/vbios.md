# VBIOS: diagnóstico y respaldo (no flasheo)

## MSI-01

### Objetivo de recuperación a valores de fábrica (07/12/2026)
- La prioridad del propietario es restaurar MSI-01 a fábrica **solo si se demuestra que el VBIOS instalado está modificado/no corresponde a la ROM oficial exacta**, y recuperar el rendimiento nominal completo.
- Especificación pública MSI para Radeon RX 5700 XT MECH OC: base 1670 MHz, Game Clock 1815 MHz, Boost hasta 1925 MHz, memoria 14 Gbps, consumo de tarjeta declarado 225 W, conectores 8-pin + 6-pin y PSU recomendada 750 W. Referencia oficial: https://www.msi.com/Graphics-Card/Radeon-RX-5700-XT-MECH-OC/Specification.
- Interpretación de memoria: MCLK 875 MHz equivale a la velocidad nominal GDDR6 de 14 Gbps; 900 MHz equivale a ~14,4 Gbps y es overclock, no requisito de fábrica. El fallo a 900 MHz no demuestra por sí solo pérdida de rendimiento de fábrica.
- No comparar directamente el límite de 140 W anotado por telemetría/driver con los 225 W de consumo de tarjeta publicados por MSI: primero confirmar si el sensor representa ASIC PPT, potencia de placa o límite PowerPlay. No forzar un límite de 225 W a ciegas.
- Secuencia: (1) conservar ROM y configuración actual; (2) identificar revisión exacta de PCB/SKU y conseguir de MSI la ROM oficial .102 correspondiente o checksum oficial; (3) comparar binariamente/decodificar PowerPlay, voltajes, relojes, straps y límites; (4) si la .102 actual es original, no flashear y buscar límites en driver/LACT, alimentación y térmicos; (5) si está modificada, restaurar únicamente imagen oficial confirmada, con tarjeta directa x16, una AMD, respaldo verificado y recuperación preparada; (6) mantenimiento térmico y validación escalonada a valores nominales antes de cualquier OC.
- No usar el candidato .101 como sustituto de la .102 por coincidencia de modelo/IDs. No escribir VBIOS mientras no se confirme firmware exacto y causa de la limitación.

- PCI 1002:731f / subsystem 1462:3810, Navi10, 40 CU, Samsung GDDR6, 8176 MiB utilizables, en riser Gen1 x1.
- Etiqueta 602-V381-170, MSI Radeon RX 5700 XT MECH OC.
- AMDVBFLASH 4.71: adapter 0, bus 03:00, flash MX25L8006E 1024 KiB, test pass, product 113-MSITV381MH.102, config 102.bin, BIOS 017.001.000.049.000000, 2019/11/12 20:21. Legacy 59392 B y EFI 44032 B.
- Dos lecturas de 1.048.576 bytes idénticas: MSI-01-BACKUP.rom y MSI-01-VERIFICACION.rom. SHA256 `80a3ec2dc10674b825c68defefd5fba9c6221f19a89debccc99f73a008d61253`, checksum flash 0x57F5. Conservar fuera del repo.
- Tabla actual: SCLK 800–1450 MHz, MCLK máximo actual 900 MHz, rango permitido 625–970, curva 800/1125/1450 MHz a aproximadamente 700/713/798 mV; rango voltaje 700–850 mV. Cap 140 W por defecto, mínimo 70 W; máximo observado 140 o 168 W según sesión. LACT sin perfil activo.
- Candidato previo `MSI.RX5700XT.8192.1737770021.rom` (512 KiB, .101, IDs coincidentes; tablas Samsung/Micron, 2100 MHz GPU, 875 memoria, 195 W, 1200 mV, timings distintos): **no está validado para 602-V381-170**, no flashear. Los tamaños diferentes no prueban por sí solos incompatibilidad; una lectura de todo el chip no es equivalente a una ROM distribuida.
- Solicitar firmware oficial a MSI para SKU exacto/revisión y fabricante de memoria. Comparar straps, identificadores, tablas PowerPlay y estructura EFI. No usar coincidencia de versión como única validación.

- 2026-12-05: segundo archivo candidato `MSI.RX5700XT.8192.190805.rom` (524288 bytes). Comparación con `MSI.RX5700XT.8192.1737770021.rom` mediante cmp: idénticos byte por byte; ambos SHA256 `f39b9de5e2a2d9c72924333ac445547d76fcdeb2f3fe9e4ce3ad8dc33139a44b`. Ambos contienen 113-MSITV381MH.101 y versión 017.001.000.049.000000. No constituye una versión adicional ni confirma compatibilidad para SKU 602-V381-170. Sin escritura realizada.

### 2026-12-05: verificación adicional de .101 frente a .102
- Inspección binaria directa: cabecera ATOM a 0x2ac en ambas; subsystem vendor 1462/subsystem device 3810; PCIR vendor 1002 y device 731f en las dos imágenes (Legacy/EFI).
- Cadenas K4Z80325BC y MT61K256M32 presentes en ambos archivos. Estas cadenas y los IDs no demuestran compatibilidad exacta del SKU ni timings/VRM idénticos.
- Config real actual: 102.bin (no 381101.sb); candidato: 101.bin; familia 113-MSITV381MH. La ROM actual Legacy 59392 B, candidata 58880 B; EFI 44032 B ambas. Checksum aditivo Legacy válido (0 mod 256) en ambas, no certificación de autenticidad.
- Catálogo tercero https://modbios.io/v2/vgabios/msi-rx-5700-xt-8192-1737770021 confirma hash y compilación 2019-08-05 de .101. Ficha oficial https://www.msi.com/Graphics-Card/radeon-rx-5700-xt-mech-oc/Specification: memoria 14 Gbps, potencia total nominal 225 W, boost anunciado 1925 MHz (no confundir con techo OD o PPT interno). Soporte oficial https://www.msi.com/Graphics-Card/Radeon-RX-5700-XT-MECH-OC/support no ofrece una confirmación de .101 para este SKU en la información accesible. En foro https://igorslab.de/community/threads/gigabyte-5700-xt-bios-mod-fails.3304/page-95 se menciona .102 y .103, sin archivo original verificado.
- La etiqueta de MSI-01 contiene segmento SB2001; compatible con fecha enero 2020 si corresponde al formato de serial típico, pero no demuestra versión de fábrica. No se publica S/N completo.
- Próximo paso: solicitar a MSI por serial privado la .102 original o confirmación escrita del firmware compatible exacto. Antes de cualquier flash comprobar con amdvbflash -ai y ayuda de la versión instalada; si admite -biosfileinfo, inspeccionar candidato sin escribir. Con GPU directa x16, iGPU activa, una sola AMD, backups externos, energía estable y recuperación preparada; nunca forzar ni desactivar checks. Después de VBIOS oficial, probar en etapas con límites térmicos, frecuencia efectiva y errores kernel. No aumentar carga antes de mantenimiento si se alcanza límite térmico. No hay nueva escritura ni validación al 100%.

### 2026-12-05: verificación en el banco con AMDVBFlash 4.71
- `-i`: adapter 0, bus 03:00, DevID 731F, Navi10, MX25L8006E, ROM 0x100000, test pass.
- `-ai`: PCIID 731F1002, SSID 38101462, Product Name 113-MSITV381MH.102, Config 102.bin, versión 017.001.000.049.000000, fecha 2019-11-12 20:21, Legacy 59392 B, EFI 44032 B; BIOS P/N Not Available.
- `-biosfileinfo` sobre candidato 190805.rom y MSI-01-BACKUP.rom: BIOS P/N not found en ambos. No es un resultado de compatibilidad ni prueba de ROM corrupta (el respaldo de la tarjeta operativa también lo muestra).
- SHA256 del respaldo y verificación: 80a3ec2dc10674b825c68defefd5fba9c6221f19a89debccc99f73a008d61253; candidato: f39b9de5e2a2d9c72924333ac445547d76fcdeb2f3fe9e4ce3ad8dc33139a44b. Transferencia íntegra.
- No se ejecutó escritura. Próximo paso: fabricante confirme por S/N versión original o provea ROM .102 exacta; no forzar comprobaciones ni flashear en riser. No repetir -biosfileinfo sin nueva ROM.

### 2026-12-06: respuesta de soporte MSI (aportada por el propietario)
- MSI no proporciona el archivo BIOS directamente; remite a MSI Center, función Live Update, e indica que sin actualizaciones disponibles se considera instalada la última versión.
- Esta respuesta no confirma que la ROM .101 sea compatible ni que el contenido de .102 instalado sea original. Un número de versión conservado en una ROM modificada puede no generar una actualización disponible.
- Siguiente acción: iniciar Windows con MSI-01 directamente en PCIe x16, una sola AMD, con respaldos completos y sin carga; instalar MSI Center desde https://www.msi.com/Landing/msi-center/download y consultar Support > Live Update > Scan, además de Advanced si aparece. Capturar versión actual y ofrecida, identificar inequívocamente VGA BIOS TV381MH y no instalar todavía. Si no aparece, comprobar si MSI Live Update 6 (manual oficial https://us.msi.com/page/Live-Update-6-Manual) está soportado para esta tarjeta y solicitar al soporte procedimiento de reinstalación del mismo firmware para VBIOS modificado. No actualizar BIOS de placa base por error. No se ha flasheado.

### 2026-12-06: ruta Linux, sin trasladar MSI-01 al equipo personal
- El propietario prefiere mantener la GPU en el banco Pop!_OS. AMDVBFlash 4.71 ya permite respaldo y escritura nativos; falta ROM oficial exacta, no herramienta de flash.
- MSI Center requiere Windows 10/11 x64 según https://download-2.msi.com/archive/mnu_exe/mb/MSICENTER.pdf; Wine/Proton no son rutas validadas para acceso PCIe ni escritura de firmware. No flashear con ellos.
- Consulta nativa propuesta (sin actualizar firmware): `sudo apt install -y fwupd`, `sudo fwupdmgr refresh`, `fwupdmgr get-devices`, `fwupdmgr get-updates`. Referencia https://github.com/fwupd/fwupd/blob/main/src/fwupdmgr.md. Soporte LVFS específico para esta GPU no confirmado; esperar resultado. No ejecutar `fwupdmgr update`.
- Alternativa: iniciar Windows en el mismo banco usando SSD de repuesto (desconectar SSD de diagnóstico al instalar para protegerlo), GPU directa x16, iGPU y una sola AMD. Consultar Live Update sin aplicar firmware; pedir al soporte enlace oficial o reinstalación de .102 si no hay actualización. No se ha flasheado.


### 2026-12-07: lectura independiente desde Windows To Go (GPU-Z)
- MSI Center > Actualización avanzada, escaneo del 07/12/2026: muestra “No hay actualizaciones disponibles / Ya está todo actualizado”. La pantalla no identifica RX 5700 XT ni VGA BIOS; por tanto, no demuestra que MSI Center haya consultado o validado la VBIOS de la GPU. No se instaló nada.
- GPU-Z 2.72.0, seleccionando AMD Radeon RX 5700 XT (no la iGPU Intel UHD 610), muestra GPU Navi 10 C1, subvendor MSI, Device ID 1002:731F, Subsystem 1462:3810, Samsung GDDR6 8192 MB y BIOS Version 017.001.000.049.000000. Coincide con la identidad registrada de MSI-01.
- GPU-Z guardó `MSI-01-GPUZ-WINDOWS.rom`: 524288 bytes (512 KiB), SHA256 `3C7B8DFC12AE0AF2745E69670F53C61895511B4D2A7C78A57858B0A6E4888842`. Es una extracción de 512 KiB, no una lectura completa del chip MX25L8006E de 1 MiB obtenida con AMDVBFlash.
- El tamaño coincide con el candidato .101 de 512 KiB, pero el hash de Windows no coincide con el candidato (`f39b9de5e2a2d9c72924333ac445547d76fcdeb2f3fe9e4ce3ad8dc33139a44b`); no son byte por byte idénticos. El campo BIOS Version de GPU-Z solo muestra 017.001.000.049.000000 y no permite por sí solo distinguir la configuración .101 de la .102, pues ambas se han visto con esa misma cadena.
- Inspección estática del archivo adjunto: el hash calculado vuelve a ser `3c7b8dfc12ae0af2745e69670f53c61895511b4d2a7c78a57858b0a6e4888842`; tamaño 524288 bytes. Cabecera PCI ROM válida `55 AA`; puntero PCIR en `0x2D4`; puntero ATOM en `0x2AC`.
- Cadenas internas explícitas: `113-MSITV381MH.102`, `102.bin`, `ATOMBIOSBK-AMD VER017.001.000.049.000000`, fecha `11/12/19 20:21` y ruta de compilación `MSI_NAVI10_V381_11_XT_OC_07S_MECH0723\config.h`. Por tanto, esta extracción se identifica internamente como configuración **.102**, no como .101. Esto identifica la etiqueta/configuración del firmware, pero no demuestra que el contenido sea íntegramente de fábrica o no modificado.
- El chip contiene cadena de memoria `K4Z80325BC`, coherente con Samsung GDDR6 registrada. Las dos estructuras PCIR (Legacy y EFI) anuncian Vendor `1002`, Device `731F`; el segundo bloque es tipo EFI y marca fin de cadena.
- Cadena de imágenes PCI: Legacy en offset `0x00000`, longitud declarada 59392 bytes (116 bloques de 512), suma de bytes módulo 256 = 0; EFI en offset `0x0E800`, longitud declarada 44032 bytes (86 bloques), tipo EFI, indicador de última imagen. Longitud conjunta declarada: 103424 bytes. El archivo GPU-Z mide 512 KiB y contiene además datos fuera de esas dos imágenes; no truncar ni reconstruirlo a partir de las longitudes PCIR.
- Suma aritmética de los 512 KiB completos módulo 65536 = `0x57F5`, coincidente con el checksum de flash `0x57F5` anotado previamente para el respaldo de 1 MiB. Esta coincidencia es una comprobación débil/no criptográfica y no sustituye la comparación byte a byte; no demuestra por sí sola que ambos dumps sean idénticos.
- El hash difiere del candidato .101 (`f39b9de5e2a2d9c72924333ac445547d76fcdeb2f3fe9e4ce3ad8dc33139a44b`), por lo que no son idénticos byte a byte. Falta comparar el adjunto con el respaldo completo de 1 MiB y con el archivo .101 real para localizar diferencias, validar el mapeo de regiones y comparar tablas PowerPlay/timings. No se ha flasheado.
- Comparación binaria de los cuatro archivos adjuntados el 07/12/2026:
  - `MSI-01-BACKUP.rom` y `MSI-01-VERIFICACION.rom`: ambos 1.048.576 bytes, SHA256 `80a3ec2dc10674b825c68defefd5fba9c6221f19a89debccc99f73a008d61253`, idénticos byte por byte.
  - Los primeros 524.288 bytes del backup tienen SHA256 `3c7b8dfc12ae0af2745e69670f53c61895511b4d2a7c78a57858b0a6e4888842` y son idénticos byte por byte a `MSI-01-GPUZ-WINDOWS.rom` extraído por GPU-Z. Se confirma que Windows leyó exactamente la primera mitad del dump Linux.
  - Los últimos 524.288 bytes del dump de 1 MiB son todos `00`; no contienen una segunda imagen ROM. Esto explica la diferencia de tamaño entre la lectura del chip (1 MiB) y la extracción GPU-Z (512 KiB). No asumir por ello un segundo firmware.
  - `MSI.RX5700XT.8192.190805.rom` y `MSI.RX5700XT.8192.1737770021.rom`: ambos 524.288 bytes, SHA256 `f39b9de5e2a2d9c72924333ac445547d76fcdeb2f3fe9e4ce3ad8dc33139a44b`, idénticos byte por byte; solo representan un candidato .101, no dos candidatos independientes.
  - Comparación de la imagen actual .102 (primera mitad del backup/GPU-Z) contra el candidato .101: 125.270 bytes distintos de 524.288 (23,89 %), distribuidos en 8.480 tramos de diferencia. No son imágenes equivalentes ni una diferencia limitada al nombre/fecha.
  - PCIR: ambas identifican Vendor 1002 / Device 731F y tienen Legacy + EFI. La .102 declara Legacy 59.392 bytes y EFI 44.032 bytes; la .101 declara Legacy 58.880 bytes y EFI 44.032 bytes. El checksum aditivo del bloque Legacy es válido en ambas, pero no certifica autenticidad ni compatibilidad exacta.
  - Los archivos BACKUP y VERIFICACION son idénticos; el contenido demuestra igualdad, no por sí solo que las capturas se hicieran en dos sesiones independientes.
- Pendiente: decodificar y comparar específicamente tablas PowerPlay, límites de potencia/voltaje, niveles de reloj, memory straps/timings y estructura GOP; solicitar a MSI la .102 original o confirmación inequívoca para SKU 602-V381-170 y Samsung GDDR6. No flashear .101 ni modificar la ROM actual.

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
