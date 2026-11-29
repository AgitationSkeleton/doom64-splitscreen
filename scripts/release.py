#!/usr/bin/env python3
"""Release helper: version bump, changelog section, pre-tag checks. Never pushes; it prints the git commands.

  python scripts/release.py bump 1.0.0 [--date 2026-12-01]
        set tools/patcher/version.py to 1.0.0 and turn CHANGELOG.md's [Unreleased] section into
        [1.0.0] - date (a new empty [Unreleased] goes above it, and the compare links are updated)
  python scripts/release.py check [--tag v1.0.0] [--no-engine]
        what CI checks before it publishes (--no-engine: everything but the engine provenance; the check workflow
        on ordinary pushes uses it, since engine/ is only built and committed for a release):
          - the tag matches version.py, and the version is plain semver;
          - CHANGELOG.md has a non-empty section for the version;
          - engine/manifest.json says the engine was built from a commit whose doom64/ is identical to this one;
          - the LIMEWAR pack loads;
          - no forbidden files are tracked
  python scripts/release.py notes 1.0.0
        print that version's CHANGELOG section (the GitHub Release body)
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
VERSION_PY = os.path.join(ROOT, "tools", "patcher", "version.py")
VERSION_H = os.path.join(ROOT, "doom64", "d64ss_version.h")  # shown on the in-game Options screen
CHANGELOG = os.path.join(ROOT, "CHANGELOG.md")
MANIFEST = os.path.join(ROOT, "tools", "patcher", "engine", "manifest.json")
REPO_URL = "https://github.com/AgitationSkeleton/doom64-splitscreen"
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")

# tracked files that must never be in the public repository (game data, ROMs, third-party mod data, binaries)
FORBIDDEN = re.compile(r"\.(z64|v64|n64|wmd|wsd|wdd|pk3|pk7|ipk3|bps|ips|elf|sav|eep|mpk)$|(^|/)romdata/|(^|/)out/", re.I)
ALLOWED = {"tools/patcher/data/limewar_maps.wad", "tools/patcher/engine/engine.bin",
           # inherited from upstream DOOM64-RE (kept as upstream ships them)
           "doom64/WESSLIB.o", "doom64/Tools/nrdc.exe", "doom64/Tools/Doom64Extractor.zip",
           "doom64/Tools/Tool64_v1.11.zip"}
BINARY_EXT = re.compile(r"\.(wad|bin|o|exe|zip|7z|dll|png|jpg|gif)$", re.I)
PERSONAL = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+(?!you\b|<)")   # a user-profile path on a drive letter


def git(*args):
    return subprocess.check_output(["git"] + list(args), cwd=ROOT).decode()


def read_version():
    m = re.search(r'VERSION\s*=\s*"([^"]+)"', open(VERSION_PY).read())
    return m.group(1)


def changelog_section(text, version):
    m = re.search(r"^## \[%s\][^\n]*\n(.*?)(?=^## \[|^\[[^\]]+\]: |\Z)" % re.escape(version), text, re.M | re.S)
    return m.group(1).strip() if m else None


def cmd_bump(a):
    v = a.version.lstrip("v")
    if not SEMVER.match(v):
        raise SystemExit("not a semver version: %s" % v)
    text = open(CHANGELOG, encoding="utf-8").read()
    if re.search(r"^## \[%s\]" % re.escape(v), text, re.M):
        raise SystemExit("CHANGELOG.md already has [%s]" % v)
    body = changelog_section(text, "Unreleased")
    if not body:
        raise SystemExit("CHANGELOG.md's [Unreleased] section is empty: write the patch notes first")
    date = a.date or datetime.date.today().isoformat()
    text = re.sub(r"^## \[Unreleased\][^\n]*\n", "## [Unreleased]\n\n## [%s] - %s\n" % (v, date), text, count=1, flags=re.M)
    prev = re.findall(r"^## \[(\d+\.\d+\.\d+)\]", text, re.M)
    prev = [p for p in prev if p != v]
    links = "[Unreleased]: %s/compare/v%s...HEAD\n" % (REPO_URL, v)
    links += ("[%s]: %s/compare/v%s...v%s\n" % (v, REPO_URL, prev[0], v)) if prev else \
        ("[%s]: %s/releases/tag/v%s\n" % (v, REPO_URL, v))
    text = re.sub(r"^\[Unreleased\]: [^\n]*\n", links, text, count=1, flags=re.M) if re.search(r"^\[Unreleased\]: ", text, re.M) \
        else text.rstrip("\n") + "\n\n" + links
    open(CHANGELOG, "w", encoding="utf-8", newline="\n").write(text)
    src = open(VERSION_PY).read()
    open(VERSION_PY, "w", newline="\n").write(re.sub(r'VERSION\s*=\s*"[^"]+"', 'VERSION = "%s"' % v, src))
    hsrc = open(VERSION_H).read()
    open(VERSION_H, "w", newline="\n").write(re.sub(r'#define D64SS_VERSION "[^"]*"', '#define D64SS_VERSION "%s"' % v, hsrc))
    print("version.py, doom64/d64ss_version.h and CHANGELOG.md set to %s." % v)
    print("Rebuild the engine and run tools/patcher/build_release.py so the Options screen shows it. Next:")
    print("  python scripts/release.py check --tag v%s" % v)
    print('  git commit -m "Release v%s" -- CHANGELOG.md tools/patcher/version.py doom64/d64ss_version.h tools/patcher/engine' % v)
    print('  git tag -a v%s -m "v%s"' % (v, v))
    print("  git push origin main v%s        # the release workflow builds and publishes" % v)
    print('Afterwards set version.py to the next "X.Y.Z-dev".')


def cmd_notes(a):
    v = a.version.lstrip("v")
    body = changelog_section(open(CHANGELOG, encoding="utf-8").read(), v)
    if not body:
        raise SystemExit("no CHANGELOG.md section for %s" % v)
    print(body)


def cmd_check(a):
    problems = []
    v = read_version()
    mh = re.search(r'#define D64SS_VERSION "([^"]*)"', open(VERSION_H).read())
    if not mh or mh.group(1) != v:
        problems.append("doom64/d64ss_version.h (%s) does not match tools/patcher/version.py (%s)"
                        % (mh.group(1) if mh else "?", v))
    if a.tag:
        if a.tag.lstrip("v") != v or not a.tag.startswith("v"):
            problems.append("tag %s does not match tools/patcher/version.py (%s)" % (a.tag, v))
        if not SEMVER.match(v):
            problems.append("version %s is not a release version (X.Y.Z)" % v)
        if not changelog_section(open(CHANGELOG, encoding="utf-8").read(), v):
            problems.append("CHANGELOG.md has no section for %s" % v)
    # engine provenance
    if a.no_engine:
        pass
    elif not os.path.isfile(MANIFEST):
        problems.append("tools/patcher/engine/manifest.json is missing")
    else:
        man = json.load(open(MANIFEST))
        c = man.get("source_commit")
        if not c:
            problems.append("engine manifest has no source_commit (rebuild with tools/patcher/build_release.py)")
        elif man.get("source_dirty"):
            problems.append("engine was built from uncommitted doom64/ changes")
        else:
            try:
                git("cat-file", "-e", c + "^{commit}")
                if subprocess.call(["git", "diff", "--quiet", c, "HEAD", "--", "doom64"], cwd=ROOT) != 0:
                    problems.append("doom64/ changed since the engine was built (%s): rebuild engine.bin" % c[:10])
            except subprocess.CalledProcessError:
                problems.append("engine source commit %s is not in this repository" % c[:10])
    # pack-in
    sys.path.insert(0, os.path.join(ROOT, "tools", "patcher"))
    try:
        import patch
        patch.load_limewar_pack()
    except Exception as ex:
        problems.append("LIMEWAR pack: %s" % ex)
    # tracked content
    for f in git("ls-files", "-z").split("\0"):
        if not f or f in ALLOWED:
            continue
        if FORBIDDEN.search(f) or BINARY_EXT.search(f) and not f.startswith("docs/screenshots/"):
            problems.append("tracked file not allowed: %s" % f)
        elif not BINARY_EXT.search(f) and os.path.getsize(os.path.join(ROOT, f)) < 4 << 20:
            try:
                txt = open(os.path.join(ROOT, f), encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            m = PERSONAL.search(txt)
            if m:
                problems.append("personal path in %s: %r" % (f, m.group(0)))
    if problems:
        print("release check FAILED:\n  " + "\n  ".join(problems))
        sys.exit(1)
    print("release check OK (version %s)" % v)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("bump")
    b.add_argument("version")
    b.add_argument("--date")
    n = sub.add_parser("notes")
    n.add_argument("version")
    c = sub.add_parser("check")
    c.add_argument("--tag")
    c.add_argument("--no-engine", action="store_true")
    a = ap.parse_args()
    {"bump": cmd_bump, "notes": cmd_notes, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    main()
