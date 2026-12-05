# Fuentes históricas del kit

- v1: primera versión RX 5700 XT.
- v2: universal AMD/NVIDIA.
- v2.1: universal, SSH opcional solo para Live.
- patches/actualizar_gpu_diag_sensores.py: parche de monitor LACT que incrementa la versión a 2.1.1 y adjunta el log al ZIP. Genera respaldo local antes de editar. No modifica límites térmicos.
- La instalación persistente SSD tiene adaptaciones locales (wrapper gpu-diag, ubicación REPORTS y comprobación de mount); no se dispone de una copia exacta del archivo instalado, por lo que las fuentes del kit son históricas, no un reemplazo directo del SSD. Antes de actualizar, recuperar la versión instalada y comparar. No ejecutar automáticamente el preparador de USB: borra el disco seleccionado.

Para inspeccionar el parche: `python3 actualizar_gpu_diag_sensores.py --help`. Ejecutar pruebas unitarias del kit desde la carpeta v2.1 (Python estándar). La preparación USB/arranque real depende del hardware. No incluye binarios de terceros, claves ni ISO; consultar LEEME.
