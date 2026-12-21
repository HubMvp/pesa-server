"""Run from repository root. Update mode is only for pesa-specs."""
import hashlib
from pathlib import Path
import sys

root = Path("contract") if Path("contract").is_dir() else Path(".")
paths = [Path("VERSION")]
for directory in ("examples", "schemas", "protocols"):
    paths.extend(sorted(p.relative_to(root) for p in (root/directory).rglob("*") if p.is_file() and p.suffix in {".json", ".md"}))
manifest = "".join(hashlib.sha256((root/p).read_bytes()).hexdigest()+"  "+p.as_posix()+chr(10) for p in paths)
lock = root/"SHA256SUMS"
if sys.argv[1:] == ["--update"] and root == Path("."):
    lock.write_text(manifest)
elif lock.read_text() != manifest:
    raise SystemExit("Contract mismatch. Refresh from reviewed pesa-specs version.")
if root != Path(".") and Path("contract.lock").read_text().strip() != hashlib.sha256(manifest.encode()).hexdigest():
    raise SystemExit("Wrong contract.lock")
print("Contract OK", (root/"VERSION").read_text().strip())
