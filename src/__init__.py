"""Agent Skill Manager — auto-detect skill gaps and recommend/install skills."""

from .analyzer import SkillGapAnalyzer
from .package_manager import SkillPackageManager

__all__ = ["SkillGapAnalyzer", "SkillPackageManager"]
