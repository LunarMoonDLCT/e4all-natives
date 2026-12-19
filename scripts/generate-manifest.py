#!/usr/bin/env python3
"""Write the native release manifest and checksum list.

All artifacts are produced by this repository's workflow. No upstream CDN
files are referenced and no prebuilt files are copied from other jars.
"""
import hashlib
import json
import os
from pathlib import Path

EXPECTED = {
    "windows-x64": "dll",
    "windows-aarch64": "dll",
    "linux-x64": "so",
    "linux-aarch64": "so",
    "macos-x64": "dylib",
    "macos-aarch64": "dylib",
    "android-arm64-v8a": "so",
}


def main():
    tag = os.environ.get("GITHUB_REF_NAME", "")
    configured_version = os.environ.get("NATIVE_VERSION", "")
    if configured_version.startswith("natives-"):
        configured_version = configured_version.removeprefix("natives-")
    version = configured_version or tag.removeprefix("natives-")
    repository = os.environ.get("GITHUB_REPOSITORY", "Synquox/e4all-natives")
    if not version:
        raise SystemExit("Set NATIVE_VERSION or run on a natives-<version> tag")
    if not tag:
        tag = f"natives-{version}"

    dist = Path("dist")
    dist.mkdir(exist_ok=True)
    prefix = f"e4all-native-{version}-"

    found = {}
    for path in sorted(dist.iterdir()):
        if not path.is_file() or not path.name.startswith(prefix):
            continue
        suffix = path.name[len(prefix):]
        if "." not in suffix:
            raise SystemExit(f"Invalid artifact name: {path.name}")
        platform, extension = suffix.rsplit(".", 1)
        if platform not in EXPECTED:
            raise SystemExit(f"Unexpected platform in artifact: {path.name}")
        if EXPECTED[platform] != extension:
            raise SystemExit(f"Unexpected extension for {platform}: {path.name}")
        if platform in found:
            raise SystemExit(f"Duplicate artifact for {platform}: {path.name}")
        data = path.read_bytes()
        found[platform] = {
            "platform": platform,
            "name": path.name,
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "url": f"https://github.com/{repository}/releases/download/{tag}/{path.name}",
        }

    missing = sorted(set(EXPECTED) - set(found))
    if missing:
        raise SystemExit("Missing artifacts: " + ", ".join(missing))

    manifest = {
        "nativeVersion": version,
        "tag": tag,
        "files": [found[platform] for platform in EXPECTED],
    }
    hashes = [f"version={version}"]
    for platform in EXPECTED:
        hashes.append(f"{platform}={found[platform]['sha256']}")

    (dist / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (dist / "native-hashes.properties").write_text("\n".join(hashes) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
