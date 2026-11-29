# Releasing

A release is a git tag `vX.Y.Z`. Pushing the tag runs `.github/workflows/release.yml`, which checks the tree,
packages the patcher, builds the Windows `.exe`, and publishes a GitHub Release. The release body is that
version's section of `CHANGELOG.md`.

## Versioning

- [Semantic Versioning](https://semver.org/). The single source of truth is `tools/patcher/version.py`.
- Bump the **major** version when old patched ROMs or saved settings stop working, or when the patcher's
  inputs change incompatibly.
- Bump the **minor** version for new features: modes, maps, options, menus.
- Bump the **patch** version for fixes only.
- Between releases, `version.py` holds the next version with `-dev` (for example `1.1.0-dev`).
- The version appears in:
  - the patcher's window title and `patch.py --version`;
  - the first comment line of the ROM's `MPINFO` lump (`# Doom 64 Splitscreen patcher 1.0.0 (LIMEWAR)`);
  - `engine/manifest.json`.

## Why engine.bin is committed

The engine links the N64 SDK's libultra and RSP microcode. The SDK may not be put on a public CI runner, so CI
cannot build the engine. Each release therefore commits a locally built `tools/patcher/engine/engine.bin` plus
`manifest.json`.
- The manifest records `source_commit`.
- `scripts/release.py check` fails the release if `doom64/` differs between that commit and the tag, or if the
  engine was built from a dirty tree. The binary always matches the tagged source.

## Steps

1. Make sure `main` is clean and the AutoDrive tests pass.
2. Build the engine from a clean tree:

   ```
   cd doom64 && make -f Makefile.gcc clean && make -f Makefile.gcc -j8 && cd ..
   python tools/patcher/build_release.py
   ```

3. If the converter changed LIMEWAR, regenerate and check the pack-in:

   ```
   python tools/patcher/make_limewar_pack.py
   ```

4. Patch a ROM with the CLI and the window. Boot it with LIMEWAR on and off.
5. Write the patch notes under `## [Unreleased]` in `CHANGELOG.md` (Added / Changed / Fixed / Removed).
6. Bump the version and check:

   ```
   python scripts/release.py bump X.Y.Z
   python scripts/release.py check --tag vX.Y.Z
   ```

7. Commit, tag and push. Only do this once the release is approved:

   ```
   git commit -m "Release vX.Y.Z" -- CHANGELOG.md tools/patcher/version.py tools/patcher/engine
   git tag -a vX.Y.Z -m "vX.Y.Z"
   git push origin main vX.Y.Z
   ```

8. Watch the `release` workflow. The release gets:
   - `doom64-splitscreen-patcher-X.Y.Z.zip`
   - `doom64-splitscreen-patcher-X.Y.Z.exe`
9. Set `version.py` to the next `-dev` version and commit.

A failed workflow publishes nothing. Fix the problem, delete the tag (`git push origin :vX.Y.Z` and
`git tag -d vX.Y.Z`), and tag again.

## What a release may contain

- Code.
- `engine.bin`.
- `data/limewar_maps.wad`, the LIMEWAR level data by Vio.
- The mapconv tables (names only).
- Docs.

It never contains:
- ROMs, or Doom 64 or Doom 2 data;
- Brutal Doom 64 files;
- N64 SDK files;
- personal paths.

`scripts/package_patcher.py` and `scripts/release.py check` refuse to package or release such files.
