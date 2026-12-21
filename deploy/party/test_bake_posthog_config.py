from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import bake_posthog_config as bake


class BakePosthogConfigTests(unittest.TestCase):
    def test_writes_enabled_config_when_token_is_present(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            public = Path(tmp)
            bake.bake(
                token="phc_test",
                host="https://a.example.test",
                dest=public / "posthog-config.json",
            )
            written = json.loads((public / "posthog-config.json").read_text(encoding="utf-8"))
        self.assertEqual(
            written,
            {
                "enabled": True,
                "apiKey": "phc_test",
                "apiHost": "https://a.example.test",
            },
        )

    def test_leaves_config_unchanged_when_token_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "posthog-config.json"
            dest.write_text('{"enabled":false}\n', encoding="utf-8")
            code = bake.main(env={"POSTHOG_TOKEN": ""}, dest=dest)
            written = dest.read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertEqual(written, '{"enabled":false}\n')


if __name__ == "__main__":
    unittest.main()
