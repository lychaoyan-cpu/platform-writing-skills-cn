#!/usr/bin/env python3
"""The platform field registry must mirror the skills' own declarations.

config/platform-fields.json extracts, verbatim, the editorial output
fields each platform skill declares in step 5 of its SKILL.md. These
tests keep the registry, config/platforms.json, and the SKILL.md prose
from drifting apart when a platform is added or its fields change.
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS_RE = re.compile(r"^5\. 输出([a-z0-9_,]+)及独立review记录。", re.M)
FIELD_NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")


def load_json(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


class PlatformFieldsRegistryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.platforms = load_json("config/platforms.json")["platforms"]
        cls.registry = load_json("config/platform-fields.json")

    def test_registry_covers_every_platform_in_order(self):
        self.assertEqual(
            [(p["id"], p["skill"]) for p in self.platforms],
            [(p["id"], p["skill"]) for p in self.registry["platforms"]],
        )

    def test_review_record_stays_separate(self):
        self.assertEqual(self.registry["review_record"], "separate")
        for entry in self.registry["platforms"]:
            self.assertNotIn("review", entry["fields"], entry["id"])

    def test_fields_are_unique_snake_case_and_carry_sources(self):
        for entry in self.registry["platforms"]:
            fields = entry["fields"]
            self.assertTrue(fields, entry["id"])
            self.assertEqual(len(fields), len(set(fields)), entry["id"])
            for field in fields:
                self.assertRegex(field, FIELD_NAME_RE, entry["id"])
            self.assertIn("sources", fields, entry["id"])

    def test_registry_matches_skill_declarations(self):
        for entry in self.registry["platforms"]:
            skill_md = (
                ROOT / "skills" / entry["skill"] / "SKILL.md"
            ).read_text(encoding="utf-8")
            match = FIELDS_RE.search(skill_md)
            self.assertIsNotNone(match, entry["id"])
            self.assertEqual(match.group(1).split(","), entry["fields"], entry["id"])


if __name__ == "__main__":
    unittest.main()
