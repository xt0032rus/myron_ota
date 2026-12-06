#!/usr/bin/env python3
"""Generate Infinity-X Updater metadata from a full Myron OTA ZIP."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import quote
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SOURCEFORGE_RSS = "https://sourceforge.net/projects/poco-f8-ultra/rss?path=/Project_Infinity"
DOWNLOAD_BASE = "https://downloads.sourceforge.net/project/poco-f8-ultra/Project_Infinity/"
NAME = re.compile(
    r"Project_Infinity-X-(?P<version>\d+(?:\.\d+)+)-myron-"
    r"\d{2}\.\d{2}\.\d{4}-(?P<variant>GAPPS|VANILLA)-UNOFFICIAL\.zip"
)


def key_values(text):
    result = {}
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, separator, value = line.partition("=")
        if not separator or key in result:
            raise ValueError(f"Invalid or duplicate metadata key: {key}")
        result[key] = value
    return result


def make_entry(package):
    match = NAME.fullmatch(package.name)
    if not match:
        raise ValueError("Expected a Myron GAPPS/VANILLA UNOFFICIAL Infinity-X ZIP")
    before = package.stat()
    with zipfile.ZipFile(package) as archive:
        for name in ("META-INF/com/android/metadata", "payload_properties.txt", "payload.bin"):
            if archive.namelist().count(name) != 1:
                raise ValueError(f"Missing or duplicate OTA entry: {name}")
        for name in ("META-INF/com/android/metadata", "payload_properties.txt"):
            if archive.getinfo(name).file_size > 65536:
                raise ValueError(f"Unexpectedly large OTA metadata: {name}")
        metadata = key_values(archive.read("META-INF/com/android/metadata").decode("utf-8"))
        properties = key_values(archive.read("payload_properties.txt").decode("utf-8"))
        if metadata.get("ota-type") != "AB":
            raise ValueError("Only A/B OTA packages are supported")
        if "myron" not in metadata.get("pre-device", "").split("|"):
            raise ValueError("OTA metadata does not target Myron")
        if any(key in metadata for key in ("pre-build", "pre-build-incremental", "pre-timestamp")):
            raise ValueError("Incremental OTA packages are not supported by this full-package feed")
        if metadata.get("ota-downgrade") == "yes" or metadata.get("ota-wipe") == "yes":
            raise ValueError("Downgrade/wipe packages must not be offered as a regular OTA")
        timestamp = int(metadata["post-timestamp"])
        if timestamp <= 0:
            raise ValueError("Invalid embedded build timestamp")
        payload = archive.getinfo("payload.bin")
        if payload.compress_type != zipfile.ZIP_STORED:
            raise ValueError("A/B payload must be stored uncompressed")
        if int(properties["FILE_SIZE"]) != payload.file_size:
            raise ValueError("Payload size does not match payload_properties.txt")
        if not properties.get("FILE_HASH") or not properties.get("METADATA_HASH"):
            raise ValueError("Missing payload hashes")
    digest = hashlib.md5()
    with package.open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    after = package.stat()
    if (before.st_size, before.st_mtime_ns, before.st_ino) != (
        after.st_size, after.st_mtime_ns, after.st_ino
    ):
        raise ValueError("ZIP changed while generating metadata")
    return match["variant"].lower(), {
        "filename": package.name,
        "download": DOWNLOAD_BASE + quote(package.name),
        "timestamp": timestamp,
        "md5": digest.hexdigest(),
        "size": after.st_size,
        "version": match["version"],
    }


def check_remote(entry):
    request = Request(SOURCEFORGE_RSS, headers={"User-Agent": "MyronOTA/1.0"})
    with urlopen(request, timeout=30) as response:
        data = response.read(4 * 1024 * 1024 + 1)
    if len(data) > 4 * 1024 * 1024:
        raise ValueError("SourceForge listing is too large")
    media = "{http://video.search.yahoo.com/mrss/}"
    for item in ET.fromstring(data).findall("./channel/item"):
        if item.findtext("title") != "/Project_Infinity/" + entry["filename"]:
            continue
        content = item.find(media + "content")
        if content is None:
            break
        digest = content.find(media + "hash")
        if digest is None or digest.get("algo") != "md5":
            break
        if int(content.get("filesize", "0")) != entry["size"] or digest.text != entry["md5"]:
            raise ValueError("SourceForge ZIP size/MD5 differs from the local package")
        return
    raise ValueError("Matching ZIP is not available in the SourceForge listing")


def write_feed(output, entry):
    if output.exists():
        previous = json.loads(output.read_text(encoding="utf-8"))["response"]
        for old in previous:
            if old["timestamp"] > entry["timestamp"]:
                raise ValueError("Refusing to replace a newer release")
            if old["timestamp"] == entry["timestamp"] and old != entry:
                raise ValueError("Different packages share the same build timestamp")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent,
                                         delete=False) as stream:
            temporary = Path(stream.name)
            json.dump({"response": [entry]}, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
        temporary.chmod(0o644)
        os.replace(temporary, output)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path, help="Full Myron UNOFFICIAL OTA ZIP")
    parser.add_argument("--check-remote", action="store_true",
                        help="Require the same ZIP size/MD5 in SourceForge before writing")
    parser.add_argument("--output", type=Path, help="Override the generated JSON path")
    args = parser.parse_args()
    try:
        variant, entry = make_entry(args.zip)
        if args.check_remote:
            check_remote(entry)
        output = args.output or ROOT / "17" / variant / "myron.json"
        write_feed(output, entry)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(output)


if __name__ == "__main__":
    main()
