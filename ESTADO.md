# Estado al 8 de diciembre de 2026

## Punto actual
## Objetivo principal de MSI-01
Restaurar la configuración de fábrica **solo si se confirma que la VBIOS actual está modificada o no es la imagen oficial correcta**, y recuperar el rendimiento nominal. Especificación MSI MECH OC: base 1670 MHz, Game 1815 MHz, Boost hasta 1925 MHz, GDDR6 14 Gbps, consumo declarado 225 W, conectores 8-pin + 6-pin. MCLK 875 MHz corresponde a 14 Gbps nominal; 900 MHz es OC (~14,4 Gbps), no objetivo de fábrica. El límite de 140 W registrado en telemetría no se debe equiparar directamente a los 225 W publicados hasta confirmar qué magnitud mide el sensor. Referencia: https://www.msi.com/Graphics-Card/Radeon-RX-5700-XT-MECH-OC/Specification. No flashear .101; primero obtener .102 oficial exacta, comparar tablas PowerPlay/voltajes/straps y separar problemas de firmware, software, térmicos y alimentación.

MSI-01: recuperación por software provisional. El VBIOS actual está modificado para minería o tiene límites no típicos de fábrica. A 900 MHz de memoria hay resets repetidos aun con ventilador fijo 70% y con ensayo de voltaje. A 875 MHz, dos pruebas extendidas (12 fases combinadas, 159.551 iteraciones registradas) terminaron sin errores reportados. Prueba doble posterior: dos procesos, 13.724 iteraciones, 7454/8176 MiB ocupados (~91,2%), máximos 51/58/78 °C (edge/hotspot/mem), sin error registrado en kernel de esa prueba. Frecuencia de 875 MHz era el ajuste previsto, no registrada por esa prueba doble. No se ha restaurado VBIOS ni realizado mantenimiento térmico. No operar de forma permanente sin validación posterior.

**Actualización VBIOS:** el segundo candidato 190805.rom es idéntico al .101 anterior (SHA256 f39b9de5e2a2d9c72924333ac445547d76fcdeb2f3fe9e4ce3ad8dc33139a44b). No aporta una confirmación nueva; no flashear.

Actualización: inspección binaria confirma mismos IDs, familia, cadenas Samsung/Micron e imágenes Legacy/EFI; .101 sigue sin confirmación para SKU exacto. Priorizar .102 original de MSI. No se ha flasheado.

AMDVBFlash 4.71 volvió a identificar .102 en adapter 0; -biosfileinfo no encuentra P/N en candidato ni respaldo, hashes verificados en el banco. Compatibilidad exacta pendiente de MSI; no se ha flasheado.

**Respuesta MSI (06 dic):** no facilita la ROM directamente; indica buscar firmware mediante MSI Center Live Update.
 
**Windows To Go (07 dic):** MSI Center > Actualización avanzada muestra “No hay actualizaciones disponibles”, pero la pantalla no identifica RX 5700 XT ni VGA BIOS; no confirma el estado de la VBIOS de la GPU. GPU-Z 2.72.0 identifica MSI RX 5700 XT, 1002:731F / 1462:3810, Samsung GDDR6 8 GB y BIOS Version 017.001.000.049.000000. Extracción de solo lectura `MSI-01-GPUZ-WINDOWS.rom`: 524288 bytes, SHA256 `3c7b8dfc12ae0af2745e69670f53c61895511b4d2a7c78a57858b0a6e4888842`; contiene `113-MSITV381MH.102` y `102.bin` (configuración .102), ATOMBIOS 017.001.000.049.000000, fecha 11/12/19 20:21, cadena Samsung `K4Z80325BC`, Legacy 59392 B y EFI 44032 B. El hash difiere del candidato .101. La suma de 512 KiB es 0x57F5, coincide con checksum anotado del backup 1 MiB pero no prueba identidad. Comparación binaria completada: los archivos BACKUP y VERIFICACION (1 MiB) son idénticos; sus primeros 512 KiB coinciden byte por byte con la extracción GPU-Z de Windows (SHA256 `3c7b8dfc12ae0af2745e69670f53c61895511b4d2a7c78a57858b0a6e4888842`), y sus últimos 512 KiB son todos `00`. Los dos archivos candidatos .101 también son idénticos entre sí (SHA256 `f39b9de5e2a2d9c72924333ac445547d76fcdeb2f3fe9e4ce3ad8dc33139a44b`), por lo que solo hay un candidato. La imagen actual .102 difiere del .101 en 125.270 bytes (23,89 %); Legacy .102 59.392 B vs .101 58.880 B; EFI 44.032 B en ambas. IDs PCI 1002:731F coincidentes no demuestran compatibilidad exacta. Pendiente decodificar tablas PowerPlay/straps/timings y obtener confirmación/ROM .102 oficial de MSI para SKU 602-V381-170. No se ha flasheado. Ver docs/vbios.md.


**MSI-01 R2 (08 dic):** prueba estándar con PP table R2 (SHA256 `74e8e25d7867ba6f4caa4531608c438358b7966bcbab90d019bc7165cbd31d78`), OD SCLK 1475 MHz / P3 810 mV y MCLK 875 MHz. La PP table activa coincide antes/después; VBIOS legacy sin cambios (SHA256 `7a80d415d81084081f337237e375120869eda477fa1a987ec3caa6dfc510f3c4`). Perfil forzado DPM `auto`, estado DPM `performance`. Dos fases estándar PASS de 330,2 y 329,8 s (26.907 iteraciones); picos edge/junction/VRAM 55/61/80 °C, potencia 98 W, voltaje reportado 800 mV, MCLK 875 MHz y SCLK efectivo alrededor de 1440–1442 MHz (no alcanzó 1475 MHz). Monitor LACT: 697 muestras, cero errores. Cobertura limitada: RADV no pudo reservar los bloques iniciales grandes y la ocupación máxima quedó en 3,69 GiB de 7,98 GiB (~46,2 %). No equivale a prueba completa de VRAM ni estabilidad extendida. La captura kernel incluida termina al inicio de la carga (00:36:40 local), así que no confirma por sí sola la ausencia de resets durante toda la prueba. PWM sysfs 177 (~69,4 %, ~2.800 RPM) pero LACT rotula modo Automatic: discrepancia de modo a revisar. No se ejecutó extended; R2 queda como resultado estándar positivo y provisional, no perfil final de operación.

## Siguiente acción
1. No repetir pruebas a 900 MHz ni flashear MSI-01 ahora. Decodificar y comparar tablas PowerPlay, límites de potencia/voltaje, niveles de reloj y memory straps/timings entre .102 y .101; solicitar a MSI la .102 original o confirmación escrita para SKU 602-V381-170 y Samsung. Preservar los respaldos existentes.
2. Verificar ventilación automática y ajustes con `sudo lact cli stats` y lecturas de sysfs; apagar antes de cambiar tarjeta.
3. Conectar MSI-02 individualmente y obtener dos respaldos completos de VBIOS de solo lectura (ver docs/vbios.md). No someter a carga: hotspot alcanzó 102 °C. Luego MSI-03 de la misma forma; verificar candidato de fábrica por SKU, no copiar ROM sin comprobar.
4. Esperar materiales/herramientas para mantenimiento de las seis tarjetas, en especial MSI-02/MSI-04. Repetir pruebas post-mantenimiento en frecuencia de fábrica verificada.
5. Validar risers uno a uno y luego detección de múltiples GPUs, consumo y estabilidad bajo carga de minería real, sin superar capacidades de PSU/cables.

## Banco
- [x] BIOS de minería configurada, vídeo de la integrada.
- [x] Pop!_OS 24.04 LTS instalado en SSD, sistema actualizado.
- [x] AMD amdgpu y Vulkan operativos en las pruebas; NVIDIA probado anteriormente en Live con RTX 3070; verificar driver NVIDIA en SSD cuando se conecte RTX.
- [x] LACT funcionando; gpu-diag y gpu-sensors migrados y monitor LACT integrado a 2.1.1.
- [x] SSH por Tailscale y alias persistente tras reinicio, hubo cortes de enlace.
- [x] Informes descargados y analizados.
- [ ] Confirmar registros persistentes del kernel.
- [ ] Confirmar detección simultánea de múltiples GPUs mediante risers.
- [ ] Mantenimiento térmico y pruebas post-mantenimiento.
- [ ] Firmware de fábrica exacto de MSI-01; comparación MSI-02/03/04.
- [ ] Validación final de minería y perfiles individuales.
- [ ] RTX 3070: diagnóstico de tirones de escritorio Windows y sensores faltantes, para uso personal (no parte de las seis AMD).
