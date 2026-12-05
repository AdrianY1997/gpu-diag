# Evidencia técnica

- results.csv: todos los ZIP de diagnóstico con summary.json recuperados, estados, fases PASS, tiempo de fase, picos de telemetría, máximo MCLK y potencia, iteraciones (último contador por fase sumado) y hash legacy VBIOS.
- Cada JSON conserva datos estructurados originales con nota libre eliminada; identifica PCI y resultado, no los seriales de tarjetas.
- manifest.csv: SHA256 y tamaño de los archivos originales recuperados (ZIP, ROM, logs, kits y parche). Conserva trazabilidad sin publicar originales que puedan incluir IP, serial, UUID o firmware. Los hashes permiten reencontrarlos en los respaldos.
- double-vram.md: resultado especial MSI-01 VRAM doble (no usa summary.json).
- Telemetría completa, logs kernel y ROM originales se preservan fuera del repositorio público; se incluyen resúmenes y, cuando procede, muestras de telemetría. Los valores se extraen de los datos y no se extrapolan a fases no ejecutadas.
- Los resultados de temperaturas son máximos de muestras, no garantías de máximos físicos. UTC en los CSV.
