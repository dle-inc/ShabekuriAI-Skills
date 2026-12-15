"""Check that skills reference only published Shabekuri MCP tools and have valid frontmatter."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS_FILE = ROOT / "tools" / "shabekuri-mcp-tools.json"
NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Backticked snake_case words that are tool names, not argument or status names.
TOOL_PATTERN = re.compile(
    r"`((?:get|list|create|update|delete|add|apply|split|check|prepare|confirm|open|upload|set|clear|"
    r"reorder|render|preview|cancel|archive)_[a-z0-9_]+)"
)
# Argument and error names that share a tool-like prefix.
NOT_TOOLS = {
    "upload_id",
    "upload_ids",
    "upload_not_ready",
    "upload_verification_failed",
    "upload_video_restart_required",
}


def load_tool_names() -> set[str]:
    data = json.loads(TOOLS_FILE.read_text(encoding="utf-8"))
    return {tool["name"] for tool in data["tools"]}


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end < 0:
        return {}
    fields = {}
    for line in text[4:end].splitlines():
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip()
    return fields


def check_skill_dir(skill_dir: Path) -> list[str]:
    errors = []
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.exists():
        return [f"{skill_dir}: SKILL.md がありません"]
    fields = parse_frontmatter(skill_file.read_text(encoding="utf-8"))
    name = fields.get("name", "")
    description = fields.get("description", "")
    if name != skill_dir.name:
        errors.append(f"{skill_file}: name がディレクトリ名と一致しません（{name!r}）")
    if not NAME_PATTERN.match(name) or len(name) > 64:
        errors.append(f"{skill_file}: name は 64 文字以内の小文字・数字・ハイフンにしてください")
    if not description or len(description) > 1024:
        errors.append(f"{skill_file}: description は 1〜1024 文字にしてください")
    return errors


def check_tool_references(files: list[Path], known: set[str]) -> list[str]:
    errors = []
    for path in files:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for tool in TOOL_PATTERN.findall(line):
                if tool not in known and tool not in NOT_TOOLS:
                    errors.append(f"{path.relative_to(ROOT)}:{number}: 公開されていないツール {tool}")
    return errors


def main() -> int:
    known = load_tool_names()
    skill_dirs = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
    markdown = sorted((ROOT / "skills").rglob("*.md")) + sorted((ROOT / "evals").rglob("*.md"))
    errors = []
    for skill_dir in skill_dirs:
        errors += check_skill_dir(skill_dir)
    errors += check_tool_references(markdown, known)
    for error in errors:
        print(error)
    print(f"skills={len(skill_dirs)} files={len(markdown)} errors={len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
