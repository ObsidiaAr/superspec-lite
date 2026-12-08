# SuperSpec Lite 0.3.0

## Diagnóstico y alcance

La revisión partió del tag `v0.2.0`, commit `9b8b4fc`, con `main` alineada con `origin/main` y sin cambios pendientes. Esa versión contenía una CLI de instalación, cuatro skills con plantillas, una guía de prueba manual y dos pruebas unitarias. Discovery ya distinguía hallazgos UX, preferencias y propuestas. Requirements y Prompt ya conservaban IDs y procedencia. El repositorio carecía de núcleo de ejecución, extensión propia, contrato visual, gates y recuperación automatizada.

El piloto local Mostrario aportó el inventario de pantallas, referencias Stitch, prototipo, DESIGN.md y una revisión aprobada acotada a REL-001. Su informe separaba pruebas locales de escenarios pendientes de aceptación y registraba un bloqueo del recorrido Android tras el acceso. Esto fundamenta el control de evidencias por pantalla y estado, además del bloqueo de entrega con validaciones pendientes.

El Test Harness mencionado no estuvo disponible en la revisión del repositorio ni en los pilotos locales inspeccionados. Las incidencias de Clarify, autorizaciones, reintentos y recuperación descritas en el encargo se trataron como requisitos de regresión. Las pruebas del producto se mantienen en `tests/` y el ejercicio manual en `examples/quick-test.md`, fuera de los proyectos instalados.

| Área | Cambio en 0.3.0 |
|---|---|
| Operación | Entrada `superspec start` y skill `$superspec` para instalar, iniciar y retomar. Consolida evidencia sin reemplazar las etapas de Spec Kit. |
| UX/UI | Discovery especializado sobre hallazgos existentes, brief corto, alternativas antes de fijar el sistema, adaptadores independientes y contrato DESIGN.md. |
| Clarify | Preguntas con decisión, referencia de autorización y referencias verificables en los artefactos actualizados. |
| Recuperación | Turno, intento de etapa y vigencia diferenciados. Hashes y dependencia de intentos para invalidación selectiva. |
| Validación visual | Registro por pantalla, estado y viewport. Capturas reales y comparación pertenecen al proyecto que se valida. El CLI comprueba cobertura y hashes. |
| Git | Rama por feature, adopción nativa, detección de ramas protegidas o ajenas, preservación del árbol local, dependencias y trazabilidad de commits. |

## Política Git

La nueva base metodológica exige un manifiesto por feature y declara la rama de integración en `.superspec/project.json`. Pre-implement comprueba la elegibilidad, la rama y la trazabilidad antes de Implement. Si Specify creó una rama, SuperSpec comprueba el vínculo con su spec; cuando hace falta, activa o crea su rama desde la base autorizada. Una rama principal queda excluida como rama de implementación, incluidos nombres adicionales configurados en el proyecto. Un cambio de rama se realiza solo con árbol limpio y con protección contra colisiones de archivos ignorados. Una recuperación en la rama correcta preserva trabajo pendiente.

Cada commit de implementación registra `Feature` y `Tasks`, ligados a requisitos del manifiesto. Las dependencias deben estar presentes en la base y en la rama de la feature. Post-implement exige un candidato limpio, tareas trazables y evidencia vigente de pruebas y comparaciones aplicables. El control de integración añade la comprobación de autorización para la base, el commit y el digest del informe.

Los controles se aplican en el flujo SuperSpec. El uso directo de Git o de las skills nativas fuera de ese flujo queda bajo la política del repositorio anfitrión. Los informes de pruebas, aprobaciones y comparaciones hacen referencia a evidencias que el equipo debe generar y revisar. La comprobación local no autentica personas ni sustituye la protección de ramas del servidor.

## Repositorios y archivos

- SuperSpec se desarrolló en `release/superspec-v0.3.0`. El commit de implementación inicial es `5a2add8`. Consultá `git log --oneline v0.2.0..release/superspec-v0.3.0` para la lista completa, incluido el commit que contiene este informe.
- Código y empaquetado en `pyproject.toml`, `src/superspec_lite/__init__.py`, `cli.py` y `workflow.py`. Skills y contratos nuevos en `src/superspec_lite/skills/superspec/`.
- Instalación, historial y regresiones en `README.md`, `CHANGELOG.md`, `.gitignore` y `tests/test_workflow.py`.
- TallerFlow se inicializó como repositorio hermano en `C:\Users\mauro\Proyectos\TallerFlow`, con Spec Kit 1.4.5 y su extensión Git 1.0.9. Commits locales `b4d9427` y `c8abe12` en `main`. Incluye instrucciones, política y scaffold de Spec Kit. Discovery y las features quedan por definir.

## Instalación y arranque

Desde el repositorio de SuperSpec, instalá la versión con `uv tool install --force .` o con el wheel generado en `dist/`. La instalación empaqueta las skills y sus referencias. En el piloto preparado, usá:

```powershell
Set-Location 'C:\Users\mauro\Proyectos\TallerFlow'
superspec start --open
```

También podés ejecutar `superspec start` y abrir esa carpeta desde Codex Desktop. Invocá `$superspec Iniciá el Discovery de TallerFlow.` La configuración de Stitch Web y MCP está en el [README](../README.md). El flujo visual permite importar manualmente referencias si falla la herramienta.

## Verificación y límites

- `python -m unittest discover -s tests -v` con `PYTHONPATH=src`: 17 pruebas aprobadas en Windows con Git 2.46.0 y Python 3.14. Incluye creación y reutilización de ramas, protección de ramas principales, detección de ramas ajenas, recuperación desde la base, conservación de cambios locales e ignorados, dependencias, trazabilidad, Clarify, reintentos y bloqueos de entrega e integración.
- El validador de frontmatter de Agent Skills aprobó `superspec`.
- La prueba de integración en un repositorio descartable creó el proyecto con `superspec start`, ejecutó el script PowerShell de la extensión Git de Spec Kit y comprobó que pre-implement reutilizó `001-smoke`. El reintento usó configuración Git aislada tras un error del script con la configuración del sandbox.
- Wheel `dist/superspec_lite-0.3.0-py3-none-any.whl` generado y verificado en una instalación temporal. Se comprobó la versión, el contenido empaquetado, la exclusión de tests y el parseo compatible con Python 3.10. SHA-256 `e0a413920679b7ab7a0607b5cbe7e3bf5636199c27b70935cabf76d21d14c729`.

Codex CLI no estuvo en PATH. Stitch Web y Stitch MCP se documentaron sin iniciar una sesión autenticada ni generar diseños. Las pruebas visuales automatizadas validan el contrato de evidencias con fixtures. Las comparaciones de una aplicación real quedan para las features de TallerFlow.

Fuentes oficiales consultadas. [AGENTS.md](https://developers.openai.com/codex/guides/agents-md) · [Skills](https://developers.openai.com/codex/skills) · [MCP](https://developers.openai.com/codex/mcp) · [Spec Kit Git](https://github.com/github/spec-kit/tree/main/extensions/git) · [Stitch para Codex](https://github.com/google-labs-code/stitch-skills#readme) · [DESIGN.md](https://github.com/google-labs-code/design.md/blob/main/docs/spec.md)
