"""Local feature lifecycle and evidence checks."""
import hashlib
import json
import re
import subprocess
from pathlib import Path


ID = re.compile(r"FEAT-[0-9]{3,}")
PROTECTED = {"main", "master", "trunk", "develop", "development", "integration", "production"}
PLANNING_STAGES = {"discovery", "requirements", "roadmap", "specify", "clarify", "plan", "tasks", "design"}


def git(root, *args, optional=False):
    result = subprocess.run(["git", *args], cwd=root, capture_output=True,
                            encoding="utf-8", errors="replace")
    if optional and result.returncode == 1:
        return None
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"Falló git {args[0]}")
    return result.stdout.strip()


def tip(root, branch):
    return git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}", optional=True)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def reject_duplicate_branch(root, feature, branch):
    refs = git(root, "for-each-ref", "--format=%(refname:short)", f"refs/heads/feature/{feature}-*")
    for existing in refs.splitlines():
        if existing != branch:
            raise RuntimeError(f"{feature} ya cuenta con una rama local: {existing}.")


def create_feature_branch(root, feature, slug):
    """Reserve the branch before writing feature-specific planning artifacts."""
    if not ID.fullmatch(feature) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise RuntimeError("Usá un ID FEAT-001 y un slug en minúsculas separado por guiones.")
    if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root.resolve():
        raise RuntimeError("Ejecutá SuperSpec desde la raíz Git del proyecto.")
    base = read(root / ".superspec/project.json")["integration_base"]
    base_head = tip(root, base)
    if not base_head:
        raise RuntimeError("La base autorizada necesita un commit inicial.")
    branch = f"feature/{feature}-{slug}"
    reject_duplicate_branch(root, feature, branch)
    key = f"superspec.{feature.lower()}.branch"
    bound = git(root, "config", "--local", "--get", key, optional=True)
    if bound and branch != bound:
        raise RuntimeError(f"{feature} ya está registrada en {bound}.")
    if (root / f".superspec/features/{feature}.json").exists():
        raise RuntimeError("La feature ya tiene un manifiesto. Recuperá su rama existente.")
    if git(root, "symbolic-ref", "-q", "--short", "HEAD", optional=True) != branch:
        if git(root, "status", "--porcelain=v1", "--untracked-files=all"):
            raise RuntimeError("Hay cambios pendientes en otra rama. Se preservaron.")
        if tip(root, branch):
            git(root, "switch", "--no-overwrite-ignore", branch)
        else:
            git(root, "switch", "--no-overwrite-ignore", "-c", branch, base_head)
    if not bound:
        git(root, "config", "--local", key, branch)
    return {"feature": feature, "branch": branch}


class Feature:
    def __init__(self, root, feature):
        self.root = root.resolve()
        self.id = feature
        if not ID.fullmatch(feature):
            raise RuntimeError("Identificador inválido. Usá FEAT-001 o superior.")
        if Path(self.git("rev-parse", "--show-toplevel")).resolve() != self.root:
            raise RuntimeError("Ejecutá SuperSpec desde la raíz Git del proyecto.")
        self.policy_path = ".superspec/project.json"
        self.manifest = f".superspec/features/{feature}.json"
        self.policy = read(self.file(self.policy_path))
        self.key = f"superspec.{feature.lower()}.branch"
        self.binding = self.git("config", "--local", "--get", self.key, optional=True)
        self.data = self.load_manifest()
        self.base = self.policy["integration_base"]
        self.branch = self.data["branch"]
        for name in (self.base, self.branch):
            if name.startswith("-"):
                raise RuntimeError(f"Rama inválida: {name}")
            self.git("check-ref-format", f"refs/heads/{name}")
        protected = PROTECTED | {self.base.casefold()} | {
            name.casefold() for name in self.policy.get("protected_branches", [])
        }
        initial = self.git("symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD", optional=True)
        if initial:
            protected.add(initial.partition("/")[2].casefold())
        if self.branch.casefold() in protected:
            raise RuntimeError("La rama de la feature está protegida.")
        self.base_head = tip(self.root, self.base)
        if not self.base_head:
            raise RuntimeError("La base autorizada debe existir localmente.")
        if self.binding and self.binding != self.branch:
            raise RuntimeError(f"{feature} ya está registrada en {self.binding}.")
        bindings = self.git("config", "--local", "--get-regexp",
                            r"^superspec\.feat-[0-9]+\.branch$", optional=True)
        for line in (bindings or "").splitlines():
            key, branch = line.split(maxsplit=1)
            if key != self.key and branch.casefold() == self.branch.casefold():
                raise RuntimeError("Rama registrada para otra feature.")
        index_path = self.root / ".superspec/features"
        self.index = {p.stem: read(p) for p in index_path.glob("FEAT-*.json")}
        branches = [item["branch"].casefold() for item in self.index.values()]
        if len(branches) != len(set(branches)):
            raise RuntimeError("Una rama está asignada a más de una feature.")
        self.validate_branch()

    def load_manifest(self):
        if (self.root / self.manifest).is_file():
            return read(self.file(self.manifest))
        branches = [self.binding] if self.binding else self.git(
            "for-each-ref", "--format=%(refname:short)", "refs/heads"
        ).splitlines()
        matches = []
        for branch in branches:
            name = f"refs/heads/{branch}:{self.manifest}"
            if self.git("rev-parse", "--verify", "--quiet", name, optional=True) is not None:
                item = json.loads(self.git("show", name))
                if item["branch"] == branch:
                    matches.append(item)
        if len(matches) != 1:
            raise RuntimeError(f"Esperaba un único manifiesto para {self.id}. Encontré {len(matches)}.")
        return matches[0]

    def git(self, *args, **kwargs):
        return git(self.root, *args, **kwargs)

    def file(self, name):
        path = (self.root / name).resolve()
        if not path.is_relative_to(self.root) or not path.is_file():
            raise RuntimeError(f"Falta un artefacto local válido: {name}")
        return path

    def validate_branch(self):
        reject_duplicate_branch(self.root, self.id, self.branch)
        if re.fullmatch(rf"feature/{self.id}-[a-z0-9]+(?:-[a-z0-9]+)*", self.branch):
            return
        leaf = self.branch.rsplit("/", 1)[-1]
        spec = self.data.get("speckit_spec")
        if (not re.fullmatch(r"[0-9]+-[A-Za-z0-9][A-Za-z0-9-]*", leaf)
                or spec != f"specs/{leaf}/spec.md" or not tip(self.root, self.branch)):
            raise RuntimeError("La rama no corresponde a la feature ni a una spec nativa.")
        self.git("cat-file", "-e", f"refs/heads/{self.branch}:{spec}")

    def active(self):
        return self.git("symbolic-ref", "-q", "--short", "HEAD", optional=True)

    def changes(self):
        return self.git("status", "--porcelain=v1", "--untracked-files=all")

    def require_active(self):
        if self.active() != self.branch:
            raise RuntimeError(f"Implement requiere la rama activa {self.branch}.")

    def dependencies(self):
        head = tip(self.root, self.branch)
        for feature, authorization in self.data.get("dependencies", {}).items():
            if feature == self.id or feature not in self.index or not authorization.strip():
                raise RuntimeError(f"Dependencia sin trazabilidad: {feature}")
            commit = tip(self.root, self.index[feature]["branch"])
            if not commit or any(
                self.git("merge-base", "--is-ancestor", commit, target, optional=True) is None
                for target in (self.base_head, head or self.base_head)
            ):
                raise RuntimeError(f"Dependencia aún ausente de la base o rama: {feature}")

    def hashes(self, paths):
        return {name: hashlib.sha256(self.file(name).read_bytes()).hexdigest() for name in paths}

    def inputs(self):
        self.tasks()
        inputs = self.data["inputs"]
        if not inputs:
            raise RuntimeError("Faltan los insumos de implementación.")
        for question, decision in self.data.get("questions", {}).items():
            allowed = {"real", "synthetic"} if self.policy.get("synthetic") is True else {"real"}
            if (decision.get("authority") not in allowed
                    or not all(decision.get(key) for key in ("question", "decision", "authorization", "applied_in"))):
                raise RuntimeError(f"Clarify pendiente: {question}")
            for path in decision["applied_in"]:
                if path not in inputs or question not in self.file(path).read_text(encoding="utf-8"):
                    raise RuntimeError(f"Clarify sin aplicación trazable: {question}")
        paths = [self.manifest, self.policy_path, *inputs]
        screens = self.data["screens"]
        if screens:
            paths.extend(["DESIGN.md", self.data["design_approval"]])
            keys = set()
            for row in screens:
                fields = ("screen", "state", "viewport", "requirements", "reference", "prototype")
                if not all(row.get(key) for key in fields):
                    raise RuntimeError("Mapa de pantallas incompleto.")
                key = tuple(row[field] for field in fields[:3])
                if key in keys:
                    raise RuntimeError(f"Pantalla duplicada: {key}")
                keys.add(key)
                paths.extend((row["reference"], row["prototype"]))
        elif not self.data.get("visual_not_applicable"):
            raise RuntimeError("Justificá la aplicabilidad visual.")
        return self.hashes(paths)

    def pre(self, prepare=False):
        self.dependencies()
        if prepare and self.active() != self.branch:
            current = tip(self.root, self.branch)
            if not current:
                self.inputs()
            if self.changes():
                raise RuntimeError("Hay cambios pendientes en otra rama. Se preservaron.")
            if current:
                self.git("switch", "--no-overwrite-ignore", self.branch)
            else:
                if self.active() != self.base:
                    raise RuntimeError("Para crear la rama desde el manifiesto, activá la base autorizada.")
                self.git("switch", "--no-overwrite-ignore", "-c", self.branch, f"refs/heads/{self.base}")
            active = Feature(self.root, self.id)
            if active.branch != self.branch:
                raise RuntimeError("El manifiesto de destino vincula una rama distinta.")
            return active.pre(prepare=True)
        self.require_active()
        inputs = self.inputs()
        journal = self.root / f".superspec/evidence/{self.id}/status.json"
        if journal.is_file():
            progress = self.progress(read(journal))
            unusable = sorted(stage for stage, result in progress["stages"].items()
                              if stage in PLANNING_STAGES and result["evidence"] != "current")
            if unusable:
                raise RuntimeError(f"Revisá la evidencia de {', '.join(unusable)} antes de Implement.")
        if prepare:
            self.trace()
            if not self.binding:
                self.git("config", "--local", self.key, self.branch)
        return inputs

    def tasks(self):
        tasks = self.data["tasks"]
        if not tasks or any(not re.fullmatch(r"T[0-9]{3,}", task) or not requirements
                            or not isinstance(requirements, list)
                            or not all(isinstance(req, str) and req.strip() for req in requirements)
                            for task, requirements in tasks.items()):
            raise RuntimeError("Cada tarea debe vincular requisitos.")
        return tasks

    def trace(self):
        tasks = self.tasks()
        records = []
        for sha in self.git("rev-list", f"{self.base_head}..HEAD").splitlines():
            trailers = self.git("show", "-s", "--format=%(trailers:key=Feature,key=Tasks)", sha)
            features = re.findall(r"^Feature:[ \t]*(\S+)$", trailers, re.M | re.I)
            listed = re.findall(r"^Tasks:[ \t]*(.+)$", trailers, re.M | re.I)
            if not features and not listed:
                paths = self.git("diff-tree", "--root", "-m", "--no-commit-id", "--name-only", "-r", sha).splitlines()
                spec = self.data.get("speckit_spec", "")
                prefixes = (".specify/", "docs/product/", "docs/design/")
                if spec:
                    prefixes += (spec.rsplit("/", 1)[0] + "/",)
                if paths and all(p.startswith(prefixes) or p in {self.manifest, "DESIGN.md"} for p in paths):
                    continue
            task_ids = {task.strip() for row in listed for task in row.split(",")}
            if features != [self.id] or not task_ids or task_ids - tasks.keys():
                raise RuntimeError(f"Commit sin trazabilidad para {self.id}: {sha}")
            records.append({"commit": sha, "tasks": {task: tasks[task] for task in sorted(task_ids)}})
        return records

    def post(self, report, integrate=False):
        inputs = self.pre()
        if self.changes():
            raise RuntimeError("Post-Implement requiere un árbol limpio.")
        head = self.git("rev-parse", "HEAD")
        result = read(self.file(report))
        if result["head"] != head or result["inputs"] != inputs:
            raise RuntimeError("Evidencia obsoleta para el commit o los insumos actuales.")
        records = self.trace()
        remaining = self.data["tasks"].keys() - {task for row in records for task in row["tasks"]}
        if remaining:
            raise RuntimeError(f"Tareas sin commit verificable: {', '.join(sorted(remaining))}")
        paths = []
        for kind in ("functional", "technical"):
            check = result["checks"][kind]
            if check.get("result") != "passed" or not check.get("command"):
                raise RuntimeError(f"Validación obligatoria pendiente: {kind}")
            paths.append(check["log"])
        expected = {(r["screen"], r["state"], r["viewport"]): r["reference"] for r in self.data["screens"]}
        for row in result.get("visual", []):
            key = row["screen"], row["state"], row["viewport"]
            if (expected.pop(key, None) != row["reference"] or row["result"] != "passed"
                    or not row.get("comparison") or not row.get("capture_command")):
                raise RuntimeError(f"Comparación visual pendiente o inconsistente: {key}")
            paths.extend((row["capture"], row["reference"]))
        if expected:
            raise RuntimeError("Faltan capturas de pantalla o estados requeridos.")
        hashes = self.hashes(paths)
        if hashes != result["artifacts"]:
            raise RuntimeError("Los logs o capturas cambiaron desde la validación.")
        if integrate:
            approval = result.get("integration", {})
            decision = {key: value for key, value in result.items() if key != "integration"}
            digest = hashlib.sha256(json.dumps(decision, sort_keys=True).encode()).hexdigest()
            if (approval.get("authority") != "real" or not approval.get("authorization")
                    or approval.get("head") != head or approval.get("base") != self.base_head
                    or approval.get("digest") != digest):
                raise RuntimeError(f"Falta autorización para base {self.base_head}, commit {head} e informe {digest}.")
        return {"branch": self.branch, "head": head, "commits": records, "evidence": hashes}

    def recover(self, report=None):
        active = self.active()
        state = {"feature": self.id, "branch": self.branch, "active": active,
                 "head": tip(self.root, self.branch), "worktree_changes": self.changes(),
                 "tasks": self.data["tasks"]}
        if active == self.branch:
            try:
                records = self.trace()
                state["commits"] = records
                done = {task for row in records for task in row["tasks"]}
                state["remaining"] = sorted(self.data["tasks"].keys() - done)
            except RuntimeError as exc:
                state["trace_pending"] = str(exc)
            if report:
                try:
                    state["validation"] = self.post(report)
                except (RuntimeError, OSError, ValueError, KeyError) as exc:
                    state["validation_pending"] = str(exc)
        journal = self.root / f".superspec/evidence/{self.id}/status.json"
        if journal.is_file() and active == self.branch:
            state["progress"] = self.progress(read(journal))
        return state

    def progress(self, journal):
        """Keep the latest attempt per stage, even when an earlier attempt succeeded."""
        latest = {}
        for attempt in journal["attempts"]:
            latest.pop(attempt["stage"], None)
            latest[attempt["stage"]] = attempt
        reusable = {}
        for stage, attempt in latest.items():
            inputs = attempt.get("inputs", {})
            outputs = attempt.get("outputs", {})
            try:
                current = (attempt["state"] == "completed" and bool(outputs)
                           and self.hashes(inputs) == inputs and self.hashes(outputs) == outputs)
            except (RuntimeError, OSError):
                current = False
            reusable[stage] = current
        # Propagate invalidation to consumers. Dependencies identify exact attempts.
        for _ in latest:
            for stage, attempt in latest.items():
                for dependency, expected in attempt.get("depends_on", {}).items():
                    reusable[stage] &= (reusable.get(dependency, False)
                                        and latest[dependency]["id"] == expected)
        return {"turn": journal["turn"], "last_recorded_commit": journal.get("last_recorded_commit"),
                "last_reusable_stage": next((stage for stage in reversed(latest) if reusable[stage]), None),
                "stages": {stage: {"attempt": attempt["id"], "state": attempt["state"],
                                   "next": attempt.get("next"),
                                   "evidence": "current" if reusable[stage] else "unusable"}
                           for stage, attempt in latest.items()}}
