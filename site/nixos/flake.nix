{
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    vibenote.url = "github:avantiris/vibenote";
  };

  outputs = { nixpkgs, vibenote, ... }: {
    # "my-host" is your machine's networking.hostName.
    nixosConfigurations.my-host = nixpkgs.lib.nixosSystem {
      system = "x86_64-linux";
      modules = [
        ./configuration.nix
        {
          environment.systemPackages = [
            vibenote.packages.x86_64-linux.default
          ];
          # Vulkan drivers; most desktops have this on already.
          hardware.graphics.enable = true;
        }
      ];
    };
  };
}
