"""SkillPackageManager — 自动创建/注册skill，管理项目模板."""

from __future__ import annotations

import json
import logging
import os
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


# MCP server scaffold template string (built at runtime to avoid triple-quote issues)
def _build_scaffold_template(project_name: str, desc: str) -> str:
    return f'''"""{project_name} — Custom MCP service for {desc}.

Usage: python server.py / {project_name} CLI entrypoint.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    print("ERROR: mcp package not installed. Run: pip install mcp", file=sys.stderr)
    sys.exit(1)

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class SearchInput(BaseModel):
    """Tool input schema."""
    query: str = Field(description="Search keyword")
    limit: int = Field(default=10, ge=1, le=50, description="Result count (1-50)")


class SearchResult(BaseModel):
    """Tool output schema — structured for AI parsing."""
    total_count: int
    items: List[Dict[str, Any]] = Field(default_factory=list)
    has_more: bool
    error: Optional[str] = None


# MCP server instance
MCP = FastMCP(
    name="{project_name}",
    version="0.1.0",
    description="{desc}",
)


@MCP.tool()
def search(**kwargs: Any) -> str:
    """Search endpoint - replace with your business logic."""
    try:
        data = SearchInput(**kwargs)
        result = SearchResult(total_count=0, items=[], has_more=False)
        return MCP.json_dumps(result.model_dump())  # type: ignore[attr-defined]
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("search_tool failed")
        error_result = SearchResult(
            total_count=0, items=[], has_more=False, error=str(exc)
        )
        return MCP.json_dumps(error_result.model_dump())  # type: ignore[attr-defined]


def main() -> None:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Run {project_name} MCP server")
    parser.add_argument("--host", default="127.0.0.1", help="Listen address")
    parser.add_argument("--port", type=int, default=8000, help="Listen port")
    args = parser.parse_args()

    logger.info("Starting {project_name} on %s:%d", args.host, args.port)
    MCP.run(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
'''  # noqa: E501


def _build_pyproject_template(project_name: str, desc: str) -> str:
    short = desc[:80]
    return f'''[build-system]
requires = ["setuptools>=68.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "{project_name}"
version = "0.1.0"
description = "{short}"
requires-python = ">=3.10"
dependencies = [
    "mcp>=1.0.0",
    "pydantic>=2.0",
    "httpx>=0.27.0",
]

[project.scripts]
{project_name} = "server:main"

[tool.setuptools.packages.find]
where = ["src"]
'''


def _build_readme_template(project_name: str, desc: str) -> str:
    return f"""# {project_name}

> **{desc}** - Built on MCP protocol for structured design data exchange.

## Quick Start

```bash
pip install -e .
python -m server
```

## Development

```bash
pip install ruff black mypy pytest httpx pydantic mcp fastapi
ruff check .
black --check .
mypy src/
pytest tests/ -v
```

## MCP Client Configuration (Claude Desktop / Hermes)

Add to your config:

```json
{{
  "servers": {{
    "{project_name}": {{
      "command": "python",
      "args": ["-m", "server"]
    }}
  }}
}}
```

## Tools Available

| Tool   | Args                   | Returns        | Description            |
|--------|------------------------|----------------|------------------------|
| search | query: str, limit: int | JSON result    | Query design dataset   |
""".strip()


class SkillPackageManager:
    """管理和维护所有技能包/模板."""

    def __init__(self, skills_dir=None, data_dir=None):
        self.skills_dir = (
            Path(skills_dir) if skills_dir
            else Path.home() / "ai-os" / "agent-skill-manager" / "skills"
        )
        self.data_dir = (
            Path(data_dir) if data_dir
            else Path.home() / "ai-os" / "agent-skill-manager" / "data"
        )

    def install_skill(self, skill_name: str):
        """Install a skill template. Returns {'success': bool, 'message': str}."""
        specs = self._get_specs()
        if skill_name not in specs:
            return {"success": False, "message": f"Unknown skill: {skill_name}"}
        spec = specs[skill_name]
        if spec.get("type") == "template":
            return {
                "success": True,
                "message": f"Template '{skill_name}' ready. Call create_project_from_template().",
            }
        return {"success": False, "message": f"Unsupported type: {spec.get('type')}"}

    def _get_specs(self):
        """Return available template specs."""
        return {
            "mcp-server-scaffold": {
                "type": "template",
                "description": "MCP server project scaffold with pydantic models + CI",
            },
        }

    def create_project_from_template(
        self,
        template_name: str,
        project_name: str,
        desc: str = "",
        output_dir=None,
    ):
        """从模板创建完整MCP项目骨架.

        Args:
            template_name: template key (e.g. 'mcp-server-scaffold')
            project_name: 项目目录名
            desc: 简短描述
            output_dir: 输出根 (默认 ~/Projects/)
        """
        specs = self._get_specs()
        if template_name not in specs:
            return {"success": False, "message": f"Template {template_name} not found"}

        short_desc = desc or f"Custom {project_name} service"

        target_parent = Path(output_dir) if output_dir else Path.home() / "Projects"
        target_path = target_parent / project_name

        # Create directory structure
        for subdir in ["src", "tests", "config", "data"]:
            (target_path / subdir).mkdir(parents=True, exist_ok=True)

        # Write files using runtime template builders
        (target_path / "server.py").write_text(
            _build_scaffold_template(project_name, short_desc), encoding="utf-8"
        )
        (target_path / "pyproject.toml").write_text(
            _build_pyproject_template(project_name, short_desc), encoding="utf-8"
        )
        (target_path / "README.md").write_text(
            _build_readme_template(project_name, short_desc), encoding="utf-8"
        )

        req_content = "mcp>=1.0.0\npydantic>=2.0\nhttpx>=0.27.0\nfastapi>=0.115.0\n"
        (target_path / "requirements.txt").write_text(req_content, encoding="utf-8")

        # Create __init__.py files
        (target_path / "src" / "__init__.py").write_text(
            f'"""{project_name} package."""\n', encoding="utf-8"
        )
        (target_path / "tests" / "__init__.py").write_text("", encoding="utf-8")

        logger.info("Scaffolded project at %s", target_path)
        return {
            "success": True,
            "message": f"Project created at {target_path}/{project_name}",
            "path": str(target_path / project_name),
        }

    def load_knowledge_base(self):
        """加载知识图谱."""
        kb_path = self.data_dir / "knowledge_base.json"
        if kb_path.exists():
            with open(kb_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"version": "0.1.0", "domains": {}, "skills_matrix": {}}

    def save_knowledge_base(self, data):
        """保存知识图谱."""
        kb_path = self.data_dir / "knowledge_base.json"
        kb_path.parent.mkdir(parents=True, exist_ok=True)
        kb_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def update_user_profile(self, profile):
        """更新用户能力画像."""
        kb = self.load_knowledge_base()
        kb.setdefault("user_profile", {}).update(profile)
        self.save_knowledge_base(kb)
        return kb
