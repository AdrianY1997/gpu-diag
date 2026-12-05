# GPU-Diag — recuperación de RX 5700 XT y diagnóstico universal

Proyecto de mantenimiento de tarjetas usadas en minería, con banco dedicado Pop!_OS, acceso SSH y diagnóstico AMD/NVIDIA. Actualizado: 2026-12-05 (Colombia, UTC−5).

## Retomar en otro chat

1. Abrir [ESTADO.md](ESTADO.md) y [AGENTS.md](AGENTS.md).
2. Leer [inventario](docs/inventario.md), [historial](docs/historial.md) y [guía operativa](docs/operacion.md).
3. Consultar [firmware](docs/vbios.md) y [resultados](evidence/results.csv) antes de recomendar nuevos cambios.
4. Actualizar el repositorio después de cada prueba, sin borrar el historial.

Mensaje para otro chat: «Continúa el proyecto https://github.com/AdrianY1997/gpu-diag. Lee primero AGENTS.md y ESTADO.md y sigue desde la próxima tarea pendiente; documenta los resultados nuevos en el repositorio».

## Índice

- [ESTADO.md](ESTADO.md): punto exacto de continuación y pendientes.
- [Inventario](docs/inventario.md): seis AMD del banco y RTX de uso personal por separado.
- [Historial de pruebas](docs/historial.md): resultados, errores, diagnóstico diferencial.
- [VBIOS](docs/vbios.md): identificación, respaldos y decisiones.
- [Operación](docs/operacion.md): SSD, SSH/Tailscale, tmux, SCP, PCIe/riser, pruebas y seguridad.
- [Mantenimiento térmico](docs/termico.md): pendientes, procedimiento y validación.
- [Evidencia](evidence/README.md): CSV, resúmenes JSON, catálogo SHA256 de originales.
- [Kit](kit/README.md): fuentes históricas v1, v2, v2.1 y parche LACT.

El repositorio es público: no contiene claves, IP privadas de la red, números de serie completos, volcados ROM ni logs brutos que puedan exponer información personal. Los originales permanecen en los respaldos del propietario. No confundir prueba de VRAM completada con certificación integral de una tarjeta.
