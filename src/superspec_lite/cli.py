import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from . import __version__
from .workflow import Feature, create_feature_branch, git, read

SKILLS = Path(__file__).parent / "skills"
NAMES = ("superspec-discovery", "superspec-requirements", "superspec-roadmap", "superspec-prompt")
ENTRY = "superspec"

def install_skills(project, names=NAMES, preserve=False):
    target = project / ".agents" / "skills"
    names = [name for name in names if not preserve or not (target / name / "SKILL.md").is_file()]
    for name in names:
        if (target / name).exists():
            raise RuntimeError(f"La skill ya existe: {target / name}. No se sobrescribe.")
        if not (SKILLS / name / "SKILL.md").is_file():
            raise RuntimeError(f"Paquete incompleto: {name}")
    target.mkdir(parents=True, exist_ok=True)
    created = []
    try:
        for name in names:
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


def create_project(name, launch=False, native=False):
    if not name or name in (".", "..") or name.startswith("-") or any(
        c in name for c in '/\\:<>|?*"'
    ) or name.endswith((".", " ")):
        raise RuntimeError("Usá un nombre de carpeta simple y válido.")
    project = Path.cwd() / name
    if project.exists():
        raise RuntimeError(f"El proyecto ya existe: {project}")
    if launch and not shutil.which("codex"):
        raise RuntimeError("No se encuentra codex en PATH.")
    script = "ps" if sys.platform == "win32" else "sh"
    args = ["specify", "init", name, "--integration", "codex", "--script", script]
    if native:
        args.extend(["--non-interactive", "--ignore-agent-tools",
                     "--integration-options=--skills", "--extension", "git"])
    run_command(args, Path.cwd())
    if not project.is_dir():
        raise RuntimeError("Spec Kit no creó la carpeta esperada.")
    return project


def install_workflow(project, base):
    instructions = (SKILLS / ENTRY / "references" / "AGENTS.md").read_text(encoding="utf-8")
    marker = "<!-- superspec-workflow -->"
    top = Path(git(project, "rev-parse", "--show-toplevel")).resolve()
    if top != project.resolve():
        raise RuntimeError("El proyecto necesita su propio repositorio Git.")
    config = project / ".superspec/project.json"
    if not config.exists() and not base:
        raise RuntimeError("Indicá la base de integración autorizada mediante --base.")
    if config.exists() and base and read(config)["integration_base"] != base:
        raise RuntimeError("La base difiere de la política existente. Revisá .superspec/project.json.")
    if base and git(project, "rev-parse", "--verify", "--quiet", f"refs/heads/{base}",
                    optional=True) is None and git(
                        project, "symbolic-ref", "--quiet", "--short", "HEAD", optional=True
                    ) != base:
        raise RuntimeError("La rama base indicada debe existir localmente.")
    install_skills(project, (*NAMES, ENTRY), preserve=True)
    agents = project / "AGENTS.md"
    previous = agents.read_text(encoding="utf-8") if agents.exists() else ""
    if marker not in previous:
        agents.write_text(f"{previous.rstrip()}\n\n{marker}\n{instructions}".lstrip(), encoding="utf-8")
    config.parent.mkdir(exist_ok=True)
    if not config.exists():
        config.write_text(json.dumps({"integration_base": base, "protected_branches": [],
                                      "synthetic": False}, indent=2) + "\n", encoding="utf-8")
    ignore = project / ".gitignore"
    previous = ignore.read_text(encoding="utf-8") if ignore.exists() else ""
    pattern = "/.superspec/evidence/"
    if pattern not in previous.splitlines():
        with ignore.open("a", encoding="utf-8") as stream:
            if previous and not previous.endswith("\n"):
                stream.write("\n")
            stream.write(pattern + "\n")

def main(argv=None):
    parser = argparse.ArgumentParser(prog="superspec", description="SuperSpec Lite: ingeniería de producto para Spec Kit")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="Crear un proyecto Spec Kit con las cuatro skills")
    init.add_argument("name", help="Nombre de una carpeta nueva en el directorio actual")
    init.add_argument("--open", action="store_true", help="Abrir Codex al finalizar")
    add = sub.add_parser("add", help="Instalar las skills en un proyecto existente")
    add.add_argument("path", nargs="?", default=".")
    start = sub.add_parser("start", help="Iniciar, continuar o recuperar con SuperSpec")
    start.add_argument("name", nargs="?")
    start.add_argument("--base")
    start.add_argument("--open", action="store_true")
    start.add_argument("--feature")
    start.add_argument("--branch-slug", help="Reservar una rama SuperSpec antes de Specify manual")
    start.add_argument("--gate", choices=("pre-implement", "post-implement", "integration"))
    start.add_argument("--report")
    args = parser.parse_args(argv)
    try:
        if args.command == "start":
            if (args.gate or args.branch_slug) and not args.feature:
                raise RuntimeError("Indicá --feature para ejecutar un control.")
            if args.gate in ("post-implement", "integration") and not args.report:
                raise RuntimeError("Indicá --report con la evidencia del commit.")
            if args.name and args.feature:
                raise RuntimeError("Para una feature existente, ejecutá start desde el proyecto.")
            project = create_project(args.name, args.open, native=True) if args.name else Path.cwd()
            if args.branch_slug:
                if args.gate:
                    raise RuntimeError("Reservá la rama antes de ejecutar el gate.")
                print(json.dumps(create_feature_branch(project, args.feature, args.branch_slug), indent=2))
            elif args.feature:
                feature = Feature(project, args.feature)
                if args.gate == "pre-implement":
                    result = {"branch": feature.branch, "inputs": feature.pre(prepare=True)}
                elif args.gate:
                    result = feature.post(args.report, integrate=args.gate == "integration")
                else:
                    result = feature.recover(args.report)
                print(json.dumps(result, indent=2, ensure_ascii=False))
            else:
                base = args.base
                if args.name:
                    if not (project / ".git").exists():
                        git(project, "init", "--initial-branch", base or "main")
                    base = base or git(project, "symbolic-ref", "--short", "HEAD")
                install_workflow(project, base)
                print(f"Proyecto: {project}\nEn Codex: $superspec")
            if args.open:
                run_command(["codex"], project)
            return 0
        if args.command == "init":
            project = create_project(args.name, args.open)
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
    except (RuntimeError, OSError, ValueError, TypeError, KeyError, AttributeError,
            subprocess.CalledProcessError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        if args.command == "init" or (args.command == "start" and args.name):
            print("Si Spec Kit creó una carpeta parcial, revisala antes de reintentar.", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
