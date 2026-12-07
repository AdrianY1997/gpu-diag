# Estado al 5 de diciembre de 2026

## Punto actual
MSI-01: recuperación por software provisional. El VBIOS actual está modificado para minería o tiene límites no típicos de fábrica. A 900 MHz de memoria hay resets repetidos aun con ventilador fijo 70% y con ensayo de voltaje. A 875 MHz, dos pruebas extendidas (12 fases combinadas, 159.551 iteraciones registradas) terminaron sin errores reportados. Prueba doble posterior: dos procesos, 13.724 iteraciones, 7454/8176 MiB ocupados (~91,2%), máximos 51/58/78 °C (edge/hotspot/mem), sin error registrado en kernel de esa prueba. Frecuencia de 875 MHz era el ajuste previsto, no registrada por esa prueba doble. No se ha restaurado VBIOS ni realizado mantenimiento térmico. No operar de forma permanente sin validación posterior.

**Actualización VBIOS:** el segundo candidato 190805.rom es idéntico al .101 anterior (SHA256 f39b9de5e2a2d9c72924333ac445547d76fcdeb2f3fe9e4ce3ad8dc33139a44b). No aporta una confirmación nueva; no flashear.

Actualización: inspección binaria confirma mismos IDs, familia, cadenas Samsung/Micron e imágenes Legacy/EFI; .101 sigue sin confirmación para SKU exacto. Priorizar .102 original de MSI. No se ha flasheado.

AMDVBFlash 4.71 volvió a identificar .102 en adapter 0; -biosfileinfo no encuentra P/N en candidato ni respaldo, hashes verificados en el banco. Compatibilidad exacta pendiente de MSI; no se ha flasheado.

**Respuesta MSI (06 dic):** no facilita la ROM directamente; indica buscar firmware mediante MSI Center Live Update. Próximo paso inmediato: escaneo en Windows (sin flashear), obtener versión ofrecida. Ver docs/vbios.md. Si no hay actualización, pedir reinstalación de la misma versión por posible modificación.

## Siguiente acción
1. No repetir pruebas a 900 MHz ni flashear MSI-01 ahora. Consultar a MSI por ROM de fábrica para SKU 602-V381-170 y Samsung; comparar sin escritura. Preservar los dos respaldos existentes.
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
