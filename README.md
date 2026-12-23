# e4all native libraries

This repository builds and publishes the native libraries used by e4all. Pushing a tag named `natives-<version>` builds every platform from pinned source and publishes one release containing all libraries, `manifest.json`, and `native-hashes.properties`.

The native JNI libraries are built with Rust release LTO (`lto = "fat"`, `codegen-units = 1`) and stripped symbols:

- Windows x64 and ARM64 (`windows-x64`, `windows-aarch64`)
- Linux x64 and ARM64 (`linux-x64`, `linux-aarch64`)
- macOS x64 and ARM64 (`macos-x64`, `macos-aarch64`)
- Android ARM64 (`android-arm64-v8a`, Bionic, NDK r27b, API 21)

All targets are compiled from the pinned `iroh-java` source commit in the workflow (`IROH_JAVA_REF`). Android is compiled from source with the Android NDK and the `aarch64-linux-android` Rust target. No prebuilt binaries are extracted from other jars and no e4mc CDN files are referenced.

The release tag and source commit are the inputs for reproducible bundling in the mod build: the mod pins the release version and verifies every downloaded build-time artifact against the published SHA-256 hashes before packing it into the mod jar.

