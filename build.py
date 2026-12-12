"""Package Cargo's SQLCipher and OpenSSL static build outputs."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

target = sys.argv[1]
if target not in {
    "aarch64-apple-darwin",
    "aarch64-pc-windows-msvc",
    "x86_64-pc-windows-msvc",
    "aarch64-unknown-linux-gnu",
    "x86_64-unknown-linux-gnu",
}:
    raise SystemExit(f"Unsupported target: {target}")

cargo = ["cargo", f"+1.100.0-{target}"]
metadata = json.loads(subprocess.check_output([*cargo, "metadata", "--locked", "--format-version=1"]))
packages = {package["name"]: package for package in metadata["packages"]}
names = {"libsqlite3-sys", "openssl-sys"}
ids = {packages[name]["id"]: name for name in names}
outputs = {}
with subprocess.Popen(
    [*cargo, "build", "--locked", "--release", "--target", target, "--message-format=json"],
    stdout=subprocess.PIPE,
    text=True,
    encoding="utf-8",
) as process:
    for line in process.stdout:
        message = json.loads(line)
        if message["reason"] == "build-script-executed" and message["package_id"] in ids:
            outputs[ids[message["package_id"]]] = Path(message["out_dir"])
        if message["reason"] == "compiler-message" and message["message"]["rendered"]:
            print(message["message"]["rendered"], file=sys.stderr, end="")
    if process.wait():
        raise SystemExit(process.returncode)

cipher_package = packages["sqlcipher-src"]
openssl_package = packages["openssl-src"]
cipher_source = Path(cipher_package["manifest_path"]).parent / "sqlcipher"
openssl_source = Path(openssl_package["manifest_path"]).parent / "openssl"
openssl_install = outputs["openssl-sys"] / "openssl-build" / "install"
windows = target.endswith("msvc")
cipher_library = "sqlcipher.lib" if windows else "libsqlcipher.a"
openssl_libraries = ["libssl.lib", "libcrypto.lib"] if windows else ["libssl.a", "libcrypto.a"]
artifacts = Path("artifacts")
artifacts.mkdir(exist_ok=True)
archive = artifacts / f"sqlcipher-{target}.tar.gz"

with tempfile.TemporaryDirectory() as directory:
    bundle = Path(directory)
    for subdir in ("lib", "include", "openssl/lib", "licenses"):
        (bundle / subdir).mkdir(parents=True)
    shutil.copy2(outputs["libsqlite3-sys"] / cipher_library, bundle / "lib")
    for name in ("sqlite3.h", "sqlite3ext.h"):
        shutil.copy2(cipher_source / name, bundle / "include")
    for name in openssl_libraries:
        shutil.copy2(openssl_install / "lib" / name, bundle / "openssl" / "lib")
    shutil.copytree(openssl_install / "include", bundle / "openssl" / "include")
    shutil.copy2(cipher_source / "LICENSE-sqlcipher", bundle / "licenses")
    shutil.copy2(openssl_source / "LICENSE.txt", bundle / "licenses" / "OpenSSL-LICENSE.txt")
    manifest = {
        "target": target,
        "sqlcipherSource": cipher_package["version"],
        "opensslSource": openssl_package["version"],
        "linkage": "static",
    }
    (bundle / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    with tarfile.open(archive, "w:gz") as destination:
        for path in sorted(bundle.iterdir()):
            destination.add(path, arcname=path.name)

digest = hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix(".gz.sha256").write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
print(archive, digest)
