"""Checks that each file is described in sources.toml, unchanged and free to pass on.

With --list, prints the lines for the lists of Blinkwright.
"""

import hashlib
import subprocess
import sys
import tomllib
import xml.etree.ElementTree as ElementTree
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LICENCES = {"Apache-2.0"}
KEYS = {"path", "size", "sha256", "licence", "copyright", "source"}
# GitHub refuses files of 100 MB.
LARGEST = 90_000_000


def problems_of(entry, sources):
    if set(entry) != KEYS:
        return [f"needs exactly {', '.join(sorted(KEYS))}"]
    file = ROOT / entry["path"]
    if not file.is_file():
        return ["is missing"]
    data = file.read_bytes()
    head = data[:4096].decode("utf-8", "replace")
    found = []
    if len(data) != entry["size"] or len(data) > LARGEST:
        found.append(f"has {len(data)} bytes")
    if hashlib.sha256(data).hexdigest() != entry["sha256"]:
        found.append("does not have the checksum of sources.toml")
    if entry["licence"] not in LICENCES:
        found.append(f"has a licence that is not accepted: {entry['licence']}")
    # ST also writes "SPDx".
    if f"spdx-license-identifier: {entry['licence']}".lower() not in head.lower():
        found.append("does not name its licence at the top")
    if entry["copyright"] not in head:
        found.append("does not have this copyright at the top")
    if entry["source"] not in sources:
        found.append(f"comes from an unknown source: {entry['source']}")
    if file.suffix == ".svd":
        found += problems_of_svd(data)
    return found


def problems_of_svd(data):
    if b"<!ENTITY" in data:
        return ["defines entities"]
    try:
        device = ElementTree.fromstring(data)
    except ElementTree.ParseError as error:
        return [f"cannot be read: {error}"]
    if device.tag != "device" or len(device.findall("peripherals/peripheral")) <= 10:
        return ["does not describe a chip"]
    return []


def check(entries, sources):
    problems = []
    for entry in entries:
        name = entry.get("path", "an entry without a path")
        problems += [f"{name} {problem}" for problem in problems_of(entry, sources)]
    paths = [entry.get("path") for entry in entries]
    if paths != sorted(set(paths)):
        problems.append("sources.toml is not in order, or names a file twice")
    there = {path.relative_to(ROOT).as_posix() for path in ROOT.glob("svd/**/*") if path.is_file()}
    problems += [f"{path} is not described in sources.toml" for path in sorted(there - set(paths))]
    return problems


def print_list(entries):
    command = ["git", "-C", str(ROOT), "log", "-1", "--format=%H", "--", "svd"]
    commit = subprocess.run(command, check=True, capture_output=True, text=True).stdout.strip()
    folder = None
    for entry in entries:
        path = Path(entry["path"])
        if path.parent != folder:
            folder = path.parent
            print(f"\nblinkwright/chip-files/{commit}/{folder.as_posix()}")
        print(path.stem, entry["size"], entry["sha256"])


def main():
    description = tomllib.loads((ROOT / "sources.toml").read_text("utf-8"))
    entries = description["file"]
    problems = check(entries, description["source"])
    if problems:
        sys.exit("\n".join(problems))
    if "--list" in sys.argv[1:]:
        print_list(entries)
    else:
        print(f"{len(entries)} files are right")


main()
