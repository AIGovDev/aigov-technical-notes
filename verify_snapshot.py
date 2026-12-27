#!/usr/bin/env python3
"""Read-only preflight for the AIGov Core b5c898ec research snapshot."""
import argparse, hashlib, json, re, sys, tarfile
from pathlib import Path, PurePosixPath

PIN = "7739cb1479321c46a2e917a70e7c5353dde493d4fcdf0b4b587405719fbead2f"
LIMIT = 64 * 1024 * 1024

def digest(file):
    h = hashlib.sha256()
    for chunk in iter(lambda: file.read(65536), b""):
        h.update(chunk)
    return h.hexdigest()

def normalize(name):
    if name.startswith("/") or "\\" in name:
        raise ValueError(f"unsafe archive name: {name!r}")
    p = PurePosixPath(name)
    if ".." in p.parts:
        raise ValueError(f"unsafe archive name: {name!r}")
    return str(p)

def verify(archive, expected=PIN):
    with archive.open("rb") as f:
        actual = digest(f)
        if actual != expected:
            raise ValueError("archive SHA-256 differs from trusted pin")
        f.seek(0)
        files, paths, total = {}, set(), 0
        with tarfile.open(fileobj=f, mode="r:gz") as tar:
            for m in tar:
                name = normalize(m.name)
                if name in paths:
                    raise ValueError(f"duplicate archive path: {name}")
                paths.add(name)
                if m.isdir():
                    continue
                if not m.isfile():
                    raise ValueError(f"non-regular archive member: {name}")
                total += m.size
                if total > LIMIT:
                    raise ValueError("archive expanded size exceeds preflight cap")
                with tar.extractfile(m) as member:
                    files[name] = digest(member)
                    if name == "SHA256SUMS":
                        member.seek(0)
                        manifest = member.read().decode("utf-8")
            if "SHA256SUMS" not in files:
                raise ValueError("SHA256SUMS missing")
            declared = {}
            for line in manifest.splitlines():
                match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
                if not match:
                    raise ValueError("invalid SHA256SUMS line")
                name = normalize(match[2])
                if name in declared or name == "SHA256SUMS":
                    raise ValueError("duplicate or self-referential manifest entry")
                declared[name] = match[1]
            observed = {k:v for k,v in files.items() if k != "SHA256SUMS"}
            missing = sorted(declared.keys() - observed.keys())
            extra = sorted(observed.keys() - declared.keys())
            changed = sorted(k for k in declared.keys() & observed.keys()
                             if declared[k] != observed[k])
            if missing or extra or changed:
                raise ValueError(f"manifest mismatch: missing={missing}, extra={extra}, changed={changed}")
    return {"archive_sha256": actual, "verified_payload_files":len(observed),
            "uncompressed_payload_bytes":total,"status":"PASS",
            "scope":"integrity only; no code execution or signature verification"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(verify(args.archive),sort_keys=True))
    except (OSError, tarfile.TarError, UnicodeError, ValueError) as error:
        print(f"FAIL: {error}",file=sys.stderr)
        return 1
    return 0
if __name__ == "__main__":
    sys.exit(main())
