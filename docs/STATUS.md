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
- `release.yml` publishes a release together with its AppImage and checksum. v0.1.0 is published
  and starts; a build with a test version stamp passed outside GitHub.

- The owner decided on 2026-12-24 to release v0.2.0: no change in the app, the first release built
  with crane and the first under the AGPL.

## Not verified
- The deploy job of `pages` has not succeeded yet (its build job has).
- No complete green `cargo xtask ci` run on this tree (details: `plan/STATUS.md`, 2026-12-24).

## Next
1. Owner: Settings → Pages → Source: "GitHub Actions" in `avantiris/vibenote`. Until then every
   `pages` run fails at its deploy job; start it again by hand afterwards.
2. Check the site, then link it from the README.
3. Check that the v0.2.0 release has its AppImage and checksum, and that the AppImage starts.
