---
name: superspec
description: Inicia, continúa o recupera proyectos SuperSpec con Spec Kit, desde Discovery hasta validar una feature.
---
# SuperSpec

Lee [workflow.md](references/workflow.md). Recupera solicitud, feature y evidencia antes de decidir la siguiente acción. Usa `superspec start --feature <ID>` para inspeccionar Git y recuperar una feature.

Reutiliza Discovery, Requirements, Roadmap y Prompt. Ejecuta las etapas nativas mediante las skills de Spec Kit instaladas y verifica primero sus instrucciones locales. Vincula IDs de negocio y técnicos sin duplicar los artefactos.

Para productos con interfaz, aplica [el protocolo visual](references/visual.md). Ejecuta pre-implement antes de modificar aplicación y al retomar cambios. Ejecuta post-implement sobre el commit candidato con sus pruebas. Verifica además el control de integración antes de preparar un PR autorizado.
