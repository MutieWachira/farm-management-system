#!/usr/bin/env python3
"""Determine a release version from conventional commits and synchronize manifests."""

import argparse
import json
import re
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION_FILE = ROOT / "backend/app/core/version.py"
PACKAGE_FILE = ROOT / "frontend/package.json"
LOCK_FILE = ROOT / "frontend/package-lock.json"
CHANGELOG_FILE = ROOT / "CHANGELOG.md"
RELEASE_NOTES_FILE = ROOT / "frontend/public/release-notes.json"
VERSION_PATTERN = re.compile(r'^APP_VERSION = "(\d+)\.(\d+)\.(\d+)"$', re.MULTILINE)
TAG_PATTERN = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
COMMIT_PATTERN = re.compile(r"^(?P<type>[a-z]+)(?:\([^)]+\))?(?P<breaking>!)?: .+$")
COMMIT_SUBJECT_PATTERN = re.compile(
    r"^(?P<type>[a-z]+)(?:\([^)]+\))?(?P<breaking>!)?: (?P<subject>.+)$"
)
BREAKING_FOOTER_PATTERN = re.compile(r"^BREAKING[ -]CHANGE:", re.MULTILINE)
RELEASE_LEVELS = {"patch": 1, "minor": 2, "major": 3}


def classify_commit(message: str) -> str | None:
    lines = message.strip().splitlines()
    if not lines:
        return None

    match = COMMIT_PATTERN.fullmatch(lines[0])
    is_breaking = bool(match and match.group("breaking")) or bool(
        BREAKING_FOOTER_PATTERN.search(message)
    )
    if is_breaking:
        return "major"
    if not match:
        return None
    if match.group("type") == "feat":
        return "minor"
    if match.group("type") in {"fix", "perf"}:
        return "patch"
    return None


def bump_version(version: tuple[int, int, int], level: str) -> tuple[int, int, int]:
    major, minor, patch = version
    if level == "major":
        return major + 1, 0, 0
    if level == "minor":
        return major, minor + 1, 0
    if level == "patch":
        return major, minor, patch + 1
    raise ValueError(f"Unknown release level: {level}")


def read_current_version() -> tuple[int, int, int]:
    match = VERSION_PATTERN.search(VERSION_FILE.read_text(encoding="utf-8"))
    if not match:
        raise ValueError(f"Could not read APP_VERSION from {VERSION_FILE}")
    return tuple(map(int, match.groups()))


def latest_version_tag() -> tuple[str, tuple[int, int, int]] | None:
    result = subprocess.run(
        ["git", "tag", "--list", "v[0-9]*"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    tags = []
    for tag in result.stdout.splitlines():
        match = TAG_PATTERN.fullmatch(tag)
        if match:
            tags.append((tag, tuple(map(int, match.groups()))))
    return max(tags, key=lambda item: item[1]) if tags else None


def commit_messages(base_ref: str, head_ref: str) -> list[str]:
    result = subprocess.run(
        [
            "git",
            "log",
            "--no-merges",
            "--format=%B%x00",
            f"{base_ref}..{head_ref}",
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return [message.strip() for message in result.stdout.split("\0") if message.strip()]


def synchronize_version(version: tuple[int, int, int]) -> None:
    version_string = ".".join(map(str, version))
    source = VERSION_FILE.read_text(encoding="utf-8")
    if len(VERSION_PATTERN.findall(source)) != 1:
        raise ValueError(f"Expected one APP_VERSION assignment in {VERSION_FILE}")
    updated_source, count = VERSION_PATTERN.subn(
        f'APP_VERSION = "{version_string}"', source
    )
    if count != 1:
        raise ValueError(f"Expected one APP_VERSION assignment in {VERSION_FILE}")

    package = json.loads(PACKAGE_FILE.read_text(encoding="utf-8"))
    lock = json.loads(LOCK_FILE.read_text(encoding="utf-8"))
    root_package = lock.get("packages", {}).get("")
    if not isinstance(package.get("version"), str):
        raise ValueError(f"Missing package version in {PACKAGE_FILE}")
    if not isinstance(root_package, dict) or not isinstance(lock.get("version"), str):
        raise ValueError(f"Missing root package metadata in {LOCK_FILE}")

    package_text, count = re.subn(
        r'("version"\s*:\s*")[^"]+(")',
        rf"\g<1>{version_string}\g<2>",
        PACKAGE_FILE.read_text(encoding="utf-8"),
        count=1,
    )
    if count != 1:
        raise ValueError(f"Expected one root version field in {PACKAGE_FILE}")
    lock_text = LOCK_FILE.read_text(encoding="utf-8")
    updated_lock, count = re.subn(
        r'("version"\s*:\s*")[^"]+(")',
        rf"\g<1>{version_string}\g<2>",
        lock_text,
        count=2,
    )
    if count != 2:
        raise ValueError(f"Expected root version fields in {LOCK_FILE}")

    VERSION_FILE.write_text(updated_source, encoding="utf-8")
    PACKAGE_FILE.write_text(package_text, encoding="utf-8")
    LOCK_FILE.write_text(updated_lock, encoding="utf-8")


def parse_release_entries(section: str) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    category = "Updates"

    for line in section.splitlines():
        if line.startswith("### "):
            category = re.split(r"\s+[—–-]\s+", line[4:].strip(), maxsplit=1)[0]
        elif line.startswith("- "):
            note = display_release_note(category, line[2:].strip())
            if note:
                entries.append({"category": category, "note": note})
        elif line[:1].isspace() and entries and line.strip():
            if not line.lstrip().startswith(("-", "*")):
                entries[-1]["note"] += f" {line.strip()}"

    return entries


def display_release_note(category: str, note: str) -> str:
    category_prefix = f"{category} "
    if note.casefold().startswith(category_prefix.casefold()):
        note = note[len(category_prefix) :].lstrip()
    if not note:
        return ""
    return note[0].upper() + note[1:]


def release_entries_from_commits(messages: list[str]) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []

    for message in messages:
        if classify_commit(message) is None:
            continue
        match = COMMIT_SUBJECT_PATTERN.fullmatch(message.splitlines()[0])
        if match is None:
            continue

        commit_type = match.group("type")
        if commit_type == "feat":
            category = "Added"
        elif commit_type == "fix":
            category = "Fixed"
        else:
            category = "Changed"
        entries.append(
            {
                "category": category,
                "note": display_release_note(
                    category,
                    match.group("subject").strip(),
                ),
            }
        )

    return entries


def group_release_entries(
    entries: list[dict[str, str]],
) -> list[dict[str, object]]:
    groups: list[dict[str, object]] = []
    groups_by_category: dict[str, dict[str, object]] = {}
    for entry in entries:
        category = entry["category"]
        group = groups_by_category.get(category)
        if group is None:
            group = {"category": category, "notes": []}
            groups.append(group)
            groups_by_category[category] = group
        notes = group["notes"]
        if not isinstance(notes, list):
            raise TypeError("Release note groups must contain a notes list.")
        notes.append(entry["note"])
    return groups


def archive_unreleased_changelog(
    content: str,
    version: str,
    release_date: str,
    commit_messages_for_release: list[str],
) -> tuple[str, list[dict[str, object]]]:
    unreleased = re.search(r"(?m)^## \[Unreleased\]\s*$", content)
    if unreleased is None:
        raise ValueError("CHANGELOG.md is missing the [Unreleased] section.")

    remainder = content[unreleased.end() :]
    next_section = re.search(r"(?m)^## \[[^\]]+\]", remainder)
    unreleased_body = (
        remainder[: next_section.start()]
        if next_section is not None
        else remainder
    )
    entries = parse_release_entries(unreleased_body)
    if not entries:
        entries = release_entries_from_commits(commit_messages_for_release)
    if not entries:
        raise ValueError(
            "No release notes were found in [Unreleased] or releasable commits."
        )

    groups = group_release_entries(entries)
    markdown_groups = [
        f"### {group['category']}\n"
        + "\n".join(f"- {note}" for note in group["notes"])
        for group in groups
    ]
    release_section = (
        f"## [{version}] - {release_date}\n\n"
        + "\n\n".join(markdown_groups)
    )
    historical_sections = (
        remainder[next_section.start() :]
        if next_section is not None
        else ""
    )
    updated_content = (
        content[: unreleased.start()]
        + "## [Unreleased]\n\n"
        + release_section
        + "\n\n"
        + historical_sections.lstrip("\n")
    )
    return updated_content, groups


def write_release_notes(
    version: str,
    release_date: str,
    sections: list[dict[str, object]],
    output_path: Path = RELEASE_NOTES_FILE,
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": version,
        "released_at": release_date,
        "sections": sections,
    }
    output_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline-ref", required=True)
    args = parser.parse_args()

    current_version = read_current_version()
    latest_tag = latest_version_tag()
    if latest_tag and latest_tag[1] > current_version:
        raise ValueError(
            f"Latest release tag {latest_tag[0]} is newer than APP_VERSION "
            f"{'.'.join(map(str, current_version))}"
        )

    baseline = (
        latest_tag[0]
        if latest_tag and latest_tag[1] == current_version
        else args.baseline_ref
    )
    messages = commit_messages(baseline, "HEAD")
    levels = [classify_commit(message) for message in messages]
    level = max(
        (commit_level for commit_level in levels if commit_level),
        key=RELEASE_LEVELS.__getitem__,
        default=None,
    )
    if level is None:
        return

    next_version = bump_version(current_version, level)
    version_string = ".".join(map(str, next_version))
    release_date = date.today().isoformat()
    changelog = CHANGELOG_FILE.read_text(encoding="utf-8")
    updated_changelog, release_sections = archive_unreleased_changelog(
        changelog,
        version_string,
        release_date,
        messages,
    )

    synchronize_version(next_version)
    CHANGELOG_FILE.write_text(updated_changelog, encoding="utf-8")
    write_release_notes(version_string, release_date, release_sections)
    print(version_string)


if __name__ == "__main__":
    main()
