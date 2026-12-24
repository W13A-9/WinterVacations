import json
import tempfile
import unittest
from pathlib import Path
from wintervacations import load_manifest, compatible, CurseForge


class TestManifest(unittest.TestCase):
    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "manifest.json"
            p.write_text(json.dumps({"minecraft": {"version": "1.21.1", "modLoaders": [{"id": "fabric-0.16", "primary": True}]}, "files": [{"projectID": 12, "fileID": 34}]}))
            self.assertEqual(load_manifest(p), ("1.21.1", "fabric", [(12, 34)]))

    def test_filter(self):
        good = {"gameVersions": ["1.21.1", "Fabric"]}
        self.assertEqual(compatible([good, {"gameVersions": ["1.21.1", "Forge"]}], "1.21.1", "fabric"), [good])

    def test_key_required(self):
        with self.assertRaises(ValueError):
            CurseForge("")


if __name__ == "__main__":
    unittest.main()
