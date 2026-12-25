"""Prepare HaGeZi lists for size-limited importers. GPL-3.0."""
import hashlib
import ipaddress
import json
import re
import sys
import time
from http.client import IncompleteRead
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SHA = sys.argv[1]
if not re.fullmatch("[0-9a-f]{40}", SHA):
    raise ValueError("Expected a full upstream revision")
BASE = f"https://raw.githubusercontent.com/hagezi/dns-blocklists/{SHA}/"
LICENSE = "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986"
NATIVE = "amazon apple huawei winoffice samsung tiktok tiktok.extended lgwebos roku vivo oppo-realme xiaomi"
KEYS = ["pro.mini", "tif.mini", "hoster", "dyndns", "ipv4"] + ["native." + x for x in NATIVE.split()]
LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
DOMAIN = re.compile(rf"(?:{LABEL}\.)+{LABEL}")
OUT = Path("feeds")
INDEX = OUT / "manifest.json"
previous = json.loads(INDEX.read_bytes()) if INDEX.exists() else {}
files = {}
records = {}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fetch(path):
    if len(sys.argv) == 3:
        return (Path(sys.argv[2]) / path).read_bytes()
    url = BASE + path
    delays = (5, 15, 30)
    for attempt in range(len(delays) + 1):
        try:
            request = Request(url, headers={"User-Agent": "blocklist-feed-builder/1"})
            with urlopen(request, timeout=40) as response:
                if response.status != 200 or response.geturl() != url:
                    raise ValueError("Unexpected upstream response")
                data = response.read(16_000_001)
                if not 0 < len(data) <= 16_000_000:
                    raise ValueError("Invalid download size")
                if response.headers.get("Content-Length") is not None:
                    if len(data) != int(response.headers["Content-Length"]):
                        raise IncompleteRead(data)
                return data
        except HTTPError as exc:
            exc.close()
            if exc.code not in (408, 429, 500, 502, 503, 504) or attempt == len(delays):
                raise
            reason = f"HTTP {exc.code}"
            retry_after = exc.headers.get("Retry-After", "0").strip()
            if not retry_after.isdecimal() or int(retry_after) > 60:
                raise
            delay = max(delays[attempt], int(retry_after))
        except (URLError, TimeoutError, ConnectionError, IncompleteRead) as exc:
            if attempt == len(delays):
                raise
            reason = type(exc).__name__
            delay = delays[attempt]
        print(f"{path} download failed ({reason}). Retry {attempt + 1}/3 in {delay}s.", flush=True)
        time.sleep(delay)


def require(test, reason):
    if not test:
        raise ValueError(reason)


def prepare(key):
    ip = key == "ipv4"
    split = key.endswith(".mini")
    path = "ips/tif.txt" if ip else f"wildcard/{key}-onlydomains.txt"
    raw = fetch(path)
    lines = raw.decode("utf-8").splitlines()
    comments = [x for x in lines if x.startswith("#")]
    data = [x for x in lines if x and not x.startswith("#")]
    count = len(data)
    require(0 < count == len(set(data)), key + " missing or duplicate entries")
    if ip:
        require(count > 10000 and not comments and all(str(ipaddress.IPv4Address(x)) == x for x in data), key)
    else:
        header = dict(x[2:].split(": ", 1) for x in comments if ": " in x)
        require(int(header["Number of entries"]) == count and "HaGeZi" in header["Title"], key)
        require(all(len(x) <= 253 and DOMAIN.fullmatch(x) and not x.split(".")[-1].isdigit() for x in data), key)
    if split:
        require(count > 80000, key + " unexpected source size")
    old = previous.get("sources", {}).get(key, {})
    require(count >= 0.8 * old.get("count", 0), key + " shrank by over 20%")
    info = {"source": path, "count": count, "sha256": digest(raw)}
    if not ip:
        info["version"] = header["Version"]
        require(re.fullmatch(r"\d+(?:\.\d+)+", info["version"]), key)
        if "version" in old:
            require(list(map(int, info["version"].split("."))) >= list(map(int, old["version"].split("."))), key)
    records[key] = info
    parts = [[], []] if split else [[]]
    for item in data:
        group = hashlib.sha256(item.encode()).digest()[0] >> 7 if split else 0
        parts[group].append(item)
    require(sorted(sum(parts, [])) == sorted(data), key + " split mismatch")
    for i, part in enumerate(parts, 1):
        require(0 < len(part) <= 100000, key + " exceeds list capacity")
        name = "tif-ipv4" if ip else key.replace(".", "-")
        payload = raw
        if split:
            name += f"-{i}"
            notice = [x for x in comments if not x.startswith("# Number of entries:")]
            notice += [f"# Partition {i}/2 by SHA-256, sorted. HaGeZi source dated {header['Last modified']}.",
                       "# First partitioned 2026-12-14. GPL-3.0. See LICENSE. No warranty.",
                       f"# Number of entries: {len(part)}"]
            payload = ("\n".join(notice + sorted(part)) + "\n").encode()
        files[name + ".txt"] = payload
        print(name, len(part))


COMBINED_KEYS = {"hoster", "dyndns"} | {"native." + name for name in NATIVE.split()}
EXPECTED_FILES = set("combined.txt dyndns.txt hoster.txt native-amazon.txt native-apple.txt native-huawei.txt native-lgwebos.txt native-oppo-realme.txt native-roku.txt native-samsung.txt native-tiktok-extended.txt native-tiktok.txt native-vivo.txt native-winoffice.txt native-xiaomi.txt pro-mini-1.txt pro-mini-2.txt tif-ipv4.txt tif-mini-1.txt tif-mini-2.txt".split())


def prepare_combined():
    require(len(COMBINED_KEYS) == 14 and COMBINED_KEYS <= records.keys(), "Unexpected combined sources")
    domains = set()
    notes = ["# Title: HaGeZi combined Badware, DynDNS and Native Trackers",
             "# Modified 2026-12-25. Exact domains merged, deduplicated and sorted.",
             "# Source: https://github.com/hagezi/dns-blocklists/tree/" + SHA,
             "# License: GPL-3.0. See LICENSE. No warranty.",
             "# Multi PRO mini, TIF mini and TIF IPv4 are separate feeds."]
    for key in sorted(COMBINED_KEYS):
        payload = files[key.replace(".", "-") + ".txt"]
        require(digest(payload) == records[key]["sha256"], "Unexpected combined input")
        rows = payload.decode("utf-8").splitlines()
        values = {s for s in rows if s and not s.startswith("#")}
        require(len(values) == records[key]["count"], "Combined input count mismatch")
        domains.update(values)
        notes.append("# Input: " + records[key]["source"] + " (" + records[key]["version"] + ")")
        for line in rows:
            if line.startswith(("# Copyright", "# License:", "# Disclaimer:")) and line not in notes:
                notes.append(line)
    require(0 < len(domains) <= 100000, "Combined feed exceeds list capacity")
    require(len(domains) >= 0.8 * previous.get("combined_count", 0), "Combined feed shrank by over 20%")
    notes.append(f"# Number of entries: {len(domains)}")
    combined = ("\n".join(notes + sorted(domains)) + "\n").encode("utf-8")
    entries = [s for s in combined.decode("utf-8").splitlines() if not s.startswith("#")]
    require(entries == sorted(domains), "Combined feed validation failed")
    files["combined.txt"] = combined
    print("combined", len(entries))
    return len(entries)


def intact():
    hashes = previous.get("outputs", {})
    return (previous.get("revision") == SHA and set(hashes) == EXPECTED_FILES
            and previous.get("builder") == digest(Path(__file__).read_bytes())
            and Path("LICENSE").is_file() and digest(Path("LICENSE").read_bytes()) == LICENSE
            and all((OUT / k).is_file() and digest((OUT / k).read_bytes()) == v for k, v in hashes.items()))


if intact():
    print("Upstream revision and 20 verified files unchanged")
    sys.exit(0)
license_data = fetch("LICENSE")
require(digest(license_data) == LICENSE, "Review upstream license change")
for key in KEYS:
    prepare(key)
combined_count = prepare_combined()
require(set(files) == EXPECTED_FILES, "Unexpected output file set")
manifest = {"revision": SHA, "combined_count": combined_count, "builder": digest(Path(__file__).read_bytes()), "sources": records,
            "outputs": {k: digest(v) for k, v in files.items()}}
OUT.mkdir(exist_ok=True)
Path("LICENSE").write_bytes(license_data)
for name, data in files.items():
    (OUT / name).write_bytes(data)
INDEX.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
require(all(digest((OUT / k).read_bytes()) == v for k, v in manifest["outputs"].items()), "Write error")
