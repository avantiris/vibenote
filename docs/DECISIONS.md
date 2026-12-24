# Decisions

Packaging and website. Decisions about the app's stack are the ADRs in `docs/adr/`.

- **The site is built from GitHub's release list by a standard-library Python script.** Version,
  size, checksum and links cannot go stale, and the workflow installs nothing. Rejected: a static
  site generator (one page), and asking the API from the browser (rate limits, empty page without
  JavaScript).
- **`pages` runs after the `release` workflow (`workflow_run`), not on `release` events.** GitHub
  starts no workflows for releases made with the workflow token.
- **Releases without both files are passed over.** The page keeps offering the last version that
  can be downloaded.
- **The NixOS example uses `vibenote.packages`, not the overlay.** It builds with the nixpkgs this
  repository pins, the combination that is tested. The example is a file that a flake check
  evaluates.
