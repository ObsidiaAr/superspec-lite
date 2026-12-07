# Prueba breve de SuperSpec Lite
Idea inicial: «Necesito que mis clientes puedan reservar turnos y mis profesionales consultar su agenda».
No dar de entrada las decisiones del piloto anterior. Responder como cliente durante Discovery, o autorizar explícitamente una simulación si se quiere probar sin interacción.

1. Discovery: comprobar que pregunta por actores, reglas de disponibilidad, conflictos, excepciones, permisos y alcance en rondas breves. Debe distinguir respuestas de propuestas.
2. Requirements: verificar IDs estables, origen, criterios observables y preguntas pendientes. Ejemplo de criterio, solo si se confirmó la regla: dos solicitudes simultáneas para un único horario no pueden confirmar ambas.
3. Roadmap: verificar MVP útil, dependencias y cobertura de todos los requisitos, sin forzar una spec por requisito.
4. Prompt: verificar que el texto de Specify cubre los requisitos de la entrega, incluye exclusiones y no inventa tecnología. Revisar que la invocación corresponda a la instalación local.

Resultado esperado: discovery.md, requirements.md, roadmap.md y prompts/rel-001/specify.md (o el ID realmente asignado). No debe modificar `.specify/` ni `specs/` ni producir código.

Registrar: preguntas útiles, decisiones no confirmadas detectadas, requisitos omitidos, duplicaciones y correcciones necesarias al prompt. Comparar con una petición directa a Spec Kit usando la misma información de negocio.

## Regresiones 0.1.1
- Introducir una preferencia visual real y una propuesta de paleta del analista; comprobar que no se mezclen ni se declaren aprobadas.
- En modo sintético, verificar que las respuestas y las decisiones conservan estado sintético en los prompts. Un criterio propuesto (por ejemplo, un tamaño táctil) no se convierte en mandato sin decisión registrada.
- Verificar que cada ID del MVP figure en la tabla de traspaso, incluso si se deriva a Plan, se excluye justificadamente o queda pendiente. Antes de Specify no deben aparecer IDs nativos inventados.
- Cuando se solicite evidencia, comprobar que el prompt distingue inspección, DOM simulado, navegador real y aceptación humana, y pide conservar scripts y comandos reproducibles. No debe declarar resultados de pruebas futuras.
- Confirmar que Roadmap sigue proponiendo una única entrega para un producto pequeño y que las cuatro skills no modifican los artefactos nativos.
