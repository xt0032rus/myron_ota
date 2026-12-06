#!/usr/bin/env python3
"""Exercise release generation, variant isolation and publication guards."""

import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import generate_ota as ota


class GeneratorTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def package(self, variant="GAPPS", device="myron", extra="", compressed=False,
                payload_size=None, duplicate=False):
        path = self.root / f"Project_Infinity-X-4.3-myron-06.12.2026-{variant}-UNOFFICIAL.zip"
        payload = b"CrAU" + bytes(60)
        metadata = f"ota-type=AB\npre-device={device}\npost-timestamp=1796544000\n{extra}"
        properties = (f"FILE_SIZE={len(payload) if payload_size is None else payload_size}\n"
                      "FILE_HASH=test-hash\nMETADATA_HASH=test-metadata-hash\n")
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("META-INF/com/android/metadata", metadata)
            archive.writestr("payload_properties.txt", properties)
            archive.writestr("payload.bin", payload,
                             compress_type=zipfile.ZIP_DEFLATED if compressed else zipfile.ZIP_STORED)
            if duplicate:
                archive.writestr("payload_properties.txt", properties)
        return path

    def test_hash_size_timestamp_and_variant(self):
        for variant in ("GAPPS", "VANILLA"):
            with self.subTest(variant=variant):
                path = self.package(variant)
                channel, entry = ota.make_entry(path)
                self.assertEqual(channel, variant.lower())
                self.assertEqual(entry["timestamp"], 1796544000)
                self.assertEqual(entry["version"], "4.3")
                self.assertEqual(entry["size"], path.stat().st_size)
                self.assertEqual(entry["md5"], hashlib.md5(path.read_bytes()).hexdigest())
                self.assertEqual(entry["download"], ota.DOWNLOAD_BASE + path.name)

    def test_reject_other_device(self):
        with self.assertRaises(ValueError):
            ota.make_entry(self.package(device="pudding"))

    def test_reject_incremental_and_wipe(self):
        for extra in ("pre-build=old\n", "pre-build-incremental=old\n",
                      "pre-timestamp=1\n", "ota-wipe=yes\n", "ota-downgrade=yes\n"):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                ota.make_entry(self.package(extra=extra))

    def test_reject_compressed_or_wrong_sized_payload(self):
        with self.assertRaises(ValueError):
            ota.make_entry(self.package(compressed=True))
        with self.assertRaises(ValueError):
            ota.make_entry(self.package(payload_size=1))

    def test_reject_duplicate_and_missing_entries(self):
        with self.assertWarns(UserWarning):
            path = self.package(duplicate=True)
        with self.assertRaises(ValueError):
            ota.make_entry(path)
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("payload.bin", b"CrAU")
        with self.assertRaises(ValueError):
            ota.make_entry(path)

    def test_reject_official_or_other_named_zip(self):
        path = self.package()
        renamed = path.with_name(path.name.replace("UNOFFICIAL", "OFFICIAL"))
        path.rename(renamed)
        with self.assertRaises(ValueError):
            ota.make_entry(renamed)

    def test_duplicate_metadata_key(self):
        with self.assertRaises(ValueError):
            ota.make_entry(self.package(extra="post-timestamp=1796544001\n"))

    def test_feed_guards_and_idempotency(self):
        _, entry = ota.make_entry(self.package())
        output = self.root / "feed/myron.json"
        ota.write_feed(output, entry)
        original = output.read_bytes()
        ota.write_feed(output, entry)
        self.assertEqual(output.read_bytes(), original)
        for changed in (entry | {"timestamp": entry["timestamp"] - 1},
                        entry | {"md5": "0" * 32}):
            with self.assertRaises(ValueError):
                ota.write_feed(output, changed)
            self.assertEqual(output.read_bytes(), original)
        newer = entry | {"timestamp": entry["timestamp"] + 1}
        ota.write_feed(output, newer)
        self.assertEqual(json.loads(output.read_text())["response"], [newer])

    def test_sourceforge_matching_size_and_hash(self):
        _, entry = ota.make_entry(self.package())
        def listing(size, digest):
            return (f'<rss xmlns:media="http://video.search.yahoo.com/mrss/"><channel><item>'
                    f'<title>/Project_Infinity/{entry["filename"]}</title>'
                    f'<media:content filesize="{size}"><media:hash algo="md5">'
                    f'{digest}</media:hash></media:content></item></channel></rss>').encode()
        for size, digest, valid in ((entry["size"], entry["md5"], True),
                                    (1, entry["md5"], False),
                                    (entry["size"], "0" * 32, False)):
            with patch.object(ota, "urlopen", return_value=io.BytesIO(listing(size, digest))):
                if valid:
                    ota.check_remote(entry)
                else:
                    with self.assertRaises(ValueError):
                        ota.check_remote(entry)


if __name__ == "__main__":
    unittest.main()
