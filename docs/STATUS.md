# Status

Current state of packaging, releases and the website. The app's milestones, open owner actions and
history are in `plan/STATUS.md`; requirement status is in `docs/parity.md`.

## Commands
- Everything for the app: `cargo xtask ci` (needs a GPU: `work_per_frame_is_bounded` fails with
  lavapipe; the timing requirements fail on slow machines).
- Site tests: `python3 -B -m unittest discover -s site`; one test: add `-k <part of its name>`.
- Site and its NixOS example in Nix: `nix build .#checks.x86_64-linux.site
  .#checks.x86_64-linux.site-nixos-example`.
- Build the site: see README, "Build".

## Done
- `site/` and `.github/workflows/pages.yml`: website with NixOS and AppImage instructions, filled
  in from the newest release that has its files.
- `release.yml` publishes a release together with its AppImage and checksum. v0.2.0 (2026-12-24) is
  the first release built with crane and the first under the AGPL; the app is that of v0.1.0. Its
  published AppImage matches the checksum and opens its window (headless Sway, lavapipe).

## Not verified
- No complete green `cargo xtask ci` run on this tree (details: `plan/STATUS.md`, 2026-12-24).

## Next
1. Owner: Settings → Pages → Source is still "Deploy from a branch", so GitHub puts the rendered
   README at https://avantiris.github.io/vibenote/ after every push; the `pages` workflow then
   replaces it with the site. Set it to "GitHub Actions" to end that.
2. Afterwards remove "pages build and deployment" from the triggers in `pages.yml`.
