#!/usr/bin/env python3
"""Make the patcher release zip: dist/doom64-splitscreen-patcher-<version>.zip

  python scripts/package_patcher.py [--dist DIR]

Only git-tracked files go in, plus tools/patcher/engine/ (in case a local build is not committed yet). The zip
keeps the repository layout (tools/patcher, tools/romtools, tools/mapconv) so the scripts find each other, and
adds a double-clickable "Doom 64 Splitscreen Patcher.pyw" launcher at the top. A content check refuses
ROMs, game data, third-party mod data and big binaries, so a mistake fails the build instead of shipping.
"""
import argparse
import os
import re
import subprocess
import sys
import zipfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "patcher"))
from version import VERSION  # noqa: E402

INCLUDE = ["tools/patcher/patch.py", "tools/patcher/patcher_gui.py", "tools/patcher/version.py",
           "tools/patcher/README.md", "tools/patcher/data/limewar_maps.wad",
           "tools/romtools/d64rom.py", "tools/romtools/n64crc.py", "tools/romtools/wadpatch.py",
           "tools/mapconv/mapconv/", "tools/mapconv/data/", "tools/mapconv/README.md",
           "LICENSE", "CHANGELOG.md", "CONTRIBUTORS.md"]
ENGINE = ["tools/patcher/engine/engine.bin", "tools/patcher/engine/manifest.json"]
ALLOWED_BINARIES = {"tools/patcher/data/limewar_maps.wad", "tools/patcher/engine/engine.bin"}
FORBIDDEN = re.compile(r"\.(z64|v64|n64|rom|wad|wmd|wsd|wdd|pk3|pk7|ipk3|zip|7z|bps|ips|o|a|elf|exe|dll)$", re.I)
LAUNCHER = '''import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "patcher"))
import patcher_gui
sys.exit(patcher_gui.main([]))
'''


def tracked(paths):
    out = subprocess.check_output(["git", "ls-files", "-z", "--"] + paths, cwd=ROOT).decode().split("\0")
    return sorted(f for f in out if f and "__pycache__" not in f)


def audit(files):
    bad = []
    for f in files:
        size = os.path.getsize(os.path.join(ROOT, f))
        if f in ALLOWED_BINARIES:
            if size > 2 << 20:
                bad.append("%s is unexpectedly large (%d bytes)" % (f, size))
            continue
        if FORBIDDEN.search(f):
            bad.append("%s: file type not allowed in a release" % f)
        elif size > 1 << 20:
            bad.append("%s: over 1 MB" % f)
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dist", default=os.path.join(ROOT, "dist"))
    a = ap.parse_args()

    files = tracked(INCLUDE)
    for f in ENGINE:
        if not os.path.isfile(os.path.join(ROOT, f)):
            raise SystemExit("missing %s (build the engine and run tools/patcher/build_release.py)" % f)
        if f not in files:
            files.append(f)
    for f in ("tools/patcher/patch.py", "tools/patcher/data/limewar_maps.wad", "LICENSE"):
        if f not in files:
            raise SystemExit("%s is not tracked by git" % f)
    bad = audit(files)
    if bad:
        raise SystemExit("refusing to package:\n  " + "\n  ".join(bad))

    os.makedirs(a.dist, exist_ok=True)
    top = "doom64-splitscreen-patcher-%s" % VERSION
    out = os.path.join(a.dist, top + ".zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(os.path.join(ROOT, f), "%s/%s" % (top, f))
        z.writestr("%s/Doom 64 Splitscreen Patcher.pyw" % top, LAUNCHER)
        z.writestr("%s/README.md" % top, open(os.path.join(ROOT, "tools", "patcher", "README.md"),
                                              encoding="utf-8").read())
    print("wrote %s (%d files)" % (out, len(files) + 2))


if __name__ == "__main__":
    main()
