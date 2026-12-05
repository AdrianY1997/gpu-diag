# Cómo continuar el proyecto GPU-Diag

- Leer ESTADO.md, docs/inventario.md, docs/historial.md y docs/vbios.md antes de proponer ajustes. Referirse a GPU por etiqueta física y validar PCI ID, modelo, revisión y memoria.
- Responder en español, directo, con comandos reproducibles; especificar si se ejecutan en Windows PowerShell o en el banco Linux por SSH.
- No repetir pruebas ya concluyentes sin motivo. Cambiar una sola variable a la vez y registrar frecuencia efectiva, voltaje, temperatura, potencia, ventilación, PCIe, versión, duración y resultado.
- Distinguir PASS de memtest, fallo, prueba inconclusa, abortada y error de kernel. No certificar toda la GPU por un PASS parcial.
- No flashear por coincidencia de nombre o PCI ID. Exigir respaldo doble idéntico, ROM de fábrica verificada para SKU/revisión y memoria, alimentación estable, y aprobación explícita. No ejecutar escrituras irreversibles en remoto sin autorización.
- No hacer carga en tarjetas con parada térmica hasta resolver el contacto térmico; mantener límites del kit, nunca desactivar protecciones. Supervisión física al faltar sensores. Apagar completamente antes de cambiar GPU o riser.
- No guardar credenciales, claves privadas/públicas reales, correos, IPs de red privada, UUID ni seriales completos. Repo público. No subir binarios VBIOS propietarios ni informes brutos sin sanitizar.
- En cada avance: agregar el informe, actualizar evidence/results.csv y manifest.csv si corresponde, docs/historial.md, docs/inventario.md y ESTADO.md. Conservar resultados anteriores. Aclarar los datos faltantes y los supuestos.
