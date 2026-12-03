"""Fetch baseline inputs from mirrors without changing the upstream lock."""
import concurrent.futures
import hashlib
import json
import subprocess
from pathlib import Path

project = Path("Y2Linux")
cache = project / ".cache/apks"
cache.mkdir(parents=True, exist_ok=True)
lock = json.loads((project / "tools/build/connectivity-host.lock.json").read_text())


def fetch(item):
    target = cache / item["name"]
    staging = target.with_suffix(".partial")
    official = item["url"]
    mirror = official.replace("dl-cdn.alpinelinux.org/alpine", "mirrors.edge.kernel.org/alpine")
    second = official.replace("dl-cdn.alpinelinux.org", "dl-2.alpinelinux.org")
    for url in (mirror, official, second):
        print(f"Fetching {target.name} from {url}", flush=True)
        result = subprocess.run(
            ["curl", "-fsSL", "--max-time", "90", "--retry", "1", url, "-o", str(staging)]
        )
        if result.returncode != 0:
            continue
        if hashlib.sha256(staging.read_bytes()).hexdigest() != item["sha256"]:
            print(f"Checksum mismatch for {target.name} at {url}", flush=True)
            continue
        staging.replace(target)
        print(f"Verified pinned input: {target.name}", flush=True)
        return
    raise SystemExit(f"No mirror provided the pinned bytes for {target.name}")


with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    list(pool.map(fetch, lock["apk_packages"]))
