#!/usr/bin/env python3
"""Builds the website: `python3 site/build.py --releases releases.json --out _site`.

`releases.json` is GitHub's answer to `GET /repos/{owner}/{repo}/releases`. The page names the
newest release that can really be downloaded; version, size, checksum and links come from there,
so nobody edits the page for a release. Only the standard library: the workflow installs nothing.
"""

import argparse
import html
import json
import pathlib
import re
import shutil
import sys
from dataclasses import dataclass

SITE = pathlib.Path(__file__).resolve().parent
PLACEHOLDER = re.compile(r"\{\{(\w+)\}\}")


class SiteError(Exception):
    """The site cannot be built; the message says why."""


@dataclass(frozen=True)
class Release:
    """A release whose AppImage and checksum file are both uploaded."""

    version: str
    release_url: str
    appimage_name: str
    appimage_url: str
    appimage_size: str
    appimage_sha256: str
    checksum_url: str


def newest_downloadable(releases: list[dict]) -> Release:
    """The first (GitHub lists the newest first) published release with an AppImage.

    A release without one is passed over, not an error: its build may still be running or have
    failed, and the page must keep offering the last version that works.
    """
    for release in releases:
        if release["draft"] or release["prerelease"]:
            continue
        tag = release["tag_name"]
        # The names `.github/workflows/release.yml` gives the files.
        name = f"vibenote-{tag}-x86_64.AppImage"
        assets = {a["name"]: a for a in release["assets"] if a["state"] == "uploaded"}
        appimage, checksum = assets.get(name), assets.get(f"{name}.sha256")
        if appimage is None or checksum is None:
            continue
        digest = re.fullmatch(r"sha256:([0-9a-f]{64})", appimage.get("digest") or "")
        if digest is None:
            raise SiteError(f"{name}: expected a sha256 digest, got {appimage.get('digest')!r}")
        return Release(
            version=tag.removeprefix("v"),
            release_url=release["html_url"],
            appimage_name=name,
            appimage_url=appimage["browser_download_url"],
            appimage_size=f"{round(appimage['size'] / 1_000_000)} MB",
            appimage_sha256=digest[1],
            checksum_url=checksum["browser_download_url"],
        )
    raise SiteError(f"none of the {len(releases)} releases has an AppImage and its checksum")


def render(template: str, values: dict[str, str]) -> str:
    """Fills in every `{{name}}`, escaped for HTML; an unknown name is an error."""

    def value(match: re.Match) -> str:
        if match[1] not in values:
            raise SiteError(f"index.html uses the unknown placeholder {match[0]}")
        return html.escape(values[match[1]])

    return PLACEHOLDER.sub(value, template)


def build(releases: list[dict], out: pathlib.Path) -> Release:
    """Writes the site into `out` (created if missing) and returns the release it offers."""
    release = newest_downloadable(releases)
    nixos_flake = (SITE / "nixos" / "flake.nix").read_text().rstrip()
    page = render((SITE / "index.html").read_text(), {**vars(release), "nixos_flake": nixos_flake})
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page)
    for source in (
        SITE / "style.css",
        SITE / "screenshot.png",
        SITE.parent / "assets" / "icons" / "vibenote.svg",
    ):
        shutil.copyfile(source, out / source.name)
    return release


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the website.")
    parser.add_argument("--releases", type=pathlib.Path, required=True)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    args = parser.parse_args()
    try:
        release = build(json.loads(args.releases.read_text()), args.out)
    except SiteError as error:
        print(f"site: {error}", file=sys.stderr)
        return 1
    print(f"site: {args.out} offers {release.appimage_name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
