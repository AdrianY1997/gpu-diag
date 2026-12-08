# Historial técnico

Fechas en archivos y CSV son UTC; hora local Colombia UTC−5. Los archivos de evidencia conservan etiquetas de origen. No se realizó servicio térmico antes de estas pruebas.

## Preparación
- Se diseñó un USB booteable desde Windows con Ventoy, Ubuntu para AMD, Pop!_OS NVIDIA para RTX, memtest_vulkan, scripts y ZIP de resultados. Versiones v1, v2 universal y v2.1 con SSH opcional para Live.
- Se migró el banco a SSD con Pop!_OS 24.04 LTS, actualización, vídeo por iGPU, BIOS para minería, SSH/Tailscale y LACT. Se integró monitor LACT al diagnóstico (2.1.1) para generar un ZIP único.
- Pruebas de riser individual y directo; Gen1 seleccionado para estabilidad en risers. No se ha validado carga simultánea de las seis tarjetas.
- Conexión remota ocasionalmente intermitente: Tailscale activo y ping directo posible, puerto 22 llegó a funcionar por Tailscale; conexión LAN rechazada en un momento. En una prueba de tethering USB, ping externo 30/30 sin pérdida, promedio 32 ms, picos 249 ms. Se habilitó autoconexión NetworkManager, tailscaled y ssh. No asumir que caída SSH equivale a GPU reset.

## RTX 3070 EVGA
Driver NVIDIA 595.104.02, CUDA reportado 13.2. Núcleo reposo 42 °C, memoria y hotspot no expuestos por nvidia-smi. Ventiladores intermitentes en reposo pueden corresponder a control automático. Primer intento cancelado al aviso de sensores, segundo informe quedado IN_PROGRESS tras congelación. Después 2 fases PASS (21.081 iteraciones, core hasta 70 °C), extensión 6 fases PASS (63.197, hasta 71 °C). Sin validar temperaturas faltantes. Se desea usar en PC personal, sustituyendo RX 5700 XT PowerColor; tirones previos incluso en escritorio Windows, aún sin causa demostrada. GPU-Z bus reportó cambio x16 4.0 @ x16 1.1 a 1.3; no basta para concluir fallo, verificar enlace bajo carga, driver, eventos, temperaturas y latencia. No confundir las pruebas Linux con validación del escritorio Windows.

## MSI-01 (recuperación detallada)
- Inicio: 900 MHz MCLK, parada por pérdida sensor, tanto con riser como directo, a 13, 294 y 299 s. En el kernel se confirmó ring gfx timeout de memtest_vulkan, reset BACO y pérdida VRAM; no era solamente sensor ausente. Un reset suele invalidar la telemetría. Error inicial de escritura sysfs por GPU suspendida: `power/control=on` permitió acceder a OD.
- 625 MHz: estándar 2 fases/22.388 iter., extensión 6 fases/67.146, riser 2 fases/22.338. VRAM hasta 90 °C con ventilación automática en extensión. Control a 900 MHz falló en 25 s.
- 875 MHz: estándar 2 fases/26.616, VRAM 92 °C; con ventilador fijo 70% extensión 6 fases/79.706, máximos 50/57/78 °C.
- 900 MHz con 70%: un estándar completó 2 fases/26.747; extensión falló a 298 s (máximos 51/57/78). Ensayo V825 falló a 297 s (52/59/78). Dos ensayos FIXED-FAN70 fallaron tras una fase PASS + 22 s, y a 16 s respectivamente. Bajar temperatura no eliminó la inestabilidad. No elevar voltaje a ciegas ni insistir a 900.
- Recuperación a 875: seis fases/79.845, máximos 52/59/78 °C. Dos extendidas a 875 suman 159.551 iteraciones registradas. El perfil de fábrica sigue pendiente; no es prueba de daño físico definitivo ni de reparación completa.
- Identificación VBIOS .102 y respaldo doble verificado (ver vbios.md). Se comparó candidato .101; no validado para SKU.
- 5 dic 00:47:31–00:53:19 local: VRAM doble, 173 lecturas, dos procesos memtest estándar PASS, 6862 iteraciones por proceso, 3.5GB comprobados por iteración cada uno, total 13.724. Ocupación 7454/8176 MiB (91,2%) durante carga; máximos 51/58/78 °C; sin reset/error en kernel registrado. No equivale a verificar físicamente cada byte ocupado. MCLK previsto 875, no ausente de toda historia pero no registrado en ese ZIP. No hay razón para repetir inmediatamente; esperar firmware/térmico.

- 2026-12-05: segundo archivo candidato `MSI.RX5700XT.8192.190805.rom` (524288 bytes). Comparación con `MSI.RX5700XT.8192.1737770021.rom` mediante cmp: idénticos byte por byte; ambos SHA256 `f39b9de5e2a2d9c72924333ac445547d76fcdeb2f3fe9e4ce3ad8dc33139a44b`. Ambos contienen 113-MSITV381MH.101 y versión 017.001.000.049.000000. No constituye una versión adicional ni confirma compatibilidad para SKU 602-V381-170. Sin escritura realizada.

- Inspección adicional de .101: IDs coinciden, configuración .101 vs .102, checksum Legacy válido; no confirma SKU exacto. Solicitar ROM original a MSI (ver vbios.md).

- AMDVBFlash 4.71 confirmó hardware y hashes; -biosfileinfo no extrae P/N de ninguno de los archivos. Sin cambios en VBIOS.

- 6 dic: soporte MSI remite a MSI Center Live Update para obtener firmware, sin enviar ROM. Pendiente escaneo Windows; no confirma contenido de fábrica ni compatibilidad .101.


- 2026-12-07: Windows To Go. MSI Center > Actualización avanzada mostró “No hay actualizaciones disponibles / Ya está todo actualizado”; la pantalla no identifica VGA BIOS ni RX 5700 XT, por lo que no confirma el estado de firmware de la GPU. No se aplicó ninguna actualización.
- 2026-12-07: GPU-Z 2.72.0, tras seleccionar AMD Radeon RX 5700 XT en el selector (la primera captura mostraba la iGPU Intel UHD 610), identificó Navi 10 C1, MSI, PCI 1002:731F, subsistema 1462:3810 y Samsung GDDR6 8192 MB. BIOS Version mostrada: 017.001.000.049.000000.
- 2026-12-07: el propietario aportó cuatro ROM para comparación. `MSI-01-BACKUP.rom` y `MSI-01-VERIFICACION.rom` son idénticos (1.048.576 B, SHA256 `80a3ec2dc10674b825c68defefd5fba9c6221f19a89debccc99f73a008d61253`). La mitad inicial (524.288 B) coincide byte por byte con `MSI-01-GPUZ-WINDOWS.rom` (SHA256 `3c7b8dfc12ae0af2745e69670f53c61895511b4d2a7c78a57858b0a6e4888842`); la mitad final del dump de 1 MiB contiene exclusivamente bytes `00`. Por tanto, GPU-Z extrajo exactamente la imagen de 512 KiB almacenada al inicio del respaldo Linux.
- Los candidatos `MSI.RX5700XT.8192.190805.rom` y `MSI.RX5700XT.8192.1737770021.rom` son idénticos entre sí (524.288 B, SHA256 `f39b9de5e2a2d9c72924333ac445547d76fcdeb2f3fe9e4ce3ad8dc33139a44b`), por lo que hay un solo candidato .101.
- La comparación entre la imagen actual .102 (primeros 512 KiB del backup) y el candidato .101 detecta 125.270 bytes distintos de 524.288 (23,89 %) en 8.480 tramos. PCIR Vendor/Device son 1002:731F en ambos; Legacy .102 = 59.392 B, Legacy .101 = 58.880 B; EFI = 44.032 B en ambos. Checksum aditivo Legacy válido en ambas imágenes, sin que esto certifique autenticidad o compatibilidad de SKU. Pendiente decodificar tablas PowerPlay/straps/timings y conseguir confirmación MSI para SKU 602-V381-170. Sin flasheo.
- Extracción GPU-Z `MSI-01-GPUZ-WINDOWS.rom`: 524288 bytes; SHA256 `3c7b8dfc12ae0af2745e69670f53c61895511b4d2a7c78a57858b0a6e4888842`. Análisis estático: cabecera 55AA, PCIR en 0x2D4, ATOM en 0x2AC; cadenas `113-MSITV381MH.102`, `102.bin`, `ATOMBIOSBK-AMD VER017.001.000.049.000000`, fecha 11/12/19 20:21 y ruta `MSI_NAVI10_V381_11_XT_OC_07S_MECH0723\config.h`. Identifica configuración .102, pero no certifica que no esté modificada. Cadena `K4Z80325BC` (Samsung GDDR6); dos PCIR Vendor 1002 / Device 731F, Legacy 59392 B (checksum módulo 256 = 0) y EFI 44032 B. Suma aritmética de 512 KiB módulo 65536 = 0x57F5, igual al checksum anotado del backup de 1 MiB, pero no prueba identidad binaria. El hash difiere del candidato .101 (`f39b9de5e2a2d9c72924333ac445547d76fcdeb2f3fe9e4ce3ad8dc33139a44b`). Pendiente comparar byte a byte con backup de 1 MiB y ROM .101 real; no se ha flasheado.

## MSI-02, MSI-03, MSI-04
- MSI-02: hotspot salto a 102 °C, edge 51, VRAM 46, fase 1,1 s; guard activado. Prioridad térmica.
- MSI-03: primer intento sin dGPU detectada (solo iGPU); directo y Gen1 completaron 2 fases cada uno, 26.873 y 26.791 iteraciones, máximos 65/82/84 y 63/86/84. Evidencia de VBIOS ajustado para minería; revisión pendiente.
- MSI-04 inicial: 100 °C hotspot a 6,2 s. MSI-04-B: 107 °C a 2,1 s. ROM distinta entre intentos. MSI-02 no tenía etiqueta física anotada inicialmente; pudo existir confusión. Ambas situaciones requieren servicio térmico y reconciliar etiquetas, no afirmar que son la misma GPU por tener marca y síntomas iguales.

## PowerColor
- Informe MSI-05 corresponde a PowerColor (PC-01), no MSI adicional: 2 fases/26.450, 73/86/82 °C, 95 W máximo.
- PC-02 Red Devil: 2 fases/30.525, 64/95/86 °C, 191 W máximo. Hotspot preocupante; mantenimiento pendiente.
- El usuario confirmó seis AMD, no diez.

## Interpretación
El guard tiene umbrales conservadores propios: AMD 85/100/95 °C; NVIDIA 80/95/90 si disponibles. Un PASS es el marcador estándar, no certificación del dispositivo completo. El kit interrumpe deliberadamente el test tras el marcador y puede registrar exit -9 sin implicar fallo. Asignaciones Vulkan que retroceden a un bloque menor no son por sí solas errores de memoria. Revisar siempre resets, errores, pérdida de sensores, cobertura y condiciones. Comparar resultados con misma configuración, no extrapolar a minería continua.
