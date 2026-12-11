"""Exercise the official dependency installer without touching the user's skills."""

import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import install_diagram_skill


ROOT = Path(__file__).resolve().parents[1]
NAME = "project-docs-diagram"


class DiagramInstallationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.repo = self.root / "releases"
        self.repo.mkdir()
        self.skills = self.root / "home/.agents/skills"
        self.target = self.skills / NAME
        self.git("init", "-q")

    def git(self, *argv):
        return subprocess.run(["git", "-C", str(self.repo), *argv], text=True, capture_output=True, check=True)

    def release(self, version, *, broken=False, missing_guide=False, missing_reference=False, incompatible=False):
        folder = self.repo / "skills" / NAME
        scripts = folder / ".bundle/scripts"
        scripts.mkdir(parents=True, exist_ok=True)
        (self.repo / "VERSION").write_text(version + "\n")
        (folder / "SKILL.md").write_text("---\nname: project-docs-diagram\ndescription: Test package\n---\n"
                                         "https://github.com/ainiaa/skills-project-docs-diagram\n" + version)
        guide = folder / ".bundle/skills" / NAME / "GUIDE.md"
        guide.parent.mkdir(parents=True, exist_ok=True)
        guide.write_text("# Drawing instructions\n")
        if missing_guide:
            guide.unlink()
        reference = folder / ".bundle/references/drawing.md"
        reference.parent.mkdir(exist_ok=True)
        reference.write_text("# Drawing reference\n")
        if missing_reference:
            reference.unlink()
        for filename in ("generate_architecture.py", "render_native_diagram.py", "install_renderers.py"):
            (scripts / filename).write_text("print('fixture')\n")
        for filename in ("diagram_render_receipt.py", "drawio_quality.py", "export_file_checks.py", "png_validation.py"):
            shutil.copyfile(ROOT / "scripts" / filename, scripts / filename)
        if incompatible:
            quality = scripts / "drawio_quality.py"
            quality.write_text(quality.read_text().replace("*, flow_only=False, visible_only=False):",
                                                          "*, visible_only=False):\n    flow_only = False", 1))
        if broken:
            (scripts / "render_native_diagram.py").unlink()
        (self.repo / "diagram-runtime.txt").write_text(f"skills/{NAME}/SKILL.md\nreferences/drawing.md\n")
        self.git("add", "-A")
        self.git("-c", "user.name=Jeff.Liu", "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
                 "-c", "core.hooksPath=/dev/null", "commit", "-qm", version)
        self.git("tag", "v" + version)

    def install(self, *args, cwd=None):
        env = {**os.environ, "HOME": str(self.root / "home"), "CODEX_HOME": str(self.root / "home/.codex"),
               "XDG_STATE_HOME": str(self.root / "state"),
               "PROJECT_DOCS_DIAGRAM_RELEASE_REPO": str(self.repo)}
        default_root = () if "--skill-root" in args else ("--skill-root", str(self.skills))
        return subprocess.run([sys.executable, str(ROOT / "scripts/install_diagram_skill.py"),
                               *default_root, *args], cwd=cwd or self.root, env=env, capture_output=True,
                              text=True, timeout=40)

    def test_install_reuse_update_and_keep_old_copy_on_failure(self):
        self.release("0.2.0")
        first = self.install()
        self.assertEqual(first.returncode, 0, first.stderr)
        original = self.target.stat().st_ino
        self.assertEqual(self.install().returncode, 0)
        self.assertEqual(self.target.stat().st_ino, original)
        self.release("0.2.1")
        update = self.install()
        self.assertEqual(update.returncode, 0, update.stderr)
        record = self.target / ".diagram-release.json"
        self.assertEqual(json.loads(record.read_bytes())["tag"], "v0.2.1")
        self.release("0.2.2", broken=True)
        self.assertNotEqual(self.install().returncode, 0)
        self.assertEqual(json.loads(record.read_bytes())["tag"], "v0.2.1")
        self.assertTrue((self.target / ".bundle/scripts/render_native_diagram.py").is_file())

    def test_user_edits_survive_update_attempt(self):
        self.release("0.2.0")
        self.assertEqual(self.install().returncode, 0)
        custom = self.target / "local.md"
        custom.write_text("user content")
        self.release("0.2.1")
        result = self.install()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(custom.read_text(), "user content")

    def test_upgrade_rejects_a_missing_guide_and_doctor_reports_it(self):
        self.release("0.2.0")
        self.assertEqual(self.install().returncode, 0)
        record = self.target / ".diagram-release.json"
        original = record.read_bytes()
        guide = self.target / ".bundle/skills" / NAME / "GUIDE.md"
        self.release("0.2.1", missing_guide=True)
        upgrade = self.install()
        self.assertNotEqual(upgrade.returncode, 0, upgrade.stdout)
        self.assertEqual(record.read_bytes(), original)
        self.assertTrue(guide.is_file())
        guide.unlink()
        self.assertNotEqual(self.install("--check").returncode, 0)

    def test_manifest_resources_are_validated_before_update_and_during_doctor(self):
        self.release("0.2.0")
        self.assertEqual(self.install().returncode, 0)
        self.release("0.2.1", missing_reference=True)
        bad_update = self.install()
        self.assertNotEqual(bad_update.returncode, 0, bad_update.stdout)
        reference = self.target / ".bundle/references/drawing.md"
        self.assertTrue(reference.is_file())
        reference.unlink()
        self.assertNotEqual(self.install("--check").returncode, 0)

    def test_incompatible_project_interface_does_not_replace_the_working_version(self):
        self.release("0.2.0")
        initial = self.install()
        self.assertEqual(initial.returncode, 0, initial.stderr)
        record = self.target / ".diagram-release.json"
        original = record.read_bytes()
        self.release("0.2.1", incompatible=True)
        upgrade = self.install()
        self.assertNotEqual(upgrade.returncode, 0, upgrade.stdout)
        self.assertIn("flow_only", upgrade.stderr)
        self.assertEqual(record.read_bytes(), original)
        self.assertEqual(self.install("--check").returncode, 0)

    def test_upgrade_rejects_a_bare_import_of_an_internal_diagram_module(self):
        self.release("0.2.0")
        self.assertEqual(self.install().returncode, 0)
        self.release("0.2.1")
        reader = self.repo / "skills" / NAME / ".bundle/scripts/drawio_quality.py"
        contents = reader.read_text()
        self.assertIn("from .export_file_checks import", contents)
        reader.write_text(contents.replace("from .export_file_checks import", "from export_file_checks import", 1))
        self.git("add", "-A")
        self.git("-c", "user.name=Jeff.Liu", "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
                 "-c", "core.hooksPath=/dev/null", "commit", "--amend", "--no-edit", "-q")
        self.git("tag", "-f", "v0.2.1")
        result = self.install()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("export_file_checks", result.stderr)
        self.assertEqual(json.loads((self.target / ".diagram-release.json").read_bytes())["tag"], "v0.2.0")

    def test_archive_conflict_leaves_the_single_workspace_copy_in_place(self):
        self.release("0.2.0")
        project = self.root / "project"
        original = project / ".agents/skills" / NAME
        shutil.copytree(self.repo / "skills" / NAME, original)
        conflict = original.parent.parent / ".diagram-backups"
        conflict.write_text("original file")
        installation = self.install(cwd=project)
        self.assertNotEqual(installation.returncode, 0, installation.stdout)
        self.assertTrue((original / "SKILL.md").is_file())
        self.assertEqual(conflict.read_text(), "original file")
        self.assertFalse(self.target.exists())
        conflict.unlink()
        retry = self.install(cwd=project)
        self.assertEqual(retry.returncode, 0, retry.stderr)
        self.assertFalse(original.exists())
        self.assertTrue((self.target / "SKILL.md").is_file())

    def test_global_link_into_the_workspace_is_replaced_before_success(self):
        self.release("0.2.0")
        project = self.root / "project"
        local = project / ".agents/skills" / NAME
        seeded = self.install("--skill-root", str(local.parent))
        self.assertEqual(seeded.returncode, 0, seeded.stderr)
        self.skills.mkdir(parents=True)
        self.target.symlink_to(local, target_is_directory=True)
        migrated = self.install(cwd=project)
        self.assertEqual(migrated.returncode, 0, migrated.stderr)
        self.assertFalse(self.target.is_symlink())
        self.assertTrue((self.target / "SKILL.md").is_file())
        self.assertFalse(local.exists())
        self.assertEqual(len(list((local.parent.parent / ".diagram-backups").glob(f"*/{NAME}/SKILL.md"))), 1)
        self.assertEqual(self.install("--check", cwd=project).returncode, 0)

    def test_interrupts_at_archive_and_publication_restore_the_workspace_entry(self):
        self.release("0.2.0")
        manager = ROOT / "scripts/install_diagram_skill.py"
        code = '''
import os, runpy, signal, sys
from pathlib import Path
manager, target, source, signum, edge = sys.argv[1:]
sys.path.insert(0, os.path.dirname(manager))
signal.signal(signal.SIGINT, signal.default_int_handler)
rename = Path.rename

def interrupted_after_rename(self, destination):
    result = rename(self, destination)
    if ((edge == 'archive' and str(self) == source and '/.diagram-backups/' in str(destination))
            or (edge == 'publish' and str(destination) == target)):
        os.kill(os.getpid(), int(signum))
    return result

Path.rename = interrupted_after_rename
sys.argv[:] = [manager]
runpy.run_path(manager, run_name='__main__')
'''
        env = {**os.environ, "HOME": str(self.root / "home"), "CODEX_HOME": str(self.root / "home/.codex"),
               "XDG_STATE_HOME": str(self.root / "state"),
               "PROJECT_DOCS_DIAGRAM_RELEASE_REPO": str(self.repo)}
        for sig in (signal.SIGINT, signal.SIGTERM):
            for edge in ("archive", "publish"):
                with self.subTest(signal=sig.name, edge=edge):
                    if self.target.exists():
                        shutil.rmtree(self.target)
                    project = self.root / f"{sig.name}-{edge}"
                    local = project / ".agents/skills" / NAME
                    seeded = self.install("--skill-root", str(local.parent))
                    self.assertEqual(seeded.returncode, 0, seeded.stderr)
                    lock = project / "skills-lock.json"
                    original = b'{"skills":{"project-docs-diagram":{"source":"ainiaa/skills-project-docs"},"another":{}}}\n'
                    lock.write_bytes(original)
                    interrupted = subprocess.run([sys.executable, "-B", "-c", code, str(manager),
                                                 str(self.target), str(local), str(int(sig)), edge],
                                                 cwd=project, env=env, text=True, capture_output=True, timeout=40)
                    self.assertEqual(interrupted.returncode, 128 + sig, interrupted.stdout + interrupted.stderr)
                    self.assertIn(sig.name, interrupted.stderr)
                    self.assertFalse(self.target.exists())
                    self.assertTrue((local / "SKILL.md").is_file())
                    self.assertEqual(lock.read_bytes(), original)
                    retry = self.install(cwd=project)
                    self.assertEqual(retry.returncode, 0, retry.stderr)
                    self.assertFalse(local.exists())
                    self.assertTrue((self.target / "SKILL.md").is_file())
                    self.assertEqual(json.loads(lock.read_bytes())["skills"], {"another": {}})

    def test_late_backup_failure_restores_directories_and_links(self):
        self.release("0.2.0")
        roots = [self.root / folder / ".agents/skills" for folder in ("link", "first", "second")]
        link, first, second = (root / NAME for root in roots)
        old_suite = self.root / "old-suite"
        old_root = old_suite / "skills" / NAME
        old_root.mkdir(parents=True)
        link.parent.mkdir(parents=True)
        link.symlink_to(old_root)
        for path in (first, second):
            shutil.copytree(self.repo / "skills" / NAME, path)
        preserve = install_diagram_skill.preserve

        def fail_second(path, root):
            if path == second:
                raise OSError("simulated archive failure")
            return preserve(path, root)

        with patch.object(install_diagram_skill, "preserve", side_effect=fail_second):
            with self.assertRaisesRegex(OSError, "archive failure"):
                install_diagram_skill.synchronize(self.skills, [], roots, old_suite, (str(self.repo), "v0.2.0"))
        self.assertFalse(self.target.exists())
        self.assertEqual(link.readlink(), old_root)
        for path in (first, second):
            self.assertTrue((path / "SKILL.md").is_file())

    def test_publish_failure_restores_workspace_and_keeps_previous_release(self):
        self.release("0.2.0")
        self.assertEqual(self.install().returncode, 0)
        record = self.target / ".diagram-release.json"
        previous_record = record.read_bytes()
        workspace = self.root / "project/.agents/skills"
        local = workspace / NAME
        shutil.copytree(self.target, local)
        lock = workspace.parent.parent / "skills-lock.json"
        original = b'{"version": 1, "skills": {"project-docs-diagram": {"source": "ainiaa/skills-project-docs", "sourceType": "github"}, "keep": {"source": "external"}}}\n'
        lock.write_bytes(original)
        lock.chmod(0o640)
        self.release("0.2.1")

        def fail_switch(staged, target):
            self.assertFalse(local.exists())
            self.assertNotIn(NAME, json.loads(lock.read_bytes())["skills"])
            raise OSError("simulated switch failure")

        with patch.object(install_diagram_skill, "_exchange_directories", side_effect=fail_switch):
            with self.assertRaisesRegex(OSError, "switch failure"):
                install_diagram_skill.synchronize(self.skills, [], [workspace], None, (str(self.repo), "v0.2.1"))
        self.assertTrue((local / "SKILL.md").is_file())
        self.assertEqual(record.read_bytes(), previous_record)
        self.assertEqual(lock.read_bytes(), original)
        self.assertEqual(lock.stat().st_mode & 0o777, 0o640)

    def test_only_legacy_diagram_lock_records_are_removed(self):
        self.release("0.2.0")
        project = self.root / "project"
        project.mkdir()
        project_lock = project / "skills-lock.json"
        unrelated = {"source": "ainiaa/skills-project-docs-diagram", "sourceType": "github"}
        project_lock.write_text(json.dumps({"skills": {NAME: unrelated}}))
        user_lock = self.skills.parent / ".skill-lock.json"
        user_lock.parent.mkdir(parents=True)
        user_lock.write_text(json.dumps({"skills": {NAME: {"source": "ainiaa/skills-project-docs", "sourceType": "github"}, "keep": unrelated}}))
        xdg_lock = self.root / "state/skills/.skill-lock.json"
        xdg_lock.parent.mkdir(parents=True)
        xdg_lock.write_bytes(user_lock.read_bytes())
        untouched = project_lock.read_bytes()
        result = self.install(cwd=project)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(project_lock.read_bytes(), untouched)
        self.assertEqual(json.loads(user_lock.read_bytes())["skills"], {"keep": unrelated})
        self.assertEqual(json.loads(xdg_lock.read_bytes())["skills"], {"keep": unrelated})

    def test_workspace_alias_of_user_skills_still_has_its_own_lock(self):
        self.release("0.2.0")
        self.assertEqual(self.install().returncode, 0)
        inode = self.target.stat().st_ino
        workspace = self.root / "project/.agents/skills"
        workspace.parent.mkdir(parents=True)
        workspace.symlink_to(self.skills, target_is_directory=True)
        lock = workspace.parent.parent / "skills-lock.json"
        lock.write_text(json.dumps({"skills": {NAME: {"source": "ainiaa/skills-project-docs"}}}))
        result = self.install(cwd=lock.parent)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(workspace.is_symlink())
        self.assertEqual(self.target.stat().st_ino, inode)
        self.assertNotIn(NAME, json.loads(lock.read_bytes())["skills"])

    def test_same_workspace_lock_is_updated_once_through_directory_aliases(self):
        self.release("0.2.0")
        project = self.root / "project"
        project.mkdir()
        alias = self.root / "workspace-alias"
        alias.symlink_to(project, target_is_directory=True)
        lock = project / "skills-lock.json"
        lock.write_text(json.dumps({"skills": {NAME: {"source": "ainiaa/skills-project-docs"}}}))
        result = self.install("--visible-root", str(alias / ".agents/skills"), cwd=project)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(NAME, json.loads(lock.read_bytes())["skills"])

    def test_local_lock_is_pruned_after_its_project_docs_checkout_drops_diagram(self):
        self.release("0.2.0")
        project = self.root / "project"
        project.mkdir()
        checkout = self.root / "source/skills/project-docs"
        checkout.mkdir(parents=True)
        (checkout / "SKILL.md").write_text("[README](https://github.com/ainiaa/skills-project-docs/blob/main/README.zh-CN.md)\n")
        lock = project / "skills-lock.json"
        lock.write_text(json.dumps({"skills": {NAME: {"source": "../source", "sourceType": "local"}}}))
        result = self.install(cwd=project)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(NAME, json.loads(lock.read_bytes())["skills"])

    def test_reinstall_repairs_a_missing_file_but_protects_other_edits(self):
        self.release("0.2.0")
        self.assertEqual(self.install().returncode, 0)
        script = self.target / ".bundle/scripts/render_native_diagram.py"
        script.unlink()
        repair = self.install()
        self.assertEqual(repair.returncode, 0, repair.stderr)
        self.assertTrue(script.is_file())
        script.unlink()
        custom = self.target / "my-guide.md"
        custom.write_text("my notes")
        self.release("0.2.1")
        self.assertNotEqual(self.install().returncode, 0)
        self.assertEqual(custom.read_text(), "my notes")
        self.assertFalse(script.exists())
        custom.unlink()
        self.assertEqual(self.install().returncode, 0)
        self.assertTrue(script.is_file())

    def test_matching_existing_copy_is_registered_without_replacing_it(self):
        self.release("0.2.0")
        shutil.copytree(self.repo / "skills" / NAME, self.target)
        inode = self.target.stat().st_ino
        reused = self.install()
        self.assertEqual(reused.returncode, 0, reused.stderr)
        self.assertEqual(self.target.stat().st_ino, inode)
        record = self.target / ".diagram-release.json"
        self.assertEqual(json.loads(record.read_bytes())["tag"], "v0.2.0")

    def test_locally_edited_workspace_copy_blocks_global_install_without_changes(self):
        self.release("0.2.0")
        project = self.root / "project"
        local = project / ".agents/skills" / NAME
        shutil.copytree(self.repo / "skills" / NAME, local)
        (local / "my-guide.md").write_text("my notes")
        refused = self.install(cwd=project)
        self.assertNotEqual(refused.returncode, 0, refused.stdout)
        self.assertEqual((local / "my-guide.md").read_text(), "my notes")
        self.assertFalse(self.target.exists())

    def test_diagram_guide_has_no_project_overview_dependency(self):
        for entry in ("SKILL.md", ".bundle/skills/project-docs-diagram/GUIDE.md"):
            self.assertNotIn("project-docs-overview", (ROOT / "skills" / NAME / entry).read_text())

    def test_legacy_project_copy_is_retired_and_saved_outside_the_skill_directory(self):
        self.release("0.2.0")
        visible = self.root / "old-project/.agents/skills"
        old = visible / NAME
        old.mkdir(parents=True)
        (old / "SKILL.md").write_text("[中文文档](https://github.com/ainiaa/skills-project-docs/blob/main/README.zh-CN.md)")
        (old / "local.md").write_text("preserve")
        migrated = self.install("--visible-root", str(visible))
        self.assertEqual(migrated.returncode, 0, migrated.stderr)
        self.assertFalse(old.exists())
        self.assertTrue(self.target.is_dir())
        backups = list((visible.parent / ".diagram-backups").glob(f"*/{NAME}/local.md"))
        self.assertEqual([file.read_text() for file in backups], ["preserve"])

    def test_standalone_first_migrates_a_legacy_project_checkout_link(self):
        self.release("0.2.0")
        source = self.root / "old-suite" / "skills" / NAME
        source.mkdir(parents=True)
        guide = source / "SKILL.md"
        guide.write_text("[中文文档](https://github.com/ainiaa/skills-project-docs/blob/main/README.zh-CN.md)")
        legacy = self.root / "home/.codex/skills" / NAME
        legacy.parent.mkdir(parents=True)
        legacy.symlink_to(source, target_is_directory=True)

        migrated = self.install()

        self.assertEqual(migrated.returncode, 0, migrated.stderr)
        self.assertFalse(legacy.is_symlink())
        self.assertTrue(guide.is_file())
        self.assertTrue(self.target.is_dir())
