#!/usr/bin/env python3
"""Local-only archive verification. No networking or credentials."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import zipfile


def fingerprint(path):
    path = Path(path)
    size = path.stat().st_size
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    if path.stat().st_size != size:
        raise ValueError("File size changed during verification")
    return {"name": path.name, "bytes": size, "sha256": digest.hexdigest()}


def check_zip(path):
    """Read ZIP CRCs without extracting any paths."""
    with zipfile.ZipFile(path) as archive:
        bad_member = archive.testzip()
    if bad_member is not None:
        raise ValueError("ZIP integrity check failed")
    return "passed"


def create_manifest(paths):
    rows = [fingerprint(path) for path in paths]
    if len({row["name"] for row in rows}) != len(rows):
        raise ValueError("Duplicate archive filenames")
    return {"schema": 1, "files": rows}


def verify_manifest(manifest, directory):
    if not isinstance(manifest, dict) or manifest.get("schema") != 1 or not isinstance(manifest.get("files"), list) or not manifest["files"]:
        raise ValueError("Invalid or empty manifest")
    seen = set()
    for expected in manifest["files"]:
        if not isinstance(expected, dict):
            raise ValueError("Invalid manifest record")
        name = expected["name"]
        if not isinstance(name, str) or not name or name in {".", ".."} or "/" in name or "\\" in name or ":" in name or name in seen:
            raise ValueError("Invalid or duplicate filename in manifest")
        seen.add(name)
        candidate = Path(directory) / name
        if candidate.is_symlink():
            raise ValueError("Refusing to follow symlink")
        actual = fingerprint(candidate)
        if actual != expected:
            raise ValueError(f"Mismatch: {name}")
    return len(seen)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    hash_cmd = commands.add_parser("hash")
    hash_cmd.add_argument("file")
    zip_cmd = commands.add_parser("check-zip", help="Check original, unencrypted ZIP")
    zip_cmd.add_argument("file")
    manifest_cmd = commands.add_parser("manifest", help="Print private JSON manifest to stdout")
    manifest_cmd.add_argument("files", nargs="+")
    verify_cmd = commands.add_parser("verify")
    verify_cmd.add_argument("manifest")
    verify_cmd.add_argument("directory")
    args = p.parse_args(argv)
    try:
        if args.command == "hash":
            print(json.dumps(fingerprint(args.file), indent=2))
        elif args.command == "check-zip":
            print("ZIP CRC check:", check_zip(args.file))
        elif args.command == "manifest":
            print(json.dumps(create_manifest(args.files), indent=2))
        else:
            manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8-sig"))
            count = verify_manifest(manifest, args.directory)
            print(f"PASS: {count} file(s) match manifest. Test extraction separately.")
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, zipfile.BadZipFile, NotImplementedError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
