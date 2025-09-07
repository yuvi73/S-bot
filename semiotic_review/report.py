
from __future__ import annotations
from typing import Dict, Any

def to_markdown(report: Dict[str, Any]) -> str:
    lines = []
    lines.append('# 🔎 Semiotic Code Review Report')
    s = report.get('summary', {})
    lines.append(f"\n- **files analyzed**: {s.get('files', 0)}")
    lines.append(f"- **issues found**: {s.get('issues', 0)}\n")
    for f in report.get('files', []):
        if not f['issues']:
            continue
        lines.append(f"## {f['path']}")
        for i in f['issues']:
            lines.append(f"- **{i['rule']}** (L{i['line']}): {i['message']} [{i['severity']}]")
    return "\n".join(lines) + "\n"
