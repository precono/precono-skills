#!/usr/bin/env python3
"""Validate the precono Agent Skill manifest (stdlib only)."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "precono" / "SKILL.md"
NAME_RE = re.compile(r"^[a-z][a-z0-9-]*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
REQUIRED = ("name", "description", "license", "compatibility")


def parse_frontmatter(text):
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("SKILL.md frontmatter is not closed")
    fields = {}
    for line in text[4:end].splitlines():
        if not line or line.startswith(" "):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise ValueError(f"invalid frontmatter line: {line!r}")
        fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields, text[end + 5 :]


def main():
    errors = []
    if not SKILL.is_file():
        print(f"missing {SKILL}", file=sys.stderr)
        return 1
    text = SKILL.read_text(encoding="utf-8")
    try:
        fields, body = parse_frontmatter(text)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    for key in REQUIRED:
        if not fields.get(key):
            errors.append(f"missing required frontmatter field: {key}")
    name = fields.get("name", "")
    if name and (len(name) > 64 or not NAME_RE.match(name)):
        errors.append(f"invalid skill name: {name!r}")
    description = fields.get("description", "")
    if len(description) > 1024:
        errors.append("description exceeds 1024 characters")
    if not body.strip():
        errors.append("skill body is empty")
    frontmatter = text[: text.find("\n---\n", 4)]
    version_match = re.search(r"^\s+version:\s*[\"']?([^\"'\n]+)", frontmatter, re.M)
    if not version_match or not SEMVER_RE.match(version_match.group(1).strip()):
        errors.append("metadata.version must be a MAJOR.MINOR.PATCH version")
    website_match = re.search(r"^\s+website:\s*[\"']?([^\"'\n]+)", frontmatter, re.M)
    if not website_match or not website_match.group(1).strip().startswith("https://"):
        errors.append("metadata.website must be an https URL")
    if body.count("```") % 2 != 0:
        errors.append("unbalanced fenced code blocks")
    if re.search(r"(?<![a-z-])http://", body):
        errors.append("skill body must use https:// links only")
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"skills/precono/SKILL.md: OK ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
