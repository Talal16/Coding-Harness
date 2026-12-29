import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class HarnessTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        self.state = self.repo / ".harness/STATE.md"
        self.agent = self.repo / "AGENTS.md"

    def invoke(self, *args, ok=True):
        result = subprocess.run([sys.executable, *args], capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)

    def test_state(self):
        self.invoke("harness.py", self.repo)
        check = self.state.parent / "check.py"
        self.invoke(check, ok=False)
        data = self.state.read_text()
        for value in ["Test", "Local", "AGENTS.md", "Pending", "Run tests"]:
            data = data.replace("TODO", value, 1)
        self.state.write_text(data)
        self.invoke(check)
        for invalid in [data + "a"*4096, data.replace("AGENTS.md", "missing"), data.replace("# Next", "# Goal")]:
            self.state.write_text(invalid)
            self.invoke(check, ok=False)

    def test_upgrade(self):
        self.agent.write_text("local")
        self.invoke("harness.py", self.repo)
        self.state.write_text("custom")
        self.invoke("harness.py", self.repo, ok=False)
        self.invoke("harness.py", self.repo, "--upgrade")
        self.assertEqual(self.state.read_text(), "custom")
        self.assertEqual(self.agent.read_text(), "local")

    def test_index(self):
        self.invoke("harness.py", self.repo)
        index = self.repo / ".harness/index.py"
        module = self.repo / "apps/api"
        module.mkdir(parents=True)
        (module / "pom.xml").touch()
        (module / "Order.java").touch()
        subprocess.run(["git", "-C", self.repo, "add", "."], check=True)
        self.invoke(index)
        self.invoke(index, "--check")
        import json
        folder = self.repo / ".harness/index"
        groups = json.loads((folder / "modules.json").read_text())
        self.assertEqual(groups["apps/api"]["count"], 2)
        self.assertIn("apps/api/Order.java", json.loads((folder / groups["apps/api"]["index"]).read_text()))
        (module / "new").touch()
        subprocess.run(["git", "-C", self.repo, "add", "."], check=True)
        self.invoke(index, "--check", ok=False)
        self.invoke(index)
        (module / "Order.java").write_text("class Order {}")
        self.invoke(index, "--check", ok=False)
        subprocess.run(["git", "-C", self.repo, "add", "."], check=True)
        self.invoke(index, "--check", ok=False)
        self.invoke(index)
        subprocess.run(["git", "-C", self.repo, "add", "."], check=True)
        self.invoke(index, "--check")

    def test_ci_install(self):
        self.invoke("harness.py", self.repo, "--ci")
        workflow = self.repo / ".github/workflows/general.yml"
        content = workflow.read_text()
        self.assertIn(".harness/index.py --check", content)
        self.assertIn("HEAD^1:.harness/STATE.md", content)
        self.assertNotIn("gate.py", content)
        self.invoke("harness.py", self.repo, "--upgrade", "--ci", ok=False)
        self.assertEqual(workflow.read_text(), content)

    def test_batch_gate(self):
        import shutil
        for path in ["gate.py", "AGENTS.md", "general/AGENTS.md", "STATE.md"]:
            (self.repo / path).parent.mkdir(exist_ok=True)
            shutil.copy(path, self.repo / path)
        def git(*args):
            subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@example.org", *args],
                           cwd=self.repo, check=True)
        def gate(arg, ok=True):
            result = subprocess.run([sys.executable, "gate.py", arg], cwd=self.repo, capture_output=True)
            self.assertEqual(result.returncode == 0, ok, result.stderr)
        index = self.repo / "INDEX.md"
        index.write_text("\n".join(f"[file]({p})" for p in ["gate.py", "AGENTS.md", "general/AGENTS.md", "STATE.md", "INDEX.md"]))
        git("add", ".")
        gate("--refresh")
        git("commit", "-qam", "base")
        state = self.repo / "STATE.md"
        state.write_text(state.read_text() + "  \n")
        git("add", ".")
        gate("--refresh")
        gate("HEAD", False)
        state.write_text(state.read_text() + "Review test fixture.")
        git("add", ".")
        gate("HEAD", False)
        gate("--refresh")
        gate("HEAD")
        (self.repo / "new").touch()
        git("add", ".")
        gate("--refresh", False)

    def test_removed_module(self):
        self.invoke("harness.py", self.repo)
        script = self.repo / ".harness/index.py"
        module = self.repo / "service"
        module.mkdir()
        (module / "go.mod").touch()
        def stage():
            subprocess.run(["git", "-C", self.repo, "add", "."], check=True)
        stage()
        self.invoke(script)
        stage()
        (module / "go.mod").unlink()
        stage()
        self.invoke(script, "--check", ok=False)
        self.invoke(script)
        stage()
        self.invoke(script, "--check")
        folder = self.repo / ".harness/index"
        self.assertNotIn("service", (folder / "modules.json").read_text())
        self.assertFalse(any("service/go.mod" in f.read_text() for f in folder.glob("module-*.json")))
