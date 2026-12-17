{
  description = "Legible Sans, a sans-serif mixed from the Roboto family";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      forAllSystems = nixpkgs.lib.genAttrs nixpkgs.lib.systems.flakeExposed;
      mkPackage =
        pkgs:
        pkgs.stdenvNoCC.mkDerivation {
          pname = "legible-sans";
          version = "1.100";

          src = pkgs.lib.fileset.toSource {
            root = ./.;
            fileset = pkgs.lib.fileset.unions [
              (pkgs.lib.fileset.fileFilter (
                file: pkgs.lib.hasPrefix "LegibleSans-" file.name && file.hasExt "ttf"
              ) ./.)
              ./OFL.txt
            ];
          };

          installPhase = ''
            runHook preInstall
            install -Dm644 -t $out/share/fonts/truetype LegibleSans-*.ttf
            install -Dm644 -t $out/share/licenses/legible-sans OFL.txt
            runHook postInstall
          '';

          meta = {
            description = "Sans-serif mixed from Roboto, Roboto Semi-Condensed and Roboto Mono";
            homepage = "https://github.com/its-coughfee/legible-sans";
            license = pkgs.lib.licenses.ofl;
            platforms = pkgs.lib.platforms.all;
          };
        };
    in
    {
      packages = forAllSystems (system: rec {
        legible-sans = mkPackage nixpkgs.legacyPackages.${system};
        default = legible-sans;
      });

      overlays.default = final: _prev: { legible-sans = mkPackage final; };
    };
}
