# Stands in for the reader's own configuration.nix, so that the flake check `site-nixos-example`
# can evaluate the flake.nix beside it (the example shown on the website) as a whole system.
{
  boot.loader.grub.device = "nodev";
  fileSystems."/" = {
    device = "/dev/disk/by-label/nixos";
    fsType = "ext4";
  };
  system.stateVersion = "26.11";
}
