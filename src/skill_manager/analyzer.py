"""SkillGapAnalyzer — 识别你的能力缺口并推荐skill."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set

logger = logging.getLogger(__name__)


# ---- Data: skill requirement knowledge base ----

SKILL_REQUIREMENTS = {
    "mcp_protocol": {
        "tools": ["mcp Python SDK", "fastmcp", "json-rpc 2.0 spec"],
        "skills_needed": ["mcp-server-dev", "tool-design-patterns"],
        "priority": 1,
    },
    "python_engineering": {
        "tools": ["python3.10+", "pytest", "ruff", "black", "mypy", "httpx", "fastapi"],
        "skills_needed": ["python-engineer-mentor", "testing", "api_design"],
        "priority": 1,
    },
    "blender_addon_dev": {
        "tools": ["Blender bpy API", "Python addons packaging"],
        "skills_needed": ["blender-python", "addon-packaging", "market-listing"],
        "priority": 2,
    },
    "design_research": {
        "tools": ["web scraping", "API integration (Pantone/Solidcolor/etc)", "csv export"],
        "skills_needed": ["data-collection", "material-database", "color-theory-api"],
        "priority": 2,
    },
    "git_ops": {
        "tools": ["gh CLI", "git"],
        "skills_needed": ["github", "automated-workflows"],
        "priority": 3,
    },
    "content_distribution": {
        "tools": ["ffmpeg", "opencv-python", "markdown rendering for小红书/站酷/Behance"],
        "skills_needed": ["video-production", "image-seq-processing", "social-bots"],
        "priority": 3,
    },
    "ielts_prep": {
        "tools": ["vocab API", "writing correction AI", "listening transcripts"],
        "skills_needed": ["vocab-tracker", "writing-coach", "listening-bank"],
        "priority": 2,
    },
}

PRIMARY_RECOMMENDATIONS = [
    "python-engineer-mentor",
    "mcp-server-scaffold",
    "blender-add-on-dev-kit",
    "design-data-mcp-base",
]

SECONDARY_RECOMMENDATIONS = [
    "ielts-prep-kit",
    "content-distribution-template",
    "portfolio-case-study-builder",
]

# 技能缺失时的通用修复方案（不依赖Hermes skill，纯执行动作）
FALLBACK_FIXES = {
    "python_engineering": [
        "python3 --version (verify >= 3.10)",
        "python -m venv .venv && source .venv/bin/activate",
        "pip install ruff black mypy pytest httpx pydantic mcp fastapi",
        "Create structure: src/module_name / tests/ test_module_name.py",
    ],
    "git_ops": [
        "git init && git add . && git commit -m 'initial'",
        "gh auth login (if not already logged in)",
        "Create remote repo and push main branch",
        "Add .github/workflows/ci.yml for CI/CD",
    ],
    "blender_addon_dev": [
        "pip install bpy (from /Applications/Blender.app/Contents/Resources/scripts/modules)",
        "Study Blender Add-on Development Guide (bpy.types, operators, panels)",
        "Start with a simple panel addon > progress to operator-driven workflow",
    ],
    "design_research": [
        "pip install requests beautifulsoup4 pandas",
        "Write scrapers for ArchDaily, Core77, Dezeen, Pantone API",
        "Build local CSV/JSON knowledge base > query via MCP tool",
    ],
    "ielts_prep": [
        "Register for IELTS (British Council or IDP)",
        "Set up daily Anki deck (Oxford 3000 root words)",
        "Practice writing Task 1 + Task 2 with AI review daily",
    ],
    "mcp_protocol": [
        "pip install mcp>=1.0.0 fastmcp pydantic httpx",
        "Create src/module.py with FastMCP instance + @MCP.tool() decorated functions",
        "Write tests/ test_tools.py with pytest for tool input/output validation",
    ],
}


@dataclass
class SkillGap:
    """一个技能缺口."""
    skill_name: str
    priority: int  # 1=critical, 2=important, 3=optional
    current_status: str  # "missing" or "partial"
    description: str
    recommended_fixes: List[str] = field(default_factory=list)


@dataclass
class GapReport:
    """完整的能力差距报告."""
    gaps: List[SkillGap] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    actions_today: List[str] = field(default_factory=list)

    def to_dict(self):
        return {
            "gaps": [
                {
                    "skill": g.skill_name,
                    "priority": g.priority,
                    "status": g.current_status,
                    "description": g.description,
                    "fixes": g.recommended_fixes,
                }
                for g in self.gaps
            ],
            "recommendations": self.recommendations,
            "actions_today": self.actions_today,
        }


class SkillGapAnalyzer:
    """分析当前任务所需的技能、检测缺口、推荐修复方案."""

    def __init__(self):
        self._known_skills = set()

    def load_installed_skills(self, skills_list: List[str]) -> None:
        """加载已安装的技能清单."""
        # Normalize all to lowercase for comparison
        self._known_skills = {s.lower().replace(" ", "-") for s in skills_list}
        logger.info("Loaded %d installed skills", len(self._known_skills))

    def has_any(self, skill_names: List[str]) -> bool:
        """Check if ANY of the given skills are installed."""
        for name in skill_names:
            normalized = name.lower().replace(" ", "-")
            if normalized in self._known_skills:
                return True
        return False

    def analyze_for_task(self, task_description: str) -> GapReport:
        """基于任务描述分析需要的技能和当前缺口."""
        report = GapReport()
        task_lower = task_description.lower()

        required_skills = []

        # Check each skill requirement against the task description
        for skill_key, req in SKILL_REQUIREMENTS.items():
            # Determine if this skill is needed based on keywords
            keywords_map = {
                "mcp_protocol": ["mcp", "agent server", "tool server", "claude desktop"],
                "python_engineering": ["python", "engineering", "coding", "pip package", "requirements"],
                "blender_addon_dev": ["blender", "addon", "3d plugin", "bpy"],
                "design_research": ["design", "material", "color", "palette", "reference", "scrape"],
                "git_ops": ["git", "github", "repo", "ci/cd", "deploy", "push", "clone"],
                "content_distribution": ["小红书", "站酷", "behance", "youtube", "twitter", "publishing"],
                "ielts_prep": ["ielts", "english", "vocab", "writing task", "listening"],
            }
            needed_keys = keywords_map.get(skill_key, [])
            is_needed = any(kw.lower() in task_lower for kw in needed_keys)
            if not is_needed:
                continue

            # Check if installed
            req_skills_list = [s.replace("-", "_") for s in req["skills_needed"]]
            has_partial = self.has_any(req_skills_list) or skill_key.replace("_", "-") in self._known_skills

            required_skills.append(SkillGap(
                skill_name=skill_key,
                priority=req["priority"],
                current_status="partial" if has_partial else "missing",
                description=f"{req['skills_needed'][0]} — 需要: {', '.join(req['tools'])}",
                recommended_fixes=FALLBACK_FIXES.get(skill_key, ["No template fix available"]),
            ))

        # Sort by priority (1 = most critical first)
        required_skills.sort(key=lambda g: g.priority)

        report.gaps = required_skills
        report.recommendations = PRIMARY_RECOMMENDATIONS + SECONDARY_RECOMMENDATIONS

        # Generate "today's actions" — top 3 must-do for each gap
        today_actions = []
        for gap in required_skills[:3]:
            for fix in gap.recommended_fixes[:2]:
                today_actions.append(f"[{gap.skill_name}] {fix}")
        if not today_actions:
            today_actions = ["Complete current task, then reassess gaps"]

        report.actions_today = today_actions
        logger.info("Analyzed task '%s': %d gaps found", task_description[:50], len(required_skills))
        return report

    def recommend_installed(self) -> List[str]:
        """基于你的定位推荐应该安装的skills."""
        return PRIMARY_RECOMMENDATIONS.copy()
