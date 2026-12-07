---
name: superspec-discovery
description: "Entrevista adaptativa para descubrir problemas, objetivos, actores, procesos y reglas del negocio antes de Spec Kit."
---
# superspec-discovery

## Reglas comunes
- Trabaja en español salvo pedido contrario. Usa la raíz del proyecto como referencia.
- Conserva IDs existentes y decisiones confirmadas; no sobrescribas información válida. Lee los documentos existentes antes de editar. Marca propuestas, supuestos, decisiones pendientes y hechos confirmados de forma diferenciada.
- Nunca inventes respuestas del cliente, aprobaciones ni evidencia. En modo sintético explícitamente autorizado, registra las decisiones como sintéticas.
- No modifiques `.specify/`, `specs/`, comandos nativos, código ni pruebas. No ejecutes automáticamente otra skill ni bloquees el trabajo por un gate. Si falta información, registra el límite y entrega lo que pueda utilizarse.
- Usa la plantilla en `references/template.md` junto a esta skill como guía, no como formulario rígido. Guarda los resultados en Markdown UTF-8. Resume cambios y asuntos pendientes al terminar.

- Distingue procedencia de estado: `encargo explícito`, `respuesta real`, `respuesta sintética`, `propuesta del analista`, `supuesto` o `derivación` (con IDs de origen). Estado: confirmado real, aceptado sintético, propuesto o pendiente. Un supuesto o propuesta no se vuelve confirmado por aparecer en otro documento; separa en filas o criterios distintos las afirmaciones de origen mixto. En modo sintético autorizado puedes decidir sin preguntas al operador, pero registra el razonamiento y el estado sintético; no atribuyas decisiones al cliente real.

## Procedimiento
1. Lee `docs/product/discovery.md` si existe y cualquier insumo indicado por el usuario. Identifica qué se sabe y qué falta.
2. Comienza por problema, resultado esperado y actores. Pregunta en rondas breves (1–3 preguntas relacionadas), priorizando incertidumbres de alto impacto. No repitas respuestas conocidas.
3. Explora proceso actual y deseado, excepciones, reglas, datos, permisos, volumen, integraciones, restricciones y exclusiones según relevancia. Pregunta por ejemplos concretos y cómo se mide el éxito. No prescribas tecnología sin motivo.
4. Explora UX/UI proporcionalmente al producto: dispositivos, entorno físico, conectividad, frecuencia, tareas principales, barreras de accesibilidad, preferencias visuales y referencias concretas (URL, captura o diseño aportado). Pregunta por qué gusta o no una referencia y qué debe conservarse. Distingue necesidad de uso, preferencia estética, restricción y propuesta; no inventes referencias ni impongas paletas, frameworks o proveedores. En modo sintético registra preferencias como simuladas. Asigna `UX-001` y sucesivos a los hallazgos UX relevantes, con origen, estado y vínculo a NEED/DEC/Q. Si no hay preferencias, registra «no definidas»; no bloquees el análisis.
5. Contrasta contradicciones con el cliente, propone opciones y explica sus consecuencias; no conviertas una propuesta en decisión. Si la sesión es autónoma y sintética, documenta los supuestos y su origen.
6. Actualiza `docs/product/discovery.md` después de cada ronda; asigna IDs `NEED-001` a necesidades y `DEC-001` a decisiones, sin renumerar. Registra preguntas `Q-001` con estado y resolución. Resume lo entendido y recomienda `$superspec-requirements` cuando haya material suficiente.
