# Agent Skill Manager

Skill gap detection engine + project scaffold generator. Input: a task description. Output: capability gaps with install commands and recommended skills to build first.

## What it does

Analyzes any engineering/design task, detects your current skill gaps based on a curated knowledge base of 24 skills across Python/Algorithm/AI/Docker/MCP/Bridge, then recommends which skills to learn or build first.

## Installation

```bash
pip install -e ~/ai-os/agent-skill-manager/[dev]
```

(Or add to your system Python manually — no complex requirements.)

## Usage

### CLI: `skill-gap` command

```bash
cd ~/ai-os/agent-skill-manager
python scripts/cli.py "describe task" --install-recommended
```

Example output for `"build MCP server"`:
```
🔴 [❌ MISSING] mcp_protocol
   → pip install mcp fastmcp pydantic httpx
   → Create src/module.py with @MCP.tool() functions

Recommended skills to build first:
  1. ✅ python-engineer-mentor
  2. ❌ mcp-server-scaffold
```

### Python API

```python
from skill_manager.analyzer import SkillGapAnalyzer

analyzer = SkillGapAnalyzer("knowledge_base.json")
gaps = analyzer.skill_gap_analysis("build MCP server for design data")

# Returns:
# {
#   "skill_gaps": [
#     {"gap_type": "mcp_protocol", "name": "MCPProtocolExpert"...},
#     ...
#   ],
#   "missing_skills": ["design_research"],
#   "recommendation_count": 2,
#   "overall_need_level": "high"
# }
```

## Architecture

```
┌──────────────┐    Skill Gap Report     ┌───────────────────┐
│   Claude/AI  │ ◄──── JSON/Text ───────► │ agent-skill-      │
│   / CLI User │                           │ manager           │
└─────────────▕                           │                   │
                                                     │    skill-gap   │
│                                             │         (describ     │
┌──────────────┐                              │                 │
│ Knowledge    │◄──── load ──────────────────►│  SkillGapAnal    │
│ Base (.json) │                               │                  │
│              │                               │                  │
│ - python-    │                               │                  │
│   engineer-  │                               │                  │
│   mentor     │                               │                  │
│ ...          │                               │                  │
└──────────────┘                               └───────────────────┘
```

## Skills in Knowledge Base (24 total)

| Category | Skills |
|----------|--------|
| **Python/Algo** | python-engineer-mentor, python-data-viz, algo-coding-practice, python-design-patterns |
| **AI/LLM** | deep-learning-fundamentals, nlp-basics, mcp-server-dev, agent-frameworks |
| **Docker/K8s** | docker-containerization, kubernetes-basics, k8s-pro |
| **Bridge (→ Designer)** | data-viz-for-designers, ui-ux-toolkit, blender-python-add-on, product-thinking |

## Development

```bash
cd ~/ai-os/agent-skill-manager
python scripts/cli.py "your task here" --install-recommended
```
