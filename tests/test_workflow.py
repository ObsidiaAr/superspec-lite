import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from superspec_lite.workflow import Feature, create_feature_branch, git


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.git("init", "-b", "main")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "user.name", "Test fixture")
        self.write(".superspec/project.json", {"integration_base": "main"})
        self.write("spec.md", "Acceptance criteria")
        self.write(".gitignore", "/.superspec/evidence/\n")
        self.manifest = ".superspec/features/FEAT-001.json"
        self.data = {"branch": "feature/FEAT-001-acceso", "inputs": ["spec.md"], "questions": {},
                     "tasks": {"T001": ["REQ-001"]}, "screens": [],
                     "visual_not_applicable": "Servicio sin interfaz"}
        self.write(self.manifest, self.data)
        self.commit("Planning inputs")

    def git(self, *args):
        return git(self.root, *args)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(content) if isinstance(content, dict) else content, encoding="utf-8")

    def commit(self, subject, trailers=None):
        self.git("add", "--all")
        if trailers:
            self.git("commit", "-m", subject, "-m", trailers)
        else:
            self.git("commit", "-m", subject)

    def feature(self):
        return Feature(self.root, "FEAT-001")

    def implemented(self):
        inputs = self.feature().pre(prepare=True)
        self.write("app.py", "pass\n")
        self.commit("Implement access", "Feature: FEAT-001\nTasks: T001")
        return self.report(inputs)

    def report(self, inputs, visual=()):
        report = ".superspec/evidence/result.json"
        log = ".superspec/evidence/tests.log"
        self.write(log, "fixture output")
        result = {"head": self.git("rev-parse", "HEAD"), "inputs": inputs,
                  "checks": {kind: {"result": "passed", "command": f"run {kind}", "log": log}
                             for kind in ("functional", "technical")},
                  "visual": visual, "artifacts": self.feature().hashes(
                      [log, *(row[key] for row in visual for key in ("capture", "reference"))])}
        self.write(report, result)
        return report, result

    def test_feature_branch_creation_starts_at_authorized_base(self):
        base = self.git("rev-parse", "HEAD")
        with self.assertRaisesRegex(RuntimeError, "requiere la rama activa"):
            self.feature().pre()
        self.feature().pre(prepare=True)
        self.assertEqual(self.git("branch", "--show-current"), self.data["branch"])
        self.assertEqual(self.git("rev-parse", "HEAD"), base)
        self.assertEqual(self.git("rev-parse", "main"), base)

    def test_reuses_namespaced_speckit_branch(self):
        self.git("switch", "-c", "ops/orders/001-acceso")
        self.data.update(branch="ops/orders/001-acceso", speckit_spec="specs/001-acceso/spec.md")
        self.write(self.manifest, self.data)
        self.write(self.data["speckit_spec"], "Native specification")
        self.commit("Specify feature")
        before = self.git("branch", "--list")
        self.feature().pre(prepare=True)
        self.assertEqual(self.git("branch", "--list"), before)

    def test_recovers_from_main_when_manifest_is_only_on_native_branch(self):
        self.git("rm", self.manifest)
        self.commit("Move feature plan to its branch")
        self.git("switch", "-c", "001-acceso")
        self.data.update(branch="001-acceso", speckit_spec="specs/001-acceso/spec.md")
        self.write(self.manifest, self.data)
        self.write(self.data["speckit_spec"], "Native specification")
        self.commit("Specify feature")
        self.git("switch", "main")
        self.assertEqual(self.feature().recover()["branch"], "001-acceso")
        self.feature().pre(prepare=True)
        self.assertEqual(self.git("branch", "--show-current"), "001-acceso")
        self.git("switch", "main")
        self.assertEqual(self.feature().recover()["branch"], "001-acceso")

    def test_reserves_branch_before_manifest_and_blocks_duplicate_slug(self):
        self.git("rm", self.manifest)
        self.commit("Remove pre-existing fixture manifest")
        result = create_feature_branch(self.root, "FEAT-001", "acceso")
        self.assertEqual(result["branch"], "feature/FEAT-001-acceso")
        self.assertEqual(create_feature_branch(self.root, "FEAT-001", "acceso"), result)
        with self.assertRaisesRegex(RuntimeError, "ya cuenta"):
            create_feature_branch(self.root, "FEAT-001", "clientes")

    def test_protects_main_and_custom_primary(self):
        for branch in ("main", "master", "production-custom"):
            self.write(".superspec/project.json", {"integration_base": "main",
                                                  "protected_branches": ["production-custom"]})
            self.data["branch"] = branch
            self.write(self.manifest, self.data)
            with self.assertRaisesRegex(RuntimeError, "protegida"):
                self.feature().pre(prepare=True)

    def test_rejects_branch_of_another_feature(self):
        self.data["branch"] = "feature/FEAT-002-clientes"
        self.write(self.manifest, self.data)
        with self.assertRaisesRegex(RuntimeError, "no corresponde"):
            self.feature().pre(prepare=True)

    def test_preserves_changes_from_other_branch(self):
        self.write("spec.md", "staged")
        self.git("add", "spec.md")
        self.write("spec.md", "unstaged")
        self.write("draft.txt", "untracked")
        before = self.git("status", "--short")
        with self.assertRaisesRegex(RuntimeError, "pendientes"):
            self.feature().pre(prepare=True)
        self.assertEqual(self.git("status", "--short"), before)
        self.assertEqual(self.git("show", ":spec.md"), "staged")
        self.assertEqual(self.git("branch", "--show-current"), "main")

    def test_switch_preserves_ignored_file_on_collision(self):
        self.git("switch", "-c", self.data["branch"])
        self.write("local.txt", "tracked on feature")
        self.commit("Track the file on the feature")
        self.git("switch", "main")
        self.write(".gitignore", "*.txt\n")
        self.commit("Ignore local scratch files")
        self.write("local.txt", "local ignored data")
        with self.assertRaises(RuntimeError):
            self.feature().pre(prepare=True)
        self.assertEqual((self.root / "local.txt").read_text(encoding="utf-8"), "local ignored data")
        self.assertEqual(self.git("branch", "--show-current"), "main")

    def test_resumes_interrupted_feature_without_moving_changes(self):
        self.feature().pre(prepare=True)
        self.write("app.py", "draft")
        before = self.feature().recover()
        self.assertEqual(before["remaining"], ["T001"])
        self.assertIn("app.py", before["worktree_changes"])
        self.feature().pre(prepare=True)
        self.assertEqual(self.feature().recover(), before)

    def test_dependencies_require_ancestry_on_authorized_base_and_feature(self):
        self.write(".superspec/features/FEAT-002.json", {"branch": "feature/FEAT-002-clientes"})
        self.data["dependencies"] = {"FEAT-002": "DEC-042"}
        self.write(self.manifest, self.data)
        self.commit("Register dependency")
        self.git("branch", self.data["branch"])
        self.git("switch", "-c", "feature/FEAT-002-clientes")
        self.write("dependency.txt", "dependency")
        self.commit("Dependency")
        self.git("switch", "main")
        with self.assertRaisesRegex(RuntimeError, "Dependencia"):
            self.feature().pre(prepare=True)
        self.git("merge", "--ff-only", "feature/FEAT-002-clientes")
        with self.assertRaisesRegex(RuntimeError, "Dependencia"):
            self.feature().pre(prepare=True)
        self.git("switch", self.data["branch"])
        self.git("merge", "--ff-only", "main")
        self.feature().pre(prepare=True)

    def test_clarify_requires_authority_and_applied_decision(self):
        question = {"question": "¿Cuál es la regla?", "decision": "Regla propuesta",
                    "authority": "proposal", "authorization": "DEC-012", "applied_in": ["spec.md"]}
        self.data["questions"] = {"Q-001": question}
        self.write(self.manifest, self.data)
        with self.assertRaisesRegex(RuntimeError, "Clarify pendiente"):
            self.feature().pre(prepare=True)
        question["authority"] = "real"
        self.write(self.manifest, self.data)
        with self.assertRaisesRegex(RuntimeError, "sin aplicación"):
            self.feature().pre(prepare=True)
        self.write("spec.md", "Q-001 — decisión aplicada")
        self.commit("Record authorized decision")
        self.feature().pre(prepare=True)

    def test_validates_trace_and_blocks_missing_checks_or_approval(self):
        report, result = self.implemented()
        trace = self.feature().post(report)
        self.assertEqual(trace["commits"], [{"commit": result["head"], "tasks": {"T001": ["REQ-001"]}}])
        with self.assertRaisesRegex(RuntimeError, "Falta autorización"):
            self.feature().post(report, integrate=True)
        digest = hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()
        result["integration"] = {"authority": "real", "authorization": "Fixture approval",
                                 "head": result["head"], "base": self.git("rev-parse", "main"),
                                 "digest": digest}
        self.write(report, result)
        self.feature().post(report, integrate=True)
        result["checks"]["technical"]["result"] = "pending"
        self.write(report, result)
        with self.assertRaisesRegex(RuntimeError, "pendiente: technical"):
            self.feature().post(report, integrate=True)

    def test_rejects_untraced_implementation(self):
        inputs = self.feature().pre(prepare=True)
        self.write("app.py", "pass\n")
        self.commit("Unrelated change", "Feature: FEAT-002\nTasks: T001")
        report, _ = self.report(inputs)
        with self.assertRaisesRegex(RuntimeError, "sin trazabilidad"):
            self.feature().pre(prepare=True)
        with self.assertRaisesRegex(RuntimeError, "sin trazabilidad"):
            self.feature().post(report)

    def test_visual_states_and_stale_evidence(self):
        screen = {"screen": "SC-001", "state": "empty", "viewport": "360x800",
                  "requirements": ["REQ-001"], "reference": "ref.png", "prototype": "demo.html"}
        self.data.update(screens=[screen], design_approval="approval.md")
        for path in ("ref.png", "demo.html", "approval.md", "DESIGN.md"):
            self.write(path, "fixture artifact")
        self.write(self.manifest, self.data)
        self.commit("Record visual inputs")
        report, result = self.implemented()
        with self.assertRaisesRegex(RuntimeError, "Faltan capturas"):
            self.feature().post(report)
        capture = ".superspec/evidence/capture.png"
        self.write(capture, "fixture capture")
        visual = {**screen, "capture": capture, "capture_command": "browser screenshot",
                  "comparison": "Fixture comparison", "result": "passed"}
        report, _ = self.report(result["inputs"], [visual])
        self.feature().post(report)
        self.write(capture, "modified")
        with self.assertRaisesRegex(RuntimeError, "cambiaron"):
            self.feature().post(report)
        self.write("app.py", "pass # changed\n")
        self.commit("Change candidate", "Feature: FEAT-001\nTasks: T001")
        with self.assertRaisesRegex(RuntimeError, "obsoleta"):
            self.feature().post(report)

    def test_recovery_invalidates_failed_and_dependent_results_selectively(self):
        self.feature().pre(prepare=True)
        feature = self.feature()
        outputs = feature.hashes(["spec.md"])
        attempt = {"state": "completed", "outputs": outputs}
        self.write(".superspec/evidence/FEAT-001/status.json", {"turn": "interrupted", "attempts": [
            {**attempt, "stage": "clarify", "id": "a"},
            {**attempt, "stage": "plan", "id": "b", "depends_on": {"clarify": "a"}},
            {**attempt, "stage": "design", "id": "c"},
            {"stage": "clarify", "id": "d", "state": "failed"},
        ]})
        progress = self.feature().recover()["progress"]
        self.assertEqual(progress["turn"], "interrupted")
        self.assertEqual(progress["stages"]["plan"]["evidence"], "unusable")
        self.assertEqual(progress["stages"]["design"]["evidence"], "current")
        with self.assertRaisesRegex(RuntimeError, "evidencia de clarify"):
            self.feature().pre(prepare=True)
