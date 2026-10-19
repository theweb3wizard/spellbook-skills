#!/usr/bin/env python3
"""Dependency-free release checks for the Spellbook Agent Skills repository."""
from __future__ import annotations

import re
import sys
from urllib.parse import unquote
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_SKILLS = {
    "evm-tx-failure-diagnoser",
    "foundry-invariant-scaffold",
    "web3-agent-tx-safety",
    "slither-finding-verifier",
    "rpc-event-reliability",
}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def read_frontmatter(skill_file: Path) -> tuple[dict[str, str], str]:
    text = skill_file.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError("missing YAML frontmatter opening delimiter")
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        raise ValueError("missing YAML frontmatter closing delimiter")
    fields: dict[str, str] = {}
    for line in parts[0][4:].splitlines():
        if not line or line[0].isspace() or ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields, parts[1]


def main() -> int:
    errors: list[str] = []
    skills_root = ROOT / "skills"
    if not skills_root.is_dir():
        print("ERROR: missing skills/ directory", file=sys.stderr)
        return 1

    found = {p.name for p in skills_root.iterdir() if p.is_dir() and (p / "SKILL.md").exists()}
    if found != EXPECTED_SKILLS:
        errors.append(f"Expected exactly {sorted(EXPECTED_SKILLS)}, found {sorted(found)}")

    for skill_dir in sorted(skills_root.iterdir()):
        if not skill_dir.is_dir():
            continue
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            errors.append(f"{skill_dir.relative_to(ROOT)}: missing SKILL.md")
            continue
        try:
            fields, body = read_frontmatter(skill_file)
        except (OSError, ValueError) as exc:
            errors.append(f"{skill_file.relative_to(ROOT)}: {exc}")
            continue

        name = fields.get("name", "")
        desc = fields.get("description", "")
        if not NAME_RE.fullmatch(name):
            errors.append(f"{skill_file.relative_to(ROOT)}: invalid name {name!r}")
        if name != skill_dir.name:
            errors.append(f"{skill_file.relative_to(ROOT)}: frontmatter name must match folder name")
        if not desc or len(desc) > 1024:
            errors.append(f"{skill_file.relative_to(ROOT)}: description must be 1-1024 characters")
        if not fields.get("license"):
            errors.append(f"{skill_file.relative_to(ROOT)}: license frontmatter is recommended for this repository")
        if len(body.strip()) < 1200:
            errors.append(f"{skill_file.relative_to(ROOT)}: instructions are unexpectedly short; check release completeness")
        if not any((skill_dir / p).exists() for p in ("references", "assets", "scripts", "examples")):
            errors.append(f"{skill_file.relative_to(ROOT)}: no supporting files or examples; review that this is intentional")

    required_files = [
        "README.md", "LICENSE", "SECURITY.md", "CONTRIBUTING.md",
        "docs/installation.md", "docs/research-and-design.md", "docs/evaluation-plan.md",
        "website-integration/SpellbookSkillsSection.tsx", "website-integration/spellbook-skills.css",
    ]
    for relative in required_files:
        if not (ROOT / relative).is_file():
            errors.append(f"Missing release file: {relative}")

    # Check relative Markdown links so the public README and skill references work after unzip.
    link_pattern = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    for markdown_file in ROOT.rglob("*.md"):
        if any(part in {".git", "node_modules", "__pycache__"} for part in markdown_file.parts):
            continue
        try:
            markdown_text = markdown_file.read_text(encoding="utf-8")
        except OSError as exc:
            errors.append(f"Cannot read {markdown_file.relative_to(ROOT)}: {exc}")
            continue
        for raw_target in link_pattern.findall(markdown_text):
            target = raw_target.strip().strip("<>").split()[0] if raw_target.strip() else ""
            if not target or target.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            path_part = unquote(target.split("#", 1)[0].split("?", 1)[0])
            if not path_part:
                continue
            local_path = (markdown_file.parent / path_part).resolve()
            try:
                local_path.relative_to(ROOT.resolve())
            except ValueError:
                errors.append(f"{markdown_file.relative_to(ROOT)}: link escapes repository root: {target}")
                continue
            if not local_path.exists():
                errors.append(f"{markdown_file.relative_to(ROOT)}: broken local link: {target}")

    if errors:
        print("Spellbook repository validation FAILED:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print("Spellbook repository validation PASSED")
    print(f"- {len(found)} skill folders have valid basic frontmatter and substantial instructions")
    print("- release documentation and website integration files are present")
    print("Note: this is a package-structure check, not proof that host agents behave correctly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
