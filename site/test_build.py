"""Specification of the website build. All: `python3 -B -m unittest discover -s site`.
One: `python3 -B -m unittest discover -s site -k <part of the test's name>`."""

import copy
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser

import build

# GitHub's real answer for v0.1.0, cut to the fields the build reads.
RELEASES = json.loads((build.SITE / "testdata" / "releases.json").read_text())


def release(tag: str, **changes) -> dict:
    """v0.1.0's entry with another tag and the given fields replaced."""
    text = json.dumps(RELEASES[0]).replace("v0.1.0", tag)
    return {**json.loads(text), **changes}


class Links(HTMLParser):
    """Collects the ids and every href/src of a page."""

    def __init__(self, page: str):
        super().__init__()
        self.ids: set[str] = set()
        self.targets: list[str] = []
        self.feed(page)

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == "id":
                self.ids.add(value)
            if name in ("href", "src"):
                self.targets.append(value)


class ChoosingTheRelease(unittest.TestCase):
    def test_offers_the_newest_release(self):
        chosen = build.newest_downloadable([release("v0.2.0"), release("v0.1.0")])
        self.assertEqual(chosen.version, "0.2.0")
        self.assertEqual(
            chosen.appimage_url,
            "https://github.com/avantiris/vibenote/releases/download/v0.2.0/vibenote-v0.2.0-x86_64.AppImage",
        )

    def test_passes_over_drafts_prereleases_and_missing_or_unfinished_files(self):
        full = release("v0.2.0")["assets"]
        unfinished = copy.deepcopy(full)
        unfinished[0]["state"] = "starter"
        for case, changes in {
            "draft": {"draft": True},
            "prerelease": {"prerelease": True},
            "no files": {"assets": []},
            "no checksum": {"assets": full[:1]},
            "no AppImage": {"assets": full[1:]},
            "upload unfinished": {"assets": unfinished},
        }.items():
            with self.subTest(case):
                chosen = build.newest_downloadable([release("v0.2.0", **changes), release("v0.1.0")])
                self.assertEqual(chosen.version, "0.1.0")

    def test_fails_when_nothing_can_be_downloaded(self):
        for releases in ([], [release("v0.1.0", assets=[])]):
            with self.subTest(releases=len(releases)), self.assertRaisesRegex(build.SiteError, "none of the"):
                build.newest_downloadable(releases)

    def test_fails_without_a_sha256_digest(self):
        for digest in (None, "", "sha512:00", "sha256:xyz"):
            broken = release("v0.1.0")
            broken["assets"][0]["digest"] = digest
            with self.subTest(digest=digest), self.assertRaisesRegex(build.SiteError, "sha256 digest"):
                build.newest_downloadable([broken])


class Rendering(unittest.TestCase):
    def test_escapes_values(self):
        self.assertEqual(build.render("<p>{{a}}</p>", {"a": '<b>&"'}), "<p>&lt;b&gt;&amp;&quot;</p>")

    def test_rejects_an_unknown_placeholder(self):
        with self.assertRaisesRegex(build.SiteError, r"\{\{nope\}\}"):
            build.render("{{nope}}", {})


class BuiltSite(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.out = pathlib.Path(directory.name) / "new" / "_site"
        build.build(RELEASES, self.out)
        self.page = (self.out / "index.html").read_text()

    def test_every_local_link_leads_somewhere(self):
        links = Links(self.page)
        for target in links.targets:
            with self.subTest(target):
                if target.startswith("#"):
                    self.assertIn(target[1:], links.ids)
                elif not target.startswith("https://"):
                    # Relative, because GitHub Pages serves the site below /vibenote/.
                    self.assertFalse(target.startswith("/"), target)
                    self.assertTrue((self.out / target).exists(), target)

    def test_shows_download_and_checksum_of_the_release(self):
        appimage = RELEASES[0]["assets"][0]
        self.assertIn(f'href="{appimage["browser_download_url"]}"', self.page)
        self.assertIn(appimage["digest"].removeprefix("sha256:"), self.page)

    def test_screenshot_has_the_size_the_page_reserves(self):
        header = (self.out / "screenshot.png").read_bytes()[16:24]
        width, height = int.from_bytes(header[:4], "big"), int.from_bytes(header[4:], "big")
        reserved = re.search(r'src="screenshot.png" width="(\d+)" height="(\d+)"', self.page)
        self.assertEqual((width, height), (int(reserved[1]), int(reserved[2])))


class CommandLine(unittest.TestCase):
    def run_build(self, releases: list[dict]) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as directory:
            answer = pathlib.Path(directory) / "releases.json"
            answer.write_text(json.dumps(releases))
            command = [sys.executable, "-B", build.SITE / "build.py", "--releases", answer]
            command += ["--out", pathlib.Path(directory) / "_site"]
            return subprocess.run(command, capture_output=True, text=True, check=False)

    def test_builds_from_a_release_list(self):
        result = self.run_build(RELEASES)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertIn("offers vibenote-v0.1.0-x86_64.AppImage", result.stdout)

    def test_reports_a_missing_release_without_a_traceback(self):
        result = self.run_build([])
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "site: none of the 0 releases has an AppImage and its checksum\n")


if __name__ == "__main__":
    unittest.main()
