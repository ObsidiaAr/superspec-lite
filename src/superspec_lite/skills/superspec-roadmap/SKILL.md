---
name: superspec-roadmap
description: "Organiza requerimientos en entregas de valor, MVP, dependencias y prioridades de negocio sin imponer una feature técnica por requisito."
---
# superspec-roadmap

## Reglas comunes
- Trabaja en español salvo pedido contrario. Usa la raíz del proyecto como referencia.
- Conserva IDs existentes y decisiones confirmadas; no sobrescribas información válida. Lee los documentos existentes antes de editar. Marca propuestas, supuestos, decisiones pendientes y hechos confirmados de forma diferenciada.
- Nunca inventes respuestas del cliente, aprobaciones ni evidencia. En modo sintético explícitamente autorizado, registra las decisiones como sintéticas.
- No modifiques `.specify/`, `specs/`, comandos nativos, código ni pruebas. No ejecutes automáticamente otra skill ni bloquees el trabajo por un gate. Si falta información, registra el límite y entrega lo que pueda utilizarse.
- Usa la plantilla en `references/template.md` junto a esta skill como guía, no como formulario rígido. Guarda los resultados en Markdown UTF-8. Resume cambios y asuntos pendientes al terminar.

## Procedimiento
1. Lee Discovery y Requirements; recupera roadmap existente si lo hay.
2. Agrupa requisitos en capacidades orientadas a resultados del usuario. Define MVP mínimo útil, entregas posteriores y exclusiones. Evita dividir por capas técnicas o forzar un ciclo Spec Kit por capacidad.
3. Explica prioridad por valor, riesgo y dependencia; marca estimaciones como propuestas. No inventes fechas, presupuestos ni aprobación. Identifica dependencias y posibles cortes verticales.
4. Asigna IDs `REL-001` a entregas y relaciona cada requisito con una entrega o una exclusión justificada. Define objetivo y criterios de éxito por entrega. Verifica cobertura y dependencias circulares.
5. Guarda `docs/product/roadmap.md`. Recomienda una unidad inicial de Specify, indicando si una sola spec con historias basta o si varias specs se justifican. La decisión técnica queda a Spec Kit. Sugiere `$superspec-prompt`.
