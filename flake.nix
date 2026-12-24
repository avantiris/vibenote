{
  description = "vibenote: a fast, paper-like handwriting workspace for the Linux/Wayland desktop";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    nix-appimage = {
      url = "github:ralismark/nix-appimage";
      inputs.nixpkgs.follows = "nixpkgs";
    };
    # Builds the dependencies as a package of their own (nix/package.nix).
    crane.url = "github:ipetkov/crane";
  };

  outputs = {
    self,
    nixpkgs,
    nix-appimage,
    crane,
  }: let
    systems = [
      "x86_64-linux"
      "aarch64-linux"
    ];
    forAll = f: nixpkgs.lib.genAttrs systems (system: f system nixpkgs.legacyPackages.${system});
  in {
    packages = forAll (
      system: pkgs: let
        vibenote = pkgs.callPackage ./nix/package.nix {craneLib = crane.mkLib pkgs;};
      in {
        inherit vibenote;
        # The compiled dependencies alone; the release workflow keys its cache on them.
        inherit (vibenote) deps;
        default = vibenote;
        appimage = nix-appimage.lib.${system}.mkAppImage {
          program = pkgs.lib.getExe (pkgs.callPackage ./nix/appimage-wrapper.nix {inherit vibenote;});
          name = "vibenote-${vibenote.version}-${pkgs.stdenv.hostPlatform.uname.processor}.AppImage";
          squashfsArgs = [
            "-comp"
            "zstd"
            "-Xcompression-level"
            "19"
            "-b"
            "1M"
          ];
        };
      }
    );

    apps = forAll (
      system: pkgs: {
        default = {
          type = "app";
          program = nixpkgs.lib.getExe self.packages.${system}.vibenote;
        };
        cli = {
          type = "app";
          program = "${self.packages.${system}.vibenote}/bin/vibenote-cli";
        };
      }
    );

    # `nixpkgs.overlays = [ vibenote.overlays.default ];` then `pkgs.vibenote`.
    overlays.default = final: _prev: {
      vibenote = final.callPackage ./nix/package.nix {craneLib = crane.mkLib final;};
    };

    # The development shell (same as `shell.nix`).
    devShells = forAll (
      system: pkgs: {
        default = import ./shell.nix {inherit pkgs;};
      }
    );

    checks = forAll (
      system: pkgs:
        {
          vibenote = self.packages.${system}.vibenote;
          # The website's build (site/build.py).
          site = pkgs.runCommand "vibenote-site-tests" {nativeBuildInputs = [pkgs.python3];} ''
            mkdir -p assets/icons
            cp -r ${./site} site
            cp ${./assets/icons/vibenote.svg} assets/icons/vibenote.svg
            python3 -B -m unittest discover -s site
            touch $out
          '';
        }
        # The NixOS configuration the website shows has to evaluate and contain the app.
        // nixpkgs.lib.optionalAttrs (system == "x86_64-linux") {
          site-nixos-example = let
            example = (import ./site/nixos/flake.nix).outputs {
              inherit nixpkgs;
              vibenote = self;
            };
            host = example.nixosConfigurations.my-host;
          in
            assert builtins.elem self.packages.${system}.vibenote host.config.environment.systemPackages;
            # Forces the evaluation of the whole system without building it.
              pkgs.writeText "vibenote-site-nixos-example" (
                builtins.unsafeDiscardStringContext host.config.system.build.toplevel.drvPath
              );
        }
    );

    formatter = forAll (system: pkgs: pkgs.nixfmt);
  };
}
