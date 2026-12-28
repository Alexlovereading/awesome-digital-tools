"""End-to-end lifecycle test in an isolated ADT_ROOT.

submit (issue form) → listing file → validation → exports → generated Markdown → site →
MCP query → feed → changelog. Also checks that invalid submissions are rejected without
writing anything, and that a duplicate domain fails validation.

Nothing is written to the repository's own data directory: every step uses a temporary
ADT_ROOT and a temporary git repository.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"

VALID_ISSUE = """### Tool name
Lifecycle Test Notes

### Website URL
https://lifecycle-test-notes.example.org

### One-sentence description
A local-first Markdown notes application with a web reader and an official CLI for fast search.

### Primary category
cli-tools

### Are you the maintainer or affiliated with this tool?
Yes, I maintain it

### Repository URL
https://github.com/lifecycle-test/notes

### Documentation URL
https://lifecycle-test-notes.example.org/docs

### Pricing model
open_source

### Licence
MIT

### Is the source code open source?
Yes

### Can it be self-hosted?
Yes

### Can it be used without an account?
Yes

### Does it have an API?
No

### Does it have a command-line interface?
Yes

### Does it have an MCP server?
No

### Supported platforms
- [x] Linux
- [x] macOS
- [x] CLI

### Limitations
No mobile application yet
Search is single-file only

### Your name or GitHub handle
@test-contributor

### Confirmation
- [x] The facts above are accurate to the best of my knowledge, and I can point to a source for them.
- [x] This is not malware, a scam, a phishing site, or a copy of an existing listing.
"""

INVALID_ISSUE = VALID_ISSUE.replace("### Primary category\ncli-tools", "### Primary category\nnot-a-real-category")


def scaffold(dst: Path) -> None:
    for name in ("schema", "docs", "collections", "comparisons"):
        shutil.copytree(ROOT / name, dst / name)
    for name in ("CONTRIBUTING.md", "AGENTS.md"):
        shutil.copy(ROOT / name, dst / name)
    (dst / "data" / "tools").mkdir(parents=True)
    for name in ("categories.json", "taxonomy.json", "duplicates-allowlist.json"):
        shutil.copy(ROOT / "data" / name, dst / "data" / name)
    for p in sorted((ROOT / "data" / "tools").glob("*.json"))[:3]:
        shutil.copy(p, dst / "data" / "tools" / p.name)
    (dst / "website").mkdir()
    shutil.copytree(ROOT / "website" / "assets", dst / "website" / "assets")
    (dst / "assets").mkdir()
    if (ROOT / "assets" / "badge.svg").exists():
        shutil.copy(ROOT / "assets" / "badge.svg", dst / "assets" / "badge.svg")


class TestLifecycle(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory(prefix="adt-lifecycle-")
        cls.root = Path(cls._tmp.name)
        scaffold(cls.root)
        cls.env = dict(os.environ, ADT_ROOT=str(cls.root), PYTHONPATH=str(SCRIPTS), ADT_BASE_URL="https://example.org/adt")
        issue = cls.root / "issue.md"
        issue.write_text(VALID_ISSUE, encoding="utf-8")
        cls.issue = issue
        cls.add = cls.run_script("issue_to_entry.py", "--body", str(issue), "--author", "test-contributor",
                                 "--out", str(cls.root / "data" / "tools"))
        # Build downstream artefacts once so each test can run on its own (unittest order is not guaranteed).
        for script in ("export.py", "generate.py", "build_site.py"):
            cls.run_script(script)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    @classmethod
    def run_script(cls, name: str, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPTS / name), *args], cwd=str(cwd or cls.root),
                              env=cls.env, capture_output=True, text=True)

    def test_00_submission_creates_one_listing(self):
        self.assertEqual(self.add.returncode, 0, self.add.stderr + self.add.stdout)
        made = [p for p in (self.root / "data" / "tools").glob("*.json") if "lifecycle" in p.name]
        self.assertEqual(len(made), 1, [p.name for p in (self.root / "data" / "tools").glob("*.json")])
        tool = json.loads(made[0].read_text())
        self.assertEqual(tool["website"], "https://lifecycle-test-notes.example.org")
        self.assertTrue(tool["open_source"])
        self.assertTrue(tool["maintainer_affiliation"])
        self.assertEqual(tool["verification"]["status"], "maintainer_submitted")
        self.assertTrue(tool["maintainer_affiliation"])
        self.assertEqual(tool["submitted_by"], "test-contributor")

    def test_01_invalid_submission_is_rejected_without_writing(self):
        bad = self.root / "bad.md"
        bad.write_text(INVALID_ISSUE, encoding="utf-8")
        before = {p.name for p in (self.root / "data" / "tools").glob("*.json")}
        res = self.run_script("issue_to_entry.py", "--body", str(bad), "--author", "test-contributor",
                              "--out", str(self.root / "data" / "tools"))
        self.assertNotEqual(res.returncode, 0, res.stdout)
        after = {p.name for p in (self.root / "data" / "tools").glob("*.json")}
        self.assertEqual(before, after)

    def test_02_validation_passes_after_merge(self):
        res = self.run_script("validate.py", "--quiet")
        self.assertEqual(res.returncode, 0, res.stdout[-2000:])

    def test_03_duplicate_domain_fails_validation(self):
        src = next((self.root / "data" / "tools").glob("*lifecycle*.json"))
        dup = json.loads(src.read_text())
        dup["id"] = "lifecycle-test-notes-dup"
        dup["name"] = "Lifecycle Test Notes Dup"
        dup["repository"] = "https://github.com/lifecycle-test/other-repo"
        dup_path = self.root / "data" / "tools" / "lifecycle-test-notes-dup.json"
        dup_path.write_text(json.dumps(dup))
        try:
            res = self.run_script("validate.py")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("duplicate.domain", res.stdout)
        finally:
            dup_path.unlink()

    def test_04_exports_regenerate(self):
        res = self.run_script("export.py")
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads((self.root / "exports" / "tools.json").read_text())
        ids = [t["id"] for t in data["tools"]]
        self.assertIn("lifecycle-test-notes", ids)
        jsonl = (self.root / "exports" / "tools.jsonl").read_text().strip().splitlines()
        self.assertEqual(len(jsonl), len(ids))
        csv_text = (self.root / "exports" / "tools.csv").read_text()
        self.assertIn("lifecycle-test-notes", csv_text)

    def test_05_generated_markdown_and_llms(self):
        res = self.run_script("generate.py")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("Lifecycle Test Notes", (self.root / "llms-full.txt").read_text())
        self.assertIn("Lifecycle Test Notes", (self.root / "llms-full.txt").read_text())
        self.assertIn("Lifecycle Test Notes", (self.root / "AGENTS.md").read_text() + (self.root / "llms.txt").read_text() + (self.root / "CATALOG.md").read_text() + (self.root / "README.md").read_text())

    def test_06_website_builds_and_includes_listing(self):
        res = self.run_script("build_site.py")
        self.assertEqual(res.returncode, 0, res.stderr)
        page = self.root / "website" / "tools" / "lifecycle-test-notes.html"
        self.assertTrue(page.exists())
        html = page.read_text()
        self.assertIn("Lifecycle Test Notes", html)
        self.assertIn("Maintainer-submitted", html)
        self.assertIn("maintainer", html.lower())
        feed = (self.root / "website" / "feed.xml").read_text()
        self.assertIn("lifecycle-test-notes.html", feed)
        self.assertIn("Lifecycle Test Notes", (self.root / "website" / "llms-full.txt").read_text())
        sitemap = (self.root / "website" / "sitemap.xml").read_text()
        self.assertIn("tools/lifecycle-test-notes.html", sitemap)

    def test_07_mcp_serves_the_new_tool(self):
        msg = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": "get_tool", "arguments": {"id": "lifecycle-test-notes"}}}
        proc = subprocess.run([sys.executable, str(ROOT / "mcp-server" / "server.py")],
                              input=json.dumps(msg) + "\n", capture_output=True, text=True, env=self.env, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(json.loads(proc.stdout.strip().splitlines()[-1])["result"]["content"][0]["text"])
        record = payload.get("tool", payload)
        self.assertEqual(record["id"], "lifecycle-test-notes")
        msg = {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
               "params": {"name": "search_tools", "arguments": {"query": "lifecycle test notes", "limit": 5}}}
        proc = subprocess.run([sys.executable, str(ROOT / "mcp-server" / "server.py")],
                              input=json.dumps(msg) + "\n", capture_output=True, text=True, env=self.env, timeout=60)
        ids = [r["id"] for r in json.loads(json.loads(proc.stdout.strip().splitlines()[-1])["result"]["content"][0]["text"])["results"]]
        self.assertIn("lifecycle-test-notes", ids)

    def test_08_changelog_lists_the_merge(self):
        git = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.org", "-c", "init.defaultBranch=main"]
        subprocess.run(git + ["init", "-q"], cwd=self.root, check=True)
        subprocess.run(git + ["add", "-A"], cwd=self.root, check=True)
        subprocess.run(git + ["commit", "-q", "-m", "feat: lifecycle test listing"], cwd=self.root, check=True)
        res = subprocess.run([sys.executable, str(SCRIPTS / "changelog.py")], cwd=self.root, env=self.env,
                             capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        text = (self.root / "CHANGELOG.md").read_text()
        self.assertIn("feat: lifecycle test listing", text)
        self.assertIn("lifecycle-test-notes", text)

    def test_09_repo_data_untouched(self):
        self.assertFalse((ROOT / "data" / "tools" / "lifecycle-test-notes.json").exists())
        self.assertFalse((ROOT / "data" / "tools" / "lifecycle-test-notes-dup.json").exists())


if __name__ == "__main__":
    unittest.main()
