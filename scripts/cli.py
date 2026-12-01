#!/usr/bin/env python3
"""skill-gap CLI — analyze skill gaps from a task description."""

import argparse
import json
import logging
import os
import sys

# Add source to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from skill_manager.analyzer import SkillGapAnalyzer
from skill_manager.package_manager import SkillPackageManager


logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')


CLI_RECOMMENDATIONS = [
    "python-engineer-mentor",
    "mcp-server-scaffold",
    "blender-add-on-dev-kit",
    "design-data-mcp-base",
]

FALLBACK_ACTIONS = {
    "mcp_protocol": [
        "pip install mcp>=1.0.0 fastmcp pydantic httpx",
        "Create src/module.py with FastMCP instance + @MCP.tool()",
    ],
    "python_engineering": [
        "python -m venv .venv && source .venv/bin/activate",
        "pip install ruff black mypy pytest httpx pydantic fastapi",
    ],
    "design_research": [
        "pip install requests beautifulsoup4 pandas",
        "Write scrapers for ArchDaily, Core77, Dezeen, Pantone API",
    ],
    "blender_addon_dev": [
        "pip install bpy (from Blender.app Resources/scripts/modules)",
        "Study: Blender Add-on Dev Guide (bpy.types, operators, panels)",
    ],
    "ielts_prep": [
        "Register for IELTS (British Council or IDP)",
        "Set up Anki deck (Oxford 3000 root words)",
    ],
}


def main():
    parser = argparse.ArgumentParser(
        description="Detect skill gaps for a task and recommend installation/fixes."
    )
    parser.add_argument("task", nargs="?", help="Task description to analyze")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--install-recommended", action="store_true", help="Print pip/install commands for recommended skills")
    args = parser.parse_args()

    analyzer = SkillGapAnalyzer()
    # Auto-load installed Hermes skills
    hermes_dir = os.path.expanduser("~/.hermes")
    installed_skills = []
    skills_dir = os.path.join(hermes_dir, "skills")
    if os.path.isdir(skills_dir):
        installed_skills = [d for d in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, d))]

    analyzer.load_installed_skills(installed_skills)

    if args.task:
        report = analyzer.analyze_for_task(args.task)

        if args.json:
            output = {
                "gaps": [
                    {
                        "skill": g.skill_name,
                        "priority": g.priority,
                        "status": g.current_status,
                        "description": g.description,
                        "fixes": g.recommended_fixes,
                    }
                    for g in report.gaps
                ],
                "recommendations": CLI_RECOMMENDATIONS,
            }
            print(json.dumps(output, indent=2, ensure_ascii=False))
        else:
            print(f"\n{'='*60}")
            print(f"  Skill Gap Analysis: {args.task}")
            print(f"{'='*60}\n")

            if report.gaps:
                for gap in report.gaps:
                    status_str = "✅ INSTALLED" if gap.current_status == "partial" else "❌ MISSING"
                    priority_icon = "🔴" if gap.priority == 1 else "🟡" if gap.priority == 2 else "⚪"
                    print(f"{priority_icon} [{status_str}] {gap.skill_name}")
                    print(f"   Need: {gap.description[:70]}")
                    for fix in gap.recommended_fixes[:2]:
                        print(f"   → {fix}")

                    # Print install command if missing
                    if gap.current_status == "missing" or not any(
                        s.lower() in installed_skills for s in FALLBACK_ACTIONS.get(gap.skill_name, [])
                    ):
                        skill_key = gap.skill_name.replace("-", "_")
                        if skill_key in FALLBACK_ACTIONS:
                            print(f"\n   Install fix:")
                            for cmd in FALLBACK_ACTIONS[skill_key]:
                                print(f"     {cmd}")

            print(f"\n{'─'*60}")
            print("Recommended skills to build first:")
            for i, rec in enumerate(CLI_RECOMMENDATIONS[:4], 1):
                installed_icon = "✅" if rec.lower() in installed_skills else "❌"
                print(f"  {i}. {installed_icon} {rec}")

    else:
        # No task given — show available recommendations
        pm = SkillPackageManager()
        kb = pm.load_knowledge_base()
        print("Available skills for your profile:")
        for level in ["critical_path", "secondary_path"]:
            path = kb.get("skill_hierarchy", {}).get(level, [])
            if path:
                print(f"\n  [{level.upper()}]")
                for i, entry in enumerate(path, 1):
                    rec = entry.get("skill", entry.get("id", ""))
                    install_icon = "✅" if rec.lower().replace("_", "-") in installed_skills else "❌"
                    target = entry.get("target_level", "?")
                    print(f"    {i}. [{target}/5] {install_icon} {rec}")


if __name__ == "__main__":
    main()
