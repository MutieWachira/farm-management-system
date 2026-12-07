import json
import tempfile
import unittest
from pathlib import Path

from scripts.release_version import (
    archive_unreleased_changelog,
    write_release_notes,
)


class ReleaseNotesTests(unittest.TestCase):
    def test_archives_unreleased_notes_and_resets_the_section(self) -> None:
        content = (
            "# Changelog\n\n"
            "## [Unreleased]\n"
            "### Added\n"
            "- Added secure member invitations.\n"
            "### Fixed\n"
            "- Correct farm settings navigation.\n\n"
            "## [1.0.0] - 2026-01-01\n"
            "### Added\n"
            "- Initial release.\n"
        )

        updated, sections = archive_unreleased_changelog(
            content,
            "1.1.0",
            "2026-12-06",
            [],
        )

        self.assertIn(
            "## [Unreleased]\n\n## [1.1.0] - 2026-12-06",
            updated,
        )
        self.assertIn("- Secure member invitations.", updated)
        self.assertIn("## [1.0.0] - 2026-01-01", updated)
        self.assertEqual(
            sections,
            [
                {
                    "category": "Added",
                    "notes": ["Secure member invitations."],
                },
                {
                    "category": "Fixed",
                    "notes": ["Correct farm settings navigation."],
                },
            ],
        )

    def test_falls_back_to_releasable_commit_subjects(self) -> None:
        updated, sections = archive_unreleased_changelog(
            "## [Unreleased]\n\n## [1.0.0] - 2026-01-01\n",
            "1.1.0",
            "2026-12-06",
            [
                "feat(members): add secure invites",
                "docs: update readme",
            ],
        )

        self.assertIn("- Add secure invites", updated)
        self.assertEqual(
            sections,
            [{"category": "Added", "notes": ["Add secure invites"]}],
        )

    def test_writes_versioned_release_notes_json(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_path = Path(temporary_directory) / "release-notes.json"
            sections = [{"category": "Added", "notes": ["A new feature."]}]

            write_release_notes(
                "1.1.0",
                "2026-12-06",
                sections,
                output_path,
            )

            payload = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["version"], "1.1.0")
            self.assertEqual(payload["released_at"], "2026-12-06")
            self.assertEqual(payload["sections"], sections)


if __name__ == "__main__":
    unittest.main()
