# Discovery UX/UI y exploración

Extiende hallazgos UX de Discovery sin repetir la entrevista. Pregunta por vacíos sobre flujos prioritarios, dispositivos, condiciones de uso, accesibilidad, estados, lenguaje y preferencias. Conserva vínculos UX/NEED/REQ/DEC/Q y su procedencia.

Antes de fijar tokens, redacta un brief breve con objetivo, actores, contexto y dispositivo, recorrido principal, restricciones esenciales y sensaciones buscadas. Solicita alternativas con justificación. Envía solo datos necesarios y autorizados. Los IDs y enlaces de trazabilidad quedan en el brief local.

> Diseña dos direcciones visuales para [persona] que necesita [resultado] desde [dispositivo/contexto]. Muestra [pantallas y estado principal] y haz visible [prioridad de interacción]. Explica las diferencias de jerarquía y navegación. Propón el estilo visual.

Elige [Stitch Web](stitch-web.md), [Stitch MCP](stitch-mcp.md) o [diseño externo](external-design.md). Todos registran herramienta, entrada, alternativa, IDs de proyecto/pantalla si existen, exportación local, fecha, estado y decisión. Conserva originales, documenta bloqueos y permite importación manual.

Compara alternativas según flujos, accesibilidad y factibilidad. Registra la aprobación, su alcance, versión y responsables. Recién entonces consolida el `DESIGN.md` raíz con tokens YAML y pautas Markdown según [la especificación abierta](https://github.com/google-labs-code/design.md/blob/main/docs/spec.md). Parte de [la plantilla](DESIGN.md) o de una exportación. Usa el validador oficial de la versión de formato adoptada. Vincula pantalla, estado, viewport, requisitos, revisión, referencia y prototipo mediante el inventario visual y el manifiesto.

## Validación visual

Ejecuta la aplicación candidata en navegador o dispositivo real. Registra entorno, ruta, viewport, escala y datos de prueba. Captura cada estado aplicable, incluidos vacío, carga, error o permisos cuando correspondan. Compara con la referencia aprobada al mismo tamaño. Revisa composición, tipografía, color, espaciado, navegación, contenido y accesibilidad. Adjunta capturas y comparación, y registra desviaciones y aceptaciones verificables. Repite estados afectados y registra el resultado en post-implement. Prototipos, exportaciones de diseño y DOM simulado tienen su propio alcance de evidencia.
