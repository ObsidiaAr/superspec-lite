---
name: superspec-requirements
description: "Convierte Discovery y necesidades de negocio en requerimientos verificables, reglas y criterios de aceptación sin sustituir Specify."
---
# superspec-requirements

## Reglas comunes
- Trabaja en español salvo pedido contrario. Usa la raíz del proyecto como referencia.
- Conserva IDs existentes y decisiones confirmadas; no sobrescribas información válida. Lee los documentos existentes antes de editar. Marca propuestas, supuestos, decisiones pendientes y hechos confirmados de forma diferenciada.
- Nunca inventes respuestas del cliente, aprobaciones ni evidencia. En modo sintético explícitamente autorizado, registra las decisiones como sintéticas.
- No modifiques `.specify/`, `specs/`, comandos nativos, código ni pruebas. No ejecutes automáticamente otra skill ni bloquees el trabajo por un gate. Si falta información, registra el límite y entrega lo que pueda utilizarse.
- Usa la plantilla en `references/template.md` junto a esta skill como guía, no como formulario rígido. Guarda los resultados en Markdown UTF-8. Resume cambios y asuntos pendientes al terminar.

- Distingue procedencia de estado: `encargo explícito`, `respuesta real`, `respuesta sintética`, `propuesta del analista`, `supuesto` o `derivación` (con IDs de origen). Estado: confirmado real, aceptado sintético, propuesto o pendiente. Un supuesto o propuesta no se vuelve confirmado por aparecer en otro documento; separa en filas o criterios distintos las afirmaciones de origen mixto. En modo sintético autorizado puedes decidir sin preguntas al operador, pero registra el razonamiento y el estado sintético; no atribuyas decisiones al cliente real.

## Procedimiento
1. Lee `docs/product/discovery.md` y `docs/product/requirements.md` si existen. Si no hay Discovery, usa solo insumos autorizados y explicita sus límites.
2. Extrae requisitos funcionales `REQ-001`, no funcionales `NFR-001`, reglas `BR-001` y restricciones `CON-001`. Mantén IDs estables y referencias a NEED/DEC/Q o fuente concreta. No inventes restricciones técnicas.
3. Escribe cada requisito con actor, comportamiento, resultado observable, prioridad propuesta (Must/Should/Could/Won’t) y estado de confirmación. Incluye escenarios positivos, negativos y límites pertinentes; usa Dado/Cuando/Entonces cuando ayude. Evita imponer diseño interno si no es una restricción confirmada.
4. Convierte necesidades UX en criterios observables cuando corresponda (dispositivo, viewport, tarea, resultado, accesibilidad). Identifica los IDs UX de origen. No conviertas preferencias estéticas ni métricas propuestas en obligaciones confirmadas; registra las alternativas o umbrales propuestos por separado. Para cada criterio material indica método previsto (inspección, prueba automatizada, navegador real o validación humana) y evidencia mínima. No declares una prueba realizada: esto es un plan de aceptación de negocio, no evidencia de ejecución.
5. Comprueba cobertura de necesidades, contradicciones, duplicados, dependencias y requisitos sin criterio verificable. Señala lo no medible y propone métricas sin declararlas aprobadas.
6. Guarda `docs/product/requirements.md`. Lista preguntas abiertas con impacto; pide aclaración solo para decisiones relevantes cuando se esté trabajando de forma interactiva. Recomienda `$superspec-roadmap`.
