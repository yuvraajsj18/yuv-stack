#!/usr/bin/env python3
"""Check every skill: front matter, folder name, licence for copies, and no private strings."""
import pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
third_party = (root / "THIRD_PARTY.md").read_text()
readme = (root / "README.md").read_text()
private = re.compile(r"/Users/\w|/home/\w|\.ts\.net|\b100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d+\.\d+\b|\b(acc|app)_[0-9a-f]{8}-")
errors = []
for skill in sorted(p for p in (root / "skills").iterdir() if p.is_dir()):
    text = (skill / "SKILL.md").read_text() if (skill / "SKILL.md").exists() else ""
    front = re.match(r"---\n(.*?)\n---\n", text, re.S)
    name = re.search(r"^name: (.+)$", front[1], re.M) if front else None
    if not name or name[1].strip() != skill.name:
        errors.append(f"{skill.name}: front matter name is missing or different")
    if not front or not re.search(r"^description: ?\S", front[1], re.M):
        errors.append(f"{skill.name}: description is missing")
    if f"`{skill.name}`" in third_party and not (skill / "LICENSE").exists():
        errors.append(f"{skill.name}: copied skill has no LICENSE")
    if f"skills/{skill.name})" not in readme:
        errors.append(f"{skill.name}: not in README")
for f in root.rglob("*"):
    if f.is_file() and ".git" not in f.relative_to(root).parts and f.name != "check.py":
        if m := private.search(f.read_text(errors="ignore")):
            errors.append(f"{f.relative_to(root)}: private string {m[0]!r}")
print("\n".join(errors) or "OK")
sys.exit(bool(errors))
