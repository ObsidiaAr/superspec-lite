# SuperSpec Lite 0.2.0

CLI instalable para preparar proyectos con Spec Kit y cuatro skills de ingeniería de producto. Las skills son las mismas de 0.1.1, sin cambios. No hay harness, gates ni dependencias de ejecución Python.

## Instalación

Requisitos: Python 3.10+, uv, Spec Kit (`specify`) y Codex (`codex`) en PATH. Si falta el directorio de herramientas de uv en PATH, ejecuta `uv tool update-shell` y abre otra terminal.

Instala una vez usando el wheel descargado:

```powershell
uv tool install --force .\superspec_lite-0.2.0-py3-none-any.whl
superspec --version
```

O descomprime el ZIP de código fuente y ejecuta `uv tool install .` desde su raíz (requiere que uv pueda obtener las dependencias de construcción).

## Nuevo proyecto

Desde la carpeta donde quieres crear el proyecto:

```powershell
superspec init MiProyecto --open
```

Sin `--open`, crea el proyecto pero no abre Codex. Usa el Spec Kit instalado, con `--integration codex` y `--script ps` en Windows (`sh` en otros sistemas). No instala ni actualiza Spec Kit. Si la versión instalada no soporta esos parámetros, actualízala o inicializa manualmente y usa `superspec add`.

En un proyecto ya existente: `superspec add .` instala solo las cuatro skills, sin sobrescribir skills existentes. No modifica los documentos del proyecto. La CLI no cambia los permisos ni las políticas de aprobación de Codex. No borra carpetas parciales de Spec Kit ante fallos.

En Codex, invoca en orden:

1. `$superspec-discovery Entrevistame sobre mi idea.`
2. `$superspec-requirements Genera los requisitos.`
3. `$superspec-roadmap Define el MVP y las entregas.`
4. `$superspec-prompt Genera los prompts para Spec Kit.`

## Distribución desde GitHub

El ZIP fuente contiene pyproject.toml y todo el código necesario para un repositorio. Una vez publicado por su propietario, se podrá instalar con `uv tool install git+https://github.com/PROPIETARIO/REPOSITORIO.git`. No hay un repositorio publicado por este paquete.
