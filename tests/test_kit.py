"""Tests des scripts du kit, sur des dépôts git temporaires. Lancer : python3 -m unittest discover -s tests"""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "plugins", "foundation-workflow", "scripts")

CONFIG = textwrap.dedent("""
    [repo]
    base = "main"
    protected = ["main", "dev"]

    [conventions]
    packs = ["dotnet", "vue", "vue-app"]

    [acceptance]
    paths = ["tests/acceptance/**"]

    [[verify.steps]]
    name = "build"
    run = "echo build"
    when = ["**/*.cs"]

    [[verify.steps]]
    name = "front"
    run = "echo front"
    when = ["src/**/*.vue"]
""")


def run(args, cwd, stdin=None, env=None):
    return subprocess.run([sys.executable, *args], cwd=cwd, input=stdin, capture_output=True, text=True,
                          env={**os.environ, **(env or {})})


class Repo:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = self.tmp.name
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "test")
        self.write(".claude/foundation.toml", CONFIG)
        self.write("src/Ok.cs", "public class Ok { }\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "init")
        self.git("checkout", "-qb", "features/x")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.path, check=True, capture_output=True)

    def write(self, relative, content):
        full = os.path.join(self.path, relative)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as handle:
            handle.write(content)
        return full


class ConventionsTest(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()

    def tearDown(self):
        self.repo.tmp.cleanup()

    def conventions(self, *args, stdin=None):
        return run([os.path.join(SCRIPTS, "conventions.py"), *args], self.repo.path, stdin)

    def test_branch_violations_cite_code_and_line(self):
        self.repo.write("src/Bad.cs", "class Bad {\n  async void Run() { Task.Delay(1).Wait(); }\n}\n")
        self.repo.write("src/app/Comp.vue", '<script setup lang="ts">\nconst state = reactive({});\n</script>\n')
        result = self.conventions("--base", "main")
        self.assertEqual(result.returncode, 1, result.stdout)
        for code in ("CS-ASYNC-VOID", "CS-BLOCKING-ASYNC", "VUE-SCRIPT-SETUP", "VUE-REACTIVE"):
            self.assertIn(code, result.stdout)
        self.assertIn("src/Bad.cs:2", result.stdout)

    def test_only_added_lines_count(self):
        self.repo.write("src/Legacy.cs", "class L { async void Old() {} }\n")
        self.repo.git("add", "-A")
        self.repo.git("commit", "-qm", "legacy")
        self.repo.git("checkout", "-qb", "features/y")
        self.repo.write("src/Legacy.cs", "class L { async void Old() {} }\nclass M { }\n")
        result = self.conventions("--base", "HEAD")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_comments_and_justified_suppressions_are_ignored(self):
        self.repo.write("src/a.ts", "// var x = 1\nconst y = 1; // @ts-ignore: la lib tierce ne type pas ce retour\n")
        self.repo.write("src/Proj.csproj", "<TargetFramework>net10.0</TargetFramework>\n")
        result = self.conventions("--base", "main")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_csproj_rules(self):
        self.repo.write("src/Old.csproj", '<TargetFramework>net7.0</TargetFramework>\n<PackageReference Include="X" Version="1.0" />\n')
        result = self.conventions("--base", "main")
        self.assertIn("CSPROJ-TFM", result.stdout)
        self.assertIn("CSPROJ-PACKAGE-VERSION", result.stdout)

    def test_empty_authorizations_are_refused(self):
        self.repo.write("src/Query.cs", "class Q {\n  public IEnumerable<string> Authorizations => Enumerable.Empty<string>();\n}\n")
        self.repo.write("src/Open.cs", "class O {\n  public IEnumerable<string> Authorizations => new[] { Permissions.AnyMember };\n}\n")
        result = self.conventions("--base", "main")
        self.assertIn("src/Query.cs:2 [CS-EMPTY-AUTHORIZATIONS]", result.stdout)
        self.assertNotIn("src/Open.cs", result.stdout)

    def test_csharp_style_and_api_checks(self):
        self.repo.write("src/Core.Kernel/Services/DeviceService.cs", textwrap.dedent("""
            class DeviceService {
              public DeviceService(ApplicationContext context) { }
              async Task<int> A() { return await B(); }
              async Task<int> C() { var n = (await D()).Count(); var m = items.Where(x => ids.Contains(x.Id)); return n; }
            }
            class GlobalDevices { }
        """))
        self.repo.write("src/Core.API/Controllers/DevicesController.cs", textwrap.dedent("""
            [HttpGet("organisations/{organisationId:Guid}/devices/{deviceId:Guid}/alerts")]
            [HttpPost("devices/{id:Guid}/associate")]
            [HttpGet("organisations/{organisationId:Guid}/devices/{id:Guid}")]
            var lang = Request.Headers["Accept-Language"];
        """))
        result = self.conventions("--base", "main")
        for code in ("CS-RETURN-AWAIT", "CS-AWAIT-CHAIN", "CS-CONTAINS-MATCH", "CS-DBCONTEXT-INJECTION",
                     "CS-FORBIDDEN-PREFIX", "CS-NESTED-ROUTE", "CS-CUSTOM-ROUTE", "CS-CONTROLLER-HEADERS"):
            self.assertIn(code, result.stdout)
        self.assertNotIn("DevicesController.cs:4 [CS-NESTED-ROUTE]", result.stdout)

    def test_contains_is_allowed_in_ef_queries(self):
        self.repo.write("src/Foundation.Context.Kernel/Repositories/DeviceRepository.cs",
                        "class R { void A() { var q = _set.Where(x => ids.Contains(x.Id)); } }\n")
        result = self.conventions("--base", "main")
        self.assertNotIn("CS-CONTAINS-MATCH", result.stdout)

    def test_vue_app_manual_import(self):
        self.repo.write("src/app/Page.vue", 'import FSButton from "@dative-gpi/foundation-shared-components/components/FSButton.vue";\n')
        self.assertIn("VUE-APP-MANUAL-IMPORT", self.conventions("--base", "main").stdout)

    def test_repo_checks_are_loaded(self):
        self.repo.write(".claude/checks.py", textwrap.dedent("""
            from foundation_kit import Check, is_cs, rx
            CHECKS = [Check("CS-SAVECHANGES", is_cs, rx(r"SaveChanges\\("), "interdit")]
        """))
        self.repo.write("src/Handler.cs", "class H { void A() { ctx.SaveChanges(); } }\n")
        result = self.conventions("--base", "main")
        self.assertIn("CS-SAVECHANGES", result.stdout)

    def test_hook_mode_blocks_with_exit_2(self):
        path = self.repo.write("src/Hook.cs", "class H { async void A() {} }\n")
        result = self.conventions("--hook", stdin=json.dumps({"tool_input": {"file_path": path}}))
        self.assertEqual(result.returncode, 2)
        self.assertIn("CS-ASYNC-VOID", result.stderr)

    def test_stop_hook_does_not_loop(self):
        self.repo.write("src/Hook.cs", "class H { async void A() {} }\n")
        result = self.conventions("--stop", stdin=json.dumps({"stop_hook_active": True}))
        self.assertEqual(result.returncode, 0)

    def test_unknown_pack_fails(self):
        self.repo.write(".claude/foundation.toml", '[conventions]\npacks = ["cobol"]\n')
        result = self.conventions("--list")
        self.assertNotEqual(result.returncode, 0)


class AcceptanceGuardTest(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()

    def tearDown(self):
        self.repo.tmp.cleanup()

    def hook(self, path, agent_type=None):
        payload = {"tool_input": {"file_path": path}}
        if agent_type:
            payload["agent_type"] = agent_type
        return run([os.path.join(SCRIPTS, "guard_acceptance.py"), "--hook"], self.repo.path, json.dumps(payload))

    def test_implementer_cannot_edit_acceptance_tests(self):
        path = os.path.join(self.repo.path, "tests/acceptance/spec-1/AC01.cs")
        decision = json.loads(self.hook(path).stdout)
        self.assertEqual(decision["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_writer_agent_can_edit_acceptance_tests(self):
        path = os.path.join(self.repo.path, "tests/acceptance/spec-1/AC01.cs")
        self.assertEqual(self.hook(path, "foundation-workflow:acceptance-test-writer").stdout.strip(), "")

    def test_other_files_are_free(self):
        self.assertEqual(self.hook(os.path.join(self.repo.path, "src/A.cs")).stdout.strip(), "")

    def test_ci_rejects_tests_and_code_together(self):
        self.repo.write("tests/acceptance/spec-1/AC01.cs", "class AC01 { }\n")
        self.repo.write("src/Feature.cs", "class Feature { }\n")
        result = run([os.path.join(SCRIPTS, "guard_acceptance.py"), "--base", "main"], self.repo.path)
        self.assertEqual(result.returncode, 1, result.stdout)

    def test_ci_accepts_tests_with_spec_alone(self):
        self.repo.write("tests/acceptance/spec-1/AC01.cs", "class AC01 { }\n")
        self.repo.write("docs/specs/spec-1.md", "# Spec\n")
        result = run([os.path.join(SCRIPTS, "guard_acceptance.py"), "--base", "main"], self.repo.path)
        self.assertEqual(result.returncode, 0, result.stdout)


class GitGuardTest(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()

    def tearDown(self):
        self.repo.tmp.cleanup()

    def decision(self, command):
        payload = json.dumps({"tool_input": {"command": command}, "cwd": self.repo.path})
        output = run([os.path.join(SCRIPTS, "guard_git.py")], self.repo.path, payload).stdout.strip()
        return json.loads(output)["hookSpecificOutput"]["permissionDecision"] if output else "allow"

    def test_forbidden_commands(self):
        for command in ("git push --force origin features/x", "git push -f", "git push origin main",
                        "git push origin HEAD:dev", "git tag v1.0.0", "git merge dev", "gh pr merge 12",
                        "npm publish", "dotnet nuget push x.nupkg", "git push --tags"):
            self.assertEqual(self.decision(command), "deny", command)

    def test_allowed_commands(self):
        for command in ("git push -u origin features/x", "git merge-base HEAD origin/dev", "git tag -l",
                        "git status", "git merge --abort", "git push origin features/main-menu"):
            self.assertEqual(self.decision(command), "allow", command)


class VerifyTest(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()

    def tearDown(self):
        self.repo.tmp.cleanup()

    def test_plan_selects_steps_from_diff(self):
        self.repo.write("src/Feature.cs", "class Feature { }\n")
        result = run([os.path.join(SCRIPTS, "verify.py"), "--plan"], self.repo.path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("conventions", result.stdout)
        self.assertIn("acceptance", result.stdout)
        self.assertIn("build", result.stdout)
        self.assertNotIn("front", result.stdout)

    def test_run_writes_report(self):
        self.repo.write("src/Feature.cs", "class Feature { }\n")
        result = run([os.path.join(SCRIPTS, "verify.py"), "--report", "report.md"], self.repo.path)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        with open(os.path.join(self.repo.path, "report.md"), encoding="utf-8") as handle:
            self.assertIn("| build | ✅ |", handle.read())

    def test_failure_is_reported(self):
        self.repo.write("src/Feature.cs", "class Feature { async void A() {} }\n")
        result = run([os.path.join(SCRIPTS, "verify.py")], self.repo.path)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Échec : conventions", result.stdout)


class SpecTests(unittest.TestCase):
    WORKFLOW = os.path.dirname(SCRIPTS)
    CHECK = os.path.join(WORKFLOW, "skills", "writing-specs", "scripts", "check_spec.py")

    def write_spec(self, folder, transform):
        with open(os.path.join(self.WORKFLOW, "templates", "spec.md"), encoding="utf-8") as handle:
            text = transform(handle.read().replace("<id-en-kebab-case>", "demo"))
        path = os.path.join(folder, "demo.md")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return path

    def test_template_is_not_ready(self):
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run([sys.executable, self.CHECK, self.write_spec(folder, lambda t: t)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("gabarit", result.stdout)

    def test_filled_spec_is_ready(self):
        import re
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_spec(folder, lambda t: re.sub(r"<[^>\n]{3,}>", "x", t))
            result = subprocess.run([sys.executable, self.CHECK, path], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_open_question_blocks_ready(self):
        import re
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_spec(folder, lambda t: re.sub(r"<[^>\n]{3,}>", "x", t).replace("\nAucune\n", "\nQ1 : quel tri ?\n"))
            result = subprocess.run([sys.executable, self.CHECK, path, "--for-status", "ready"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("questions ouvertes", result.stdout)


if __name__ == "__main__":
    unittest.main()
