<p align="center"><img src="assets/icons/vibenote.svg" width="128" alt="vibenote"></p>

# vibenote

Simple and fast personal note taking app for wayland (and the result of my experiments with multi stage LLM harness construction).

Linux on x86-64 with Wayland, Vulkan and PipeWire.

> [!WARNING]
> Application was cleanroom implemented by LLMs (in Rust); if you are interested in my work read the spec / guardrails not the code.

Website: <https://avantiris.github.io/vibenote/>

## Get it

- **AppImage**: download `vibenote-v<version>-x86_64.AppImage` from the
  [releases](https://github.com/avantiris/vibenote/releases/latest), make
  it executable, run it. For AMD and Intel graphics (Mesa's Vulkan drivers
  are inside, with lavapipe on the CPU as a fallback); NVIDIA's proprietary
  driver is not used from inside it, there use Nix.
- **Nix**: `nix run github:avantiris/vibenote`, or add
  `packages.x86_64-linux.default` of this flake to your profile (launcher
  entry and icon included). There is an overlay too
  (`nixpkgs.overlays = [ vibenote.overlays.default ];`, then `pkgs.vibenote`).
  GPU drivers come from the system (`hardware.graphics.enable = true;` on NixOS).

On its first start the AppImage adds itself to your app launcher (a desktop
entry and icons in `~/.local/share`), and updates that entry when you move
the file. Run any other way, Settings → "Add to app launcher" or
`vibenote --install-desktop-entry` does the same.

The AppImage needs unprivileged user namespaces; on Ubuntu 24.04 and later
these are restricted by AppArmor
(`sudo sysctl kernel.apparmor_restrict_unprivileged_userns=0`, or an
AppArmor profile for the AppImage).

The Nix package contains `vibenote` (the app), `vibenote-cli` (headless
commands, backup and restore) and the sandboxed PDF worker.

## Build

```
nix build              # the program, in ./result
nix build .#appimage   # the AppImage
nix develop            # a shell with the toolchain: cargo run -p vibenote, cargo xtask ci
```

A push to `main` makes a release when its commits call for one
([conventional commits](https://www.conventionalcommits.org): `fix:` or
`perf:` a patch, `feat:` a minor, `feat!:` a major version; `docs:`,
`chore:`, `ci:`, `refactor:`, `test:` none). The `release` workflow tags
the version (`tools/release/next-version.py`), builds the AppImage with
Nix and publishes it with the changelog and its sha256. Running the
workflow by hand with a tag rebuilds that release's AppImage.

The website is in `site/`; the `pages` workflow publishes it on GitHub Pages
when it changes and after each release, whose version, size and checksum it
shows. It needs Settings → Pages → Source set to "GitHub Actions".

```
python3 -B -m unittest discover -s site   # its tests
gh api repos/avantiris/vibenote/releases > /tmp/releases.json
python3 -B site/build.py --releases /tmp/releases.json --out /tmp/vibenote-site
```

## Licence

Copyright (C) 2026 Avantiris Association.

Free software under the GNU Affero General Public License, version 3: see
[LICENSE](LICENSE). It comes without any warranty. What ships with it
(fonts, models, pdfium) is listed in [ATTRIBUTION.md](ATTRIBUTION.md).
