import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from . import __version__

SKILLS = Path(__file__).parent / "skills"
NAMES = ("superspec-discovery", "superspec-requirements", "superspec-roadmap", "superspec-prompt")

def install_skills(project):
    target = project / ".agents" / "skills"
    for name in NAMES:
        if (target / name).exists():
            raise RuntimeError(f"La skill ya existe: {target / name}. No se sobrescribe.")
        if not (SKILLS / name / "SKILL.md").is_file():
            raise RuntimeError(f"Paquete incompleto: {name}")
    target.mkdir(parents=True, exist_ok=True)
    created = []
    try:
        for name in NAMES:
            dest = target / name
            created.append(dest)
            shutil.copytree(SKILLS / name, dest)
    except Exception:
        for dest in created:
            if dest.exists(): shutil.rmtree(dest)
        raise

def run_command(args, cwd):
    executable = shutil.which(args[0])
    if not executable:
        raise RuntimeError(f"No se encuentra {args[0]} en PATH. Instalalo primero.")
    subprocess.run([executable, *args[1:]], cwd=cwd, check=True)

def main(argv=None):
    parser = argparse.ArgumentParser(prog="superspec", description="SuperSpec Lite: ingeniería de producto para Spec Kit")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="Crear un proyecto Spec Kit con las cuatro skills")
    init.add_argument("name", help="Nombre de una carpeta nueva en el directorio actual")
    init.add_argument("--open", action="store_true", help="Abrir Codex al finalizar")
    add = sub.add_parser("add", help="Instalar las skills en un proyecto existente")
    add.add_argument("path", nargs="?", default=".")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            name = args.name
            if not name or name in (".", "..") or any(c in name for c in '/\\:<>|?*"') or name.endswith((".", " ")):
                raise RuntimeError("Usá un nombre de carpeta simple y válido.")
            project = Path.cwd() / name
            if project.exists(): raise RuntimeError(f"El proyecto ya existe: {project}")
            if args.open and not shutil.which("codex"):
                raise RuntimeError("No se encuentra codex en PATH.")
            script = "ps" if sys.platform == "win32" else "sh"
            run_command(["specify", "init", name, "--integration", "codex", "--script", script], Path.cwd())
            if not project.is_dir(): raise RuntimeError("Spec Kit no creó la carpeta esperada.")
        else:
            project = Path(args.path).resolve()
            if not project.is_dir(): raise RuntimeError(f"No existe el directorio: {project}")
        install_skills(project)
        print(f"SuperSpec Lite instalado en: {project}", flush=True)
        print("En Codex: $superspec-discovery Entrevistame sobre mi idea.", flush=True)
        if args.command == "init" and args.open:
            run_command(["codex"], project)
        else:
            print(f'cd "{project}"\ncodex')
        return 0
    except (RuntimeError, OSError, subprocess.CalledProcessError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        print("Si Spec Kit creó una carpeta parcial, revisala antes de reintentar; no se elimina automáticamente.", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
