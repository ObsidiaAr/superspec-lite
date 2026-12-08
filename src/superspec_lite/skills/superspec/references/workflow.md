# Protocolo

1. Identifica la solicitud, la feature activa y la última evidencia utilizable. En un proyecto nuevo registra Discovery con las skills originales. Usa las etapas aplicables de Spec Kit y conserva sus artefactos.
2. En Clarify registra cada pregunta abierta con ID, impacto y destinos. Presenta recomendaciones como propuestas. Cierra cada pregunta tras una respuesta autorizada y comprueba su aplicación leyendo los destinos. Las decisiones sintéticas solo tienen validez en proyectos explícitamente sintéticos.
3. Antes de un Specify nuevo, verifica que la base autorizada esté activa y limpia, y que la feature aún no tenga rama registrada. Si Specify creó una rama, commitea la spec nativa y vincúlala antes de Implement. Para una spec manual, reserva primero con `superspec start --feature FEAT-001 --branch-slug acceso` desde un árbol limpio. Si la base ya contiene los artefactos de planificación, pre-implement puede crear la rama desde ella. La base y la rama de trabajo deben contener el tip local de cada dependencia. Conserva las ramas mientras estén referenciadas. Nunca hagas stash, reset ni switches forzados. Si la rama activa ya corresponde, conserva sus cambios.
4. Al recuperar, compara el último commit registrado con el real, lista cambios pendientes y verifica tareas restantes. Retoma implementación con pre-implement en la misma rama. Corrige la causa de etapas fallidas antes de reintentar. Si cambian insumos, reevalúa únicamente las etapas afectadas y sus consumidoras. Conserva cada intento y descarta para reutilización sus salidas fallidas u obsoletas.
5. Ejecuta pruebas funcionales, técnicas y visuales aplicables sobre el commit candidato. Un fallo o prueba ausente mantiene pendiente la entrega. `--gate integration` revalida post-implement y la autorización para base, commit e informe. Un PR requiere autorización propia y remoto compatible. El control local no integra ni publica.

## Estado y vigencia

Mantén `.superspec/evidence/<ID>/status.json`. Antes y después de cada intento registra estados independientes y el próximo paso. Guarda rutas relativas de entrada y salida con hashes SHA-256. Cada consumidor declara los IDs de intento que utilizó. Una etapa completada puede tener evidencia obsoleta. Finalizar un turno solo cambia el estado del turno. Para implementación, `--report` revalida el resultado final.

El JSON registra `turn` (active, interrupted o finished), `last_recorded_commit` y un array cronológico `attempts`. Cada intento incluye `stage`, `id`, `state` (pending, running, failed, blocked o completed), `inputs` y `outputs` como mapas ruta → SHA-256, `depends_on` como mapa etapa → ID de intento y `next` con el próximo paso. Usa IDs de etapa `discovery`, `requirements`, `roadmap`, `specify`, `clarify`, `plan`, `tasks` y `design` para los controles de planificación. Registra únicamente etapas aplicables y usa un ID nuevo por reintento con dependencias sin ciclos.

## Manifiesto `.superspec/features/FEAT-001.json`

```json
{
  "branch": "feature/FEAT-001-acceso",
  "dependencies": {},
  "inputs": ["docs/product/requirements.md"],
  "questions": {},
  "tasks": {"T001": ["REQ-001"]},
  "screens": [],
  "visual_not_applicable": "Proceso de backend sin interfaz de usuario."
}
```

- `inputs` enumera los artefactos aplicables de Specify, Clarify, Plan y Tasks. Cada dependencia mapea otro ID SuperSpec a la referencia de su autorización o justificación.
- Para una rama nativa registra el nombre completo y `"speckit_spec": "specs/001-acceso/spec.md"` con su ruta real.
- Cada pregunta abierta conserva su ID en `questions`. Al resolverla, registra `question`, `decision`, `authority` (real o synthetic), `authorization` (referencia) y `applied_in` (archivos en inputs que contienen su ID).
- Para UI registra `design_approval` (ruta de revisión aprobada) y una entrada en `screens` con `screen`, `state`, `viewport`, `requirements`, `reference` y `prototype` por combinación.

## Informe post-implement

Guarda evidencia local en `.superspec/evidence/`, excluida de Git. Usa `head` para el commit candidato e `inputs` para el mapa devuelto por pre-implement. En `checks` registra `functional` y `technical`, cada uno con `result`, `command` y `log`. En `visual` registra `screen`, `state`, `viewport`, `reference`, `capture`, `capture_command`, `comparison` y `result`. Usa rutas relativas. Los resultados que habilitan entrega son `passed`. En `artifacts` registra el SHA-256 exacto de logs, capturas y referencias. Guarda entorno, fallos y reintentos. La revisión y ejecución pertenecen al agente y al equipo.

El control de integración muestra el digest que debe cubrir la aprobación. Registra `integration` con `authority: "real"`, `authorization` (referencia), `head`, `base` y `digest` aprobado. Obtener el digest no concede la autorización.
