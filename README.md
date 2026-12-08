# SuperSpec Lite 0.3.0

Flujo incremental para proyectos con Spec Kit. Conserva las skills Discovery, Requirements, Roadmap y Prompt de 0.2.0. Incorpora UX/UI, recuperación y controles Git basados en evidencia.

## Instalación

Requiere Python 3.10+, Git y `specify` en PATH. Para iniciar desde cero con la entrada nueva, usa un Spec Kit con integración Codex en modo skills y extensión Git instalada durante `init`. Se verificó con Spec Kit 1.4.5 en Windows. Para abrir Codex con `--open`, se requiere `codex` en PATH.

```powershell
# En la raíz del código fuente de SuperSpec 0.3.0
uv tool install --force .
superspec --version
```

También podés instalar con `python -m pip install .` en un entorno virtual o usar `uv tool install --force .\superspec_lite-0.3.0-py3-none-any.whl` si tenés el wheel.

## Uso

```powershell
# Desde la carpeta donde querés crear un nuevo proyecto
superspec start MiProyecto
cd MiProyecto
codex
```

En Codex, invocá `$superspec` con la idea inicial o la continuación solicitada. SuperSpec instala la entrada y las skills en `.agents/skills/` y añade un bloque a `AGENTS.md`. Revisá el scaffold y commiteá los archivos iniciales en la rama base antes de crear features. Para adoptar un repositorio existente, ejecutá `superspec start --base main` en su raíz, usando el nombre de la base autorizada. Los archivos de skills preexistentes se respetan. `superspec init` y `superspec add` conservan la instalación clásica de las cuatro skills, sin activar el flujo nuevo.

### Git y recuperación

El [protocolo](src/superspec_lite/skills/superspec/references/workflow.md) documenta el manifiesto, las preguntas, el registro de recuperación y el informe de pruebas. `.superspec/project.json` declara la base local y cualquier rama principal adicional.

```powershell
superspec start --feature FEAT-001
superspec start --feature FEAT-001 --gate pre-implement
superspec start --feature FEAT-001 --gate post-implement --report .superspec/evidence/FEAT-001/result.json
superspec start --feature FEAT-001 --gate integration --report .superspec/evidence/FEAT-001/result.json
```

Pre-implement activa o crea la rama desde la base autorizada. Reutiliza ramas de Specify ligadas a una spec nativa. Si hay cambios pendientes en otra rama, se detiene. Los cambios pendientes de la rama correcta se conservan. Para trabajo manual podés reservar la rama con `superspec start --feature FEAT-001 --branch-slug acceso`. La validación comprueba ramas, dependencias, trazabilidad y vigencia de evidencias. Los comandos Git directos quedan bajo control del proyecto. En equipos con remoto, complementá la política con ramas protegidas y checks obligatorios.

### Diseño con Stitch

Para Stitch Web, abrí la aplicación con una cuenta autorizada y usá el brief creativo de SuperSpec. Exportá y guardá las referencias, variantes y DESIGN.md seleccionados. Para MCP, creá una clave de Stitch desde los ajustes de la aplicación y cargala en el entorno de la sesión como `STITCH_API_KEY`. Configurá el servidor en el archivo de usuario `~/.codex/config.toml` y verificá con `codex mcp list`. [Stitch Web](https://stitch.google.com/) · [Configuración oficial](https://github.com/google-labs-code/stitch-skills#readme)

```toml
[mcp_servers.stitch]
url = "https://stitch.googleapis.com/mcp"

[mcp_servers.stitch.env_http_headers]
X-Goog-Api-Key = "STITCH_API_KEY"
```

El [protocolo visual](src/superspec_lite/skills/superspec/references/visual.md) incluye importación manual y diseño externo. El agente captura y compara la aplicación real. El CLI valida cobertura, trazabilidad y vigencia del informe y sus archivos.

## Pruebas de SuperSpec

Las pruebas y el ejemplo exploratorio se ejecutan por separado del flujo productivo. El scaffold de proyectos solo instala las skills y la configuración de trabajo.

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

Referencias oficiales para la integración. [Spec Kit Git](https://github.com/github/spec-kit/tree/main/extensions/git) · [AGENTS.md](https://developers.openai.com/codex/guides/agents-md) · [Agent Skills](https://developers.openai.com/codex/skills) · [MCP en Codex](https://developers.openai.com/codex/mcp) · [Formato DESIGN.md](https://github.com/google-labs-code/design.md/blob/main/docs/spec.md)
