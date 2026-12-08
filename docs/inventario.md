# Inventario físico y estado

Son seis AMD RX 5700 XT para minería: cuatro MSI MECH OC y dos PowerColor. La EVGA RTX 3070 es adicional, destinada al PC personal para sustituir la RX 5700 XT PowerColor de juegos. No confundir esta última con el inventario minero sin confirmación.

| Etiqueta | Modelo / SKU conocido | Resultado pre-mantenimiento | Acción |
|---|---|---|---|
| MSI-01 | MSI Radeon RX 5700 XT MECH OC, 602-V381-170, Samsung GDDR6 | Inestable 900 MHz; 875 MHz provisionalmente estable; doble uso de VRAM ~91%; GPU-Z Windows identifica 1002:731F / 1462:3810 | Dos respaldos completos Linux idénticos; extracción GPU-Z adicional de 512 KiB (hash en vbios.md), comparación pendiente; verificar VBIOS de fábrica y servicio térmico |
| MSI-02 | MSI MECH OC, 602-V381-42 | Parada hotspot 102 °C en 1,1 s de fase | No cargar hasta mantenimiento; respaldo VBIOS |
| MSI-03 | MSI MECH OC, 602-V381-42 | Directo y Gen1: dos fases PASS cada uno; 65/82/84 y 63/86/84 °C | Respaldo completo, revisar VBIOS modificado, repetir |
| MSI-04 | MSI MECH OC, 602-V381-42 | Intentos MSI-04 y MSI-04-B: 100/107 °C hotspot; identificación física inicial dudosa | Verificar identidad, no cargar antes de mantenimiento |
| PC-01 (informe MSI-05) | PowerColor RX 5700 XT, subsistema 148c:2398 | Dos fases PASS, 73/86/82 °C | Mantenimiento y validación; confirmar variante exacta |
| PC-02-RED-DEVIL | PowerColor RX 5700 XT Red Devil, 148c:2398 | Dos fases PASS, 64/95/86 °C | Hotspot alto, mantenimiento y nueva prueba |
| EVGA-RTX-3070 | EVGA GA104 10de:2484, 3842:3751 | 8 fases PASS en dos informes, núcleo hasta 71 °C, hotspot/VRAM sin lectura | Windows: diagnosticar tirones en escritorio; confirmar temperaturas |

Temperaturas en orden edge/hotspot/VRAM. No son certificados de salud. Los MSI comparten 1002:731f, subsistema 1462:3810; no basta para identificar revisión. Las etiquetas de informes son las originales y no se renombraron. El primer MSI-04 tiene hash ROM distinto de MSI-04-B, y MSI-02 coincide con MSI-04-B; no concluir que sean la misma tarjeta sin identificar físicamente. MSI-02 y MSI-03 tienen etiquetas de fabricación muy próximas; MSI-01 es SKU distinto. No publicar seriales completos.
